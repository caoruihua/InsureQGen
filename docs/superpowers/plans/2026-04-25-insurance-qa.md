# 保险条款销售话术生成框架 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 构建一个模块化 Python 框架，读取保险条款 PDF，调用 DeepSeek API 生成销售话术问答对，输出 CSV。

**Architecture:** 采用流水线架构，六大模块依次处理：PDF 解析 → 险种识别 → 章节拆分 → 提问模板加载 → AI 生成问答 → CSV 导出。模块间通过纯 Python 数据结构传递，无外部依赖耦合。

**Tech Stack:** Python 3.10+, PyMuPDF, openai SDK (兼容 DeepSeek/Kimi), PyYAML, pytest

---

## File Structure

```
insurance-qa-framework/
├── config.yaml                  # API 配置、生成参数
├── main.py                      # CLI 入口
├── requirements.txt             # 依赖
├── src/
│   ├── __init__.py
│   ├── pdf_parser.py            # PDF → 纯文本
│   ├── policy_classifier.py     # 文本/文件名 → 险种标签
│   ├── chapter_splitter.py      # 文本 → 章节列表
│   ├── prompt_manager.py        # 险种标签 → 提问模板
│   ├── qa_generator.py          # 章节 + 模板 → 问答对（调 API）
│   └── csv_exporter.py          # 问答对 → CSV
├── prompts/
│   ├── base.json                # 通用提问维度
│   ├── annuity.json             # 年金险
│   ├── life.json                # 寿险
│   ├── critical_illness.json    # 重疾险
│   ├── health.json              # 健康险
│   └── medical.json             # 医疗险
├── tests/
│   ├── __init__.py
│   ├── test_pdf_parser.py
│   ├── test_policy_classifier.py
│   ├── test_chapter_splitter.py
│   ├── test_prompt_manager.py
│   ├── test_qa_generator.py
│   └── test_csv_exporter.py
├── logs/
└── output/
```

---

## Task 1: Project Scaffold & Virtual Environment

**Files:**
- Create: `requirements.txt`
- Create: `config.yaml`
- Create: `src/__init__.py`
- Create: `tests/__init__.py`
- Create: `prompts/base.json`
- Create: `logs/.gitkeep`
- Create: `output/.gitkeep`

- [ ] **Step 1: Create virtual environment and install dependencies**

Run:
```bash
cd /Users/wengai/Downloads/aitestcase
python3 -m venv venv
source venv/bin/activate
pip install pymupdf openai pyyaml pytest
```

Expected: All packages install successfully.

- [ ] **Step 2: Write requirements.txt**

Create `requirements.txt`:
```
PyMuPDF>=1.23.0
openai>=1.0.0
PyYAML>=6.0
pytest>=7.0.0
```

- [ ] **Step 3: Write config.yaml**

Create `config.yaml`:
```yaml
api:
  base_url: "https://api.deepseek.com/v1"
  model: "deepseek-chat"
  api_key_env: "DEEPSEEK_API_KEY"
  max_retries: 3
  qps_limit: 2

generation:
  output_mode: separate
  output_dir: ./output/
  questions_per_chapter: 5

logging:
  level: INFO
  file: logs/error.log
```

- [ ] **Step 4: Create directory structure**

Run:
```bash
mkdir -p src tests prompts logs output
```

- [ ] **Step 5: Write base prompt template**

Create `prompts/base.json`:
```json
{
  "name": "base",
  "dimensions": [
    {
      "category": "规则类",
      "questions": [
        "这款产品的犹豫期是多久？",
        "宽限期是多少天？",
        "免责条款主要有哪些？"
      ]
    },
    {
      "category": "操作类",
      "questions": [
        "怎么申请理赔？",
        "受益人可以变更吗？怎么变更？",
        "退保的话能拿回多少钱？"
      ]
    }
  ]
}
```

- [ ] **Step 6: Commit**

```bash
git init
git add requirements.txt config.yaml prompts/base.json logs/.gitkeep output/.gitkeep
```

---

## Task 2: PDF Parser

**Files:**
- Create: `src/pdf_parser.py`
- Create: `tests/test_pdf_parser.py`

- [ ] **Step 1: Write failing test**

