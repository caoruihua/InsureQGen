#!/usr/bin/env python3
import argparse
import logging
import os
import sys
from pathlib import Path

import yaml
from openai import OpenAI

from src.pdf_parser import extract_text_from_pdf
from src.policy_classifier import classify_policy
from src.chapter_splitter import split_into_chapters
from src.prompt_manager import load_prompt_template, build_system_prompt
from src.qa_generator import generate_qa_for_chapter
from src.csv_exporter import export_to_csv


def setup_logging(config: dict):
    log_file = config.get("logging", {}).get("file", "logs/error.log")
    level = config.get("logging", {}).get("level", "INFO")
    Path(log_file).parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=getattr(logging, level),
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )


def load_config(path: str = "config.yaml") -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def create_api_client(config: dict) -> OpenAI:
    api_config = config.get("api", {})
    active_provider = api_config.get("active_provider")
    if not active_provider:
        raise ValueError("active_provider not set in config")

    provider_config = config.get("providers", {}).get(active_provider)
    if not provider_config:
        raise ValueError(f"provider '{active_provider}' not found in providers")

    api_key = provider_config.get("api_key", "")
    if not api_key:
        raise ValueError(f"api_key is empty for provider '{active_provider}'")

    return OpenAI(
        api_key=api_key,
        base_url=provider_config.get("base_url", "https://api.deepseek.com/v1"),
    )


def extract_product_name(filename: str) -> str:
    """Extract product name from PDF filename.

    Example: 'Annu10734-友邦鑫友相伴青春版2.0年金保险(分红型).pdf'
    -> '友邦鑫友相伴青春版2.0年金保险（分红型）'
    """
    # Remove .pdf extension
    name = Path(filename).stem

    # Remove common prefix patterns like 'Annu10734-', 'P-123-', etc.
    # Look for the first Chinese character or alphabetic product name
    if '-' in name:
        # Split by dash and take the part after the first dash
        parts = name.split('-', 1)
        if len(parts) > 1 and any('一' <= c <= '鿿' for c in parts[1]):
            name = parts[1]

    # Convert half-width parentheses to full-width for better Chinese typography
    name = name.replace('(', '（').replace(')', '）')

    return name


def process_single_pdf(pdf_path: str, client: OpenAI, config: dict) -> list:
    """Process a single PDF and return all Q&A pairs."""
    logger = logging.getLogger(__name__)
    logger.info(f"Processing: {pdf_path}")

    # Step 1: Extract text
    text = extract_text_from_pdf(pdf_path)
    logger.info(f"Extracted {len(text)} characters")

    # Step 2: Extract product name from filename
    product_name = extract_product_name(os.path.basename(pdf_path))
    logger.info(f"Product name: {product_name}")

    # Step 3: Classify policy type
    policy_type = classify_policy(text, os.path.basename(pdf_path))
    logger.info(f"Detected policy type: {policy_type}")

    # Step 4: Load prompt template
    template = load_prompt_template(policy_type)
    system_prompt = build_system_prompt(template, product_name)

    # Step 5: Split chapters
    chapters = split_into_chapters(text)
    logger.info(f"Split into {len(chapters)} chapters")

    if not chapters:
        logger.warning("No chapters found, treating as single document")
        chapters = [("全文", text)]

    # Step 6: Generate Q&A for each chapter
    api_config = config.get("api", {})
    active_provider = api_config.get("active_provider", "deepseek")
    provider_config = config.get("providers", {}).get(active_provider, {})
    model = provider_config.get("model", "deepseek-chat")
    qps_limit = api_config.get("qps_limit", 2)
    questions_count = config.get("generation", {}).get("questions_per_chapter", 5)

    all_qa = []
    for i, (title, content) in enumerate(chapters, 1):
        logger.info(f"  [{i}/{len(chapters)}] Generating QA for: {title[:30]}...")
        qa_list = generate_qa_for_chapter(
            client=client,
            model=model,
            chapter_title=title,
            chapter_content=content,
            system_prompt=system_prompt,
            product_name=product_name,
            questions_count=questions_count,
            qps_limit=qps_limit,
        )
        all_qa.extend(qa_list)

    logger.info(f"Total Q&A generated: {len(all_qa)}")
    return all_qa


def main():
    parser = argparse.ArgumentParser(description="保险条款销售话术生成工具")
    parser.add_argument("--input", "-i", required=True, help="输入PDF文件或文件夹路径")
    parser.add_argument("--config", "-c", default="config.yaml", help="配置文件路径")
    args = parser.parse_args()

    config = load_config(args.config)
    setup_logging(config)
    logger = logging.getLogger(__name__)

    client = create_api_client(config)

    input_path = Path(args.input)
    output_dir = Path(config.get("generation", {}).get("output_dir", "./output/"))
    output_mode = config.get("generation", {}).get("output_mode", "separate")

    # Collect PDF files
    if input_path.is_file() and input_path.suffix.lower() == ".pdf":
        pdf_files = [input_path]
    elif input_path.is_dir():
        pdf_files = sorted(input_path.glob("*.pdf"))
    else:
        logger.error(f"Invalid input path: {args.input}")
        sys.exit(1)

    if not pdf_files:
        logger.warning("No PDF files found")
        sys.exit(0)

    logger.info(f"Found {len(pdf_files)} PDF file(s) to process")

    all_results = []

    for idx, pdf_file in enumerate(pdf_files, 1):
        logger.info(f"[{idx}/{len(pdf_files)}] Processing: {pdf_file.name}")
        try:
            qa_list = process_single_pdf(str(pdf_file), client, config)

            if output_mode == "separate":
                output_path = output_dir / f"{pdf_file.stem}.csv"
                export_to_csv(qa_list, str(output_path))
                logger.info(f"  -> Saved to: {output_path}")
            else:
                for qa in qa_list:
                    qa["source_file"] = pdf_file.name
                all_results.extend(qa_list)
        except Exception as e:
            logger.error(f"Failed to process {pdf_file.name}: {e}")
            continue

    if output_mode == "merged" and all_results:
        output_path = output_dir / "merged_results.csv"
        export_to_csv(all_results, str(output_path))
        logger.info(f"Merged results saved to: {output_path}")

    logger.info("Done!")


if __name__ == "__main__":
    main()
