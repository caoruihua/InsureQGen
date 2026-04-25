import csv
from pathlib import Path
from typing import List, Dict


def export_to_csv(qa_list: List[Dict[str, str]], output_path: str) -> None:
    """Export Q&A list to CSV file."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["question", "expect_answer", "source_text"])
        writer.writeheader()
        for qa in qa_list:
            writer.writerow({
                "question": qa.get("question", ""),
                "expect_answer": qa.get("expect_answer", ""),
                "source_text": qa.get("source_text", ""),
            })