Create `tests/test_pdf_parser.py`:
```python
import pytest
from src.pdf_parser import extract_text_from_pdf

def test_extract_text_returns_string(tmp_path):
    # Create a minimal PDF for testing using a real PDF in the project
    pdf_path = "/Users/wengai/Downloads/aitestcase/Annu10734-友邦鑫友相伴青春版2.0年金保险(分红型).pdf"
    text = extract_text_from_pdf(pdf_path)
    assert isinstance(text, str)
    assert len(text) > 0

def test_extract_text_from_nonexistent_raises():
    with pytest.raises(FileNotFoundError):
        extract_text_from_pdf("/nonexistent/file.pdf")
```

- [ ] **Step 2: Run test to verify it fails**

Run:
```bash
cd /Users/wengai/Downloads/aitestcase
source venv/bin/activate
pytest tests/test_pdf_parser.py -v
```

Expected: FAIL with "ModuleNotFoundError: No module named 'src'" or import error.

- [ ] **Step 3: Write minimal implementation**

Create `src/pdf_parser.py`:
```python
import fitz
from pathlib import Path


def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract full text from a text-based PDF."""
    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    doc = fitz.open(pdf_path)
    try:
        full_text = ""
        for page in doc:
            full_text += page.get_text()
        return full_text
    finally:
        doc.close()
```

Create `src/__init__.py` (empty file).

- [ ] **Step 4: Run test to verify it passes**

Run:
```bash
pytest tests/test_pdf_parser.py -v
```

Expected: PASS for both tests.

- [ ] **Step 5: Commit**

```bash
git add src/pdf_parser.py tests/test_pdf_parser.py src/__init__.py tests/__init__.py
git commit -m "feat: add PDF text extractor with tests"
```

---

## Task 3: Policy Classifier

**Files:**
- Create: `src/policy_classifier.py`
- Create: `tests/test_policy_classifier.py`

- [ ] **Step 1: Write failing test**

Create `tests/test_policy_classifier.py`:
```python
import pytest
from src.policy_classifier import classify_policy


def test_classify_annuity_from_text():
    text = "本合同为年金保险合同，被保险人到达约定年龄后领取生存年金。"
    result = classify_policy(text, "some.pdf")
    assert result == "annuity"


def test_classify_life_from_filename():
    text = "这是一个普通的保险条款"
    result = classify_policy(text, "终身寿险条款.pdf")
    assert result == "life"


def test_classify_fallback_to_base():
    text = "这是一份普通的合同"
    result = classify_policy(text, "unknown.pdf")
    assert result == "base"
```

- [ ] **Step 2: Run test to verify it fails**

Run:
```bash
pytest tests/test_policy_classifier.py -v
```

Expected: FAIL with "ModuleNotFoundError" or function not defined.

- [ ] **Step 3: Write minimal implementation**

Create `src/policy_classifier.py`:
```python
import re

KEYWORD_MAP = {
    "annuity": ["年金", "养老", "生存金", "祝寿金"],
    "critical_illness": ["重疾", "重大疾病", "轻症", "中症"],
    "medical": ["医疗", "住院", "门诊", "报销", "百万医疗"],
    "life": ["寿险", "身故", "定期寿", "终身寿"],
    "health": ["健康", "护理", "失能"],
}


def classify_policy(text: str, filename: str) -> str:
    """Classify insurance policy type from text and filename."""
    combined = f"{text} {filename}"

    for policy_type, keywords in KEYWORD_MAP.items():
        for kw in keywords:
            if kw in combined:
                return policy_type

    return "base"
```

- [ ] **Step 4: Run test to verify it passes**

Run:
```bash
pytest tests/test_policy_classifier.py -v
```

Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/policy_classifier.py tests/test_policy_classifier.py
git commit -m "feat: add policy classifier with keyword matching"
```

---

## Task 4: Chapter Splitter

**Files:**
- Create: `src/chapter_splitter.py`
- Create: `tests/test_chapter_splitter.py`

- [ ] **Step 1: Write failing test**

Create `tests/test_chapter_splitter.py`:
```python
from src.chapter_splitter import split_into_chapters


def test_split_standard_chapters():
    text = """
第一章 保险合同构成
第一条 合同组成本保险合同由保险单...
第二条 合同生效本合同自签发之日起生效。

第二章 保险责任
第三条 保险期间本合同的保险期间为终身。
第四条 保险责任在本合同有效期内...
"""
    chapters = split_into_chapters(text)
    assert len(chapters) == 2
    assert chapters[0][0] == "第一章 保险合同构成"
    assert "第一条" in chapters[0][1]
    assert chapters[1][0] == "第二章 保险责任"


def test_split_article_only():
    text = "第一条 总则\n这是总则内容。\n第二条 责任\n这是责任内容。"
    chapters = split_into_chapters(text)
    assert len(chapters) == 2
    assert chapters[0][0] == "第一条 总则"


def test_empty_text():
    chapters = split_into_chapters("")
    assert chapters == []
```

- [ ] **Step 2: Run test to verify it fails**

Run:
```bash
pytest tests/test_chapter_splitter.py -v
```

Expected: FAIL.

- [ ] **Step 3: Write minimal implementation**

Create `src/chapter_splitter.py`:
```python
import re
from typing import List, Tuple

CHAPTER_PATTERN = re.compile(
    r"(?:^|\n)\s*(第[一二三四五六七八九十百千零\d]+[章条节]\s+[^\n]+)",
    re.MULTILINE,
)


def split_into_chapters(text: str) -> List[Tuple[str, str]]:
    """Split policy text into chapters/articles."""
    if not text or not text.strip():
        return []

    matches = list(CHAPTER_PATTERN.finditer(text))
    if not matches:
        return [("全文", text.strip())]

    chapters = []
    for i, match in enumerate(matches):
        title = match.group(1).strip()
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        content = text[start:end].strip()
        chapters.append((title, content))

    return chapters
```

- [ ] **Step 4: Run test to verify it passes**

Run:
```bash
pytest tests/test_chapter_splitter.py -v
```

Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/chapter_splitter.py tests/test_chapter_splitter.py
git commit -m "feat: add chapter splitter with regex-based parsing"
```

---

## Task 5: Prompt Templates

**Files:**
- Create: `prompts/annuity.json`
- Create: `prompts/life.json`
- Create: `prompts/critical_illness.json`
- Create: `prompts/health.json`
- Create: `prompts/medical.json`
- Create: `tests/test_prompt_manager.py`

- [ ] **Step 1: Write annuity prompt template**

Create `prompts/annuity.json`:
```json
{
  "name": "annuity",
  "description": "年金险销售话术提问模板",
  "dimensions": [
    {
      "category": "利益类",
      "questions": [
        "什么时候开始领取年金？",
        "年金领取方式有哪些，年领和月领有什么区别？",
        "保证领取期是多久？",
        "分红是怎么计算的，能分到多少？",
        "如果身故了，还能拿多少钱？",
        "满期金有多少？",
        "现金价值增长情况怎么样？"
      ]
    },
    {
      "category": "规则类",
      "questions": [
        "犹豫期是多少天？",
        "宽限期是多少天？",
        "免责条款有哪些情况不赔？",
        "保单贷款最高能贷多少？",
        "减保规则是什么？"
      ]
    },
    {
      "category": "操作类",
      "questions": [
        "怎么申请领取年金？",
        "受益人可以变更吗？",
        "退保能拿回多少钱？",
        "合同怎么复效？"
      ]
    },
    {
      "category": "异议处理类",
      "questions": [
        "客户说'时间太长，不如存银行'怎么回应？",
        "客户说'分红不确定，不划算'怎么回应？",
        "客户说'通货膨胀以后钱不值钱了'怎么回应？",
        "客户说'我现在不需要养老'怎么回应？"
      ]
    }
  ]
}
```

- [ ] **Step 2: Write remaining prompt templates**

Create `prompts/life.json`:
```json
{
  "name": "life",
  "description": "寿险销售话术提问模板",
  "dimensions": [
    {
      "category": "利益类",
      "questions": [
        "保额是多少？",
        "身故赔付怎么计算？",
        "全残有没有保障？",
        "现金价值怎么增长？"
      ]
    },
    {
      "category": "规则类",
      "questions": [
        "免责条款有哪些？",
        "等待期是多久？",
        "宽限期是多少天？",
        "保单贷款额度是多少？"
      ]
    },
    {
      "category": "异议处理类",
      "questions": [
        "客户说'人死了才赔，不吉利'怎么回应？",
        "客户说'保额看起来不高'怎么回应？"
      ]
    }
  ]
}
```

Create `prompts/critical_illness.json`:
```json
{
  "name": "critical_illness",
  "description": "重疾险销售话术提问模板",
  "dimensions": [
    {
      "category": "利益类",
      "questions": [
        "保障多少种重大疾病？",
        "轻症和中症各保障多少种？",
        "重疾能赔几次？",
        "赔付比例分别是多少？",
        "有没有保费豁免条款？"
      ]
    },
    {
      "category": "规则类",
      "questions": [
        "等待期是多久？",
        "免责条款有哪些？",
        "疾病定义采用什么标准？"
      ]
    },
    {
      "category": "异议处理类",
      "questions": [
        "客户说'得重疾的概率太低'怎么回应？",
        "客户说'保费太贵了'怎么回应？"
      ]
    }
  ]
}
```

Create `prompts/medical.json`:
```json
{
  "name": "medical",
  "description": "医疗险销售话术提问模板",
  "dimensions": [
    {
      "category": "利益类",
      "questions": [
        "免赔额是多少？",
        "报销比例是多少？",
        "医院范围包括哪些？",
        "特药保障包含吗？",
        "质子重离子治疗报销吗？"
      ]
    },
    {
      "category": "规则类",
      "questions": [
        "保证续保吗？续保条件是什么？",
        "等待期是多久？",
        "免责条款有哪些？",
        "既往症怎么处理？"
      ]
    },
    {
      "category": "异议处理类",
      "questions": [
        "客户说'我已经有医保了'怎么回应？",
        "客户说'不保证续保不敢买'怎么回应？"
      ]
    }
  ]
}
```

Create `prompts/health.json`:
```json
{
  "name": "health",
  "description": "健康险销售话术提问模板",
  "dimensions": [
    {
      "category": "利益类",
      "questions": [
        "护理金怎么给付？",
        "失能保障包含哪些？",
        "健康管理服务有哪些？"
      ]
    },
    {
      "category": "规则类",
      "questions": [
        "等待期是多久？",
        "免责条款有哪些？",
        "保单贷款额度是多少？"
      ]
    }
  ]
}
```

- [ ] **Step 3: Commit prompt templates**

```bash
git add prompts/
git commit -m "feat: add prompt templates for all insurance types"
```

---

## Task 6: Prompt Manager

**Files:**
- Create: `src/prompt_manager.py`
- Create: `tests/test_prompt_manager.py`

- [ ] **Step 1: Write failing test**

Create `tests/test_prompt_manager.py`:
```python
import json
from src.prompt_manager import load_prompt_template, build_system_prompt


def test_load_annuity_template():
    template = load_prompt_template("annuity")
    assert template["name"] == "annuity"
    assert "dimensions" in template


def test_load_base_fallback():
    template = load_prompt_template("nonexistent")
    assert template["name"] == "base"


def test_build_system_prompt():
    template = load_prompt_template("annuity")
    prompt = build_system_prompt(template)
    assert "年金险" in prompt or "annuity" in prompt
    assert "question" in prompt.lower()
```

- [ ] **Step 2: Run test to verify it fails**

Run:
```bash
pytest tests/test_prompt_manager.py -v
```

Expected: FAIL.

- [ ] **Step 3: Write minimal implementation**

Create `src/prompt_manager.py`:
```python
import json
import os
from pathlib import Path
from typing import Any, Dict

PROMPTS_DIR = Path(__file__).parent.parent / "prompts"


def load_prompt_template(policy_type: str) -> Dict[str, Any]:
    """Load prompt template for a given policy type."""
    template_path = PROMPTS_DIR / f"{policy_type}.json"
    if not template_path.exists():
        template_path = PROMPTS_DIR / "base.json"

    with open(template_path, "r", encoding="utf-8") as f:
        return json.load(f)


def build_system_prompt(template: Dict[str, Any]) -> str:
    """Build system prompt from template."""
    lines = [
        f"你是一位专业的保险销售培训师。请根据提供的保险条款内容，生成销售话术问答对。",
        f"",
        f"要求：",
        f"1. 问题要模拟客户真实提问的语气",
        f"2. 回答要转化为业务员向客户讲解的口语化话术，不要照读条款",
        f"3. 每个问答对必须包含：question（客户提问）、expect_answer（业务员回答）、source_text（条款原文依据）",
        f"4. 回答要有温度，专业但不生硬",
        f"",
        f"请围绕以下维度生成问答：",
    ]

    for dim in template.get("dimensions", []):
        lines.append(f"\n【{dim['category']}】")
        for q in dim.get("questions", []):
            lines.append(f"- {q}")

    return "\n".join(lines)
```

- [ ] **Step 4: Run test to verify it passes**

Run:
```bash
pytest tests/test_prompt_manager.py -v
```

Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/prompt_manager.py tests/test_prompt_manager.py
git commit -m "feat: add prompt manager for loading insurance-specific templates"
```

---

## Task 7: QA Generator

**Files:**
- Create: `src/qa_generator.py`
- Create: `tests/test_qa_generator.py`

- [ ] **Step 1: Write failing test**

Create `tests/test_qa_generator.py`:
```python
from unittest.mock import Mock, patch
from src.qa_generator import generate_qa_for_chapter


def test_generate_qa_returns_list():
    mock_client = Mock()
    mock_response = Mock()
    mock_response.choices = [
        Mock(message=Mock(content='''[
            {"question": "Q1", "expect_answer": "A1", "source_text": "S1"}
        ]'''))
    ]
    mock_client.chat.completions.create.return_value = mock_response

    result = generate_qa_for_chapter(
        client=mock_client,
        model="deepseek-chat",
        chapter_title="第一章",
        chapter_content="条款内容",
        system_prompt="你是一个保险专家",
        questions_count=1,
    )

    assert isinstance(result, list)
    assert len(result) == 1
    assert result[0]["question"] == "Q1"
    assert result[0]["expect_answer"] == "A1"
    assert result[0]["source_text"] == "S1"


def test_generate_qa_handles_api_error():
    mock_client = Mock()
    mock_client.chat.completions.create.side_effect = Exception("API Error")

    result = generate_qa_for_chapter(
        client=mock_client,
        model="deepseek-chat",
        chapter_title="第一章",
        chapter_content="条款内容",
        system_prompt="你是一个保险专家",
        questions_count=1,
    )

    assert result == []
```

- [ ] **Step 2: Run test to verify it fails**

Run:
```bash
pytest tests/test_qa_generator.py -v
```

Expected: FAIL.

- [ ] **Step 3: Write minimal implementation**

Create `src/qa_generator.py`:
```python
import json
import time
from typing import List, Dict, Any


def generate_qa_for_chapter(
    client,
    model: str,
    chapter_title: str,
    chapter_content: str,
    system_prompt: str,
    questions_count: int = 5,
    qps_limit: int = 2,
) -> List[Dict[str, str]]:
    """Generate Q&A pairs for a single chapter using LLM API."""
    user_prompt = f"""请根据以下保险条款章节内容，生成 {questions_count} 个销售话术问答对。

章节标题：{chapter_title}

条款内容：
{chapter_content}

请以 JSON 数组格式输出，每个元素包含 question、expect_answer、source_text 三个字段。
确保 source_text 是条款中的原文依据。"""

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.7,
        )

        content = response.choices[0].message.content
        # Try to extract JSON from markdown code block if present
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()

        qa_list = json.loads(content)
        if isinstance(qa_list, list):
            # Enforce source_text from chapter content
            for qa in qa_list:
                if "source_text" not in qa or not qa["source_text"]:
                    qa["source_text"] = chapter_content[:200]
            return qa_list
        return []

    except Exception as e:
        print(f"Error generating QA for chapter '{chapter_title}': {e}")
        return []

    finally:
        # Rate limiting: sleep to respect QPS limit
        if qps_limit > 0:
            time.sleep(1.0 / qps_limit)
```

- [ ] **Step 4: Run test to verify it passes**

Run:
```bash
pytest tests/test_qa_generator.py -v
```

Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/qa_generator.py tests/test_qa_generator.py
git commit -m "feat: add QA generator with DeepSeek API integration"
```

---

## Task 8: CSV Exporter

**Files:**
- Create: `src/csv_exporter.py`
- Create: `tests/test_csv_exporter.py`

- [ ] **Step 1: Write failing test**

Create `tests/test_csv_exporter.py`:
```python
import csv
import os
from src.csv_exporter import export_to_csv


def test_export_to_csv_creates_file(tmp_path):
    qa_list = [
        {"question": "Q1", "expect_answer": "A1", "source_text": "S1"},
        {"question": "Q2", "expect_answer": "A2", "source_text": "S2"},
    ]
    output_path = tmp_path / "test.csv"
    export_to_csv(qa_list, str(output_path))

    assert output_path.exists()
    with open(output_path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 2
        assert rows[0]["question"] == "Q1"
        assert rows[0]["expect_answer"] == "A1"
        assert rows[0]["source_text"] == "S1"


def test_export_empty_list(tmp_path):
    output_path = tmp_path / "empty.csv"
    export_to_csv([], str(output_path))
    assert output_path.exists()
    with open(output_path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 0
```

- [ ] **Step 2: Run test to verify it fails**

Run:
```bash
pytest tests/test_csv_exporter.py -v
```

Expected: FAIL.

- [ ] **Step 3: Write minimal implementation**

Create `src/csv_exporter.py`:
```python
import csv
import os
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
```

- [ ] **Step 4: Run test to verify it passes**

Run:
```bash
pytest tests/test_csv_exporter.py -v
```

Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/csv_exporter.py tests/test_csv_exporter.py
git commit -m "feat: add CSV exporter with UTF-8 BOM support"
```

---

## Task 9: Main Entry Script

**Files:**
- Create: `main.py`

- [ ] **Step 1: Write main.py**

Create `main.py`:
```python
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
    api_key = os.environ.get(api_config.get("api_key_env", "DEEPSEEK_API_KEY"))
    if not api_key:
        raise ValueError(f"API key not found in environment variable: {api_config.get('api_key_env')}")

    return OpenAI(
        api_key=api_key,
        base_url=api_config.get("base_url", "https://api.deepseek.com/v1"),
    )


def process_single_pdf(pdf_path: str, client: OpenAI, config: dict) -> list:
    """Process a single PDF and return all Q&A pairs."""
    logger = logging.getLogger(__name__)
    logger.info(f"Processing: {pdf_path}")

    # Step 1: Extract text
    text = extract_text_from_pdf(pdf_path)
    logger.info(f"Extracted {len(text)} characters")

    # Step 2: Classify policy type
    policy_type = classify_policy(text, os.path.basename(pdf_path))
    logger.info(f"Detected policy type: {policy_type}")

    # Step 3: Load prompt template
    template = load_prompt_template(policy_type)
    system_prompt = build_system_prompt(template)

    # Step 4: Split chapters
    chapters = split_into_chapters(text)
    logger.info(f"Split into {len(chapters)} chapters")

    if not chapters:
        logger.warning("No chapters found, treating as single document")
        chapters = [("全文", text)]

    # Step 5: Generate Q&A for each chapter
    api_config = config.get("api", {})
    model = api_config.get("model", "deepseek-chat")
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
```

- [ ] **Step 2: Run a quick syntax check**

Run:
```bash
cd /Users/wengai/Downloads/aitestcase
source venv/bin/activate
python -m py_compile main.py
```

Expected: No output (success).

- [ ] **Step 3: Commit**

```bash
git add main.py
git commit -m "feat: add main entry script with batch processing and CLI"
```

---

## Task 10: Integration Test with Real PDF

**Files:**
- Modify: `config.yaml` (temporarily for test)

- [ ] **Step 1: Run end-to-end test with the sample PDF**

Run:
```bash
cd /Users/wengai/Downloads/aitestcase
source venv/bin/activate
export DEEPSEEK_API_KEY="your-api-key-here"
python main.py --input "Annu10734-友邦鑫友相伴青春版2.0年金保险(分红型).pdf"
```

Expected:
- PDF 被成功解析
- 险种被识别为 `annuity`
- 章节被拆分
- API 被调用并生成问答
- CSV 文件出现在 `output/` 目录

- [ ] **Step 2: Verify output CSV**

Run:
```bash
head -n 5 output/Annu10734-友邦鑫友相伴青春版2.0年金保险(分红型).csv
```

Expected: CSV 包含 question, expect_answer, source_text 三列，内容合理。

- [ ] **Step 3: Commit integration test result (if successful)**

```bash
git add output/.gitkeep
git commit -m "test: verify end-to-end flow with sample annuity PDF"
```

---

## Self-Review Checklist

**1. Spec coverage:**
- [x] 模块化架构 (pdf_parser, policy_classifier, chapter_splitter, prompt_manager, qa_generator, csv_exporter)
- [x] 险种识别与差异化提问策略 (policy_classifier + prompts/)
- [x] 批量处理 (main.py supports folder traversal)
- [x] CSV 输出三列 (question, expect_answer, source_text)
- [x] 虚拟环境要求 (documented in all run commands)
- [x] 错误处理与日志 (logging + try/except in main.py)
- [x] API Key 环境变量管理 (create_api_client function)

**2. Placeholder scan:**
- [x] No TBD/TODO
- [x] No vague instructions like "add appropriate error handling"
- [x] Complete code in every step
- [x] No "similar to Task N" references

**3. Type consistency:**
- [x] `extract_text_from_pdf` signature consistent
- [x] `classify_policy` signature consistent
- [x] `split_into_chapters` returns `List[Tuple[str, str]]` throughout
- [x] `generate_qa_for_chapter` parameters consistent
- [x] `export_to_csv` parameters consistent
