# Chapter Splitter Multi-Format Compatibility Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Extend `chapter_splitter.py` to support 4 chapter heading formats: `第X章/条`, Chinese numerals with `、`, Arabic numerals with space, and hierarchical numbers like `1.1`.

**Architecture:** Add two new regex patterns alongside existing ones. The `split_into_chapters()` function tries patterns in priority order and uses the first one that matches. Return format remains `List[Tuple[str, str]]` for backward compatibility.

**Tech Stack:** Python 3.11, pytest

---

### Task 1: Add new regex patterns and update split logic

**Files:**
- Modify: `src/chapter_splitter.py`
- Test: `tests/test_chapter_splitter.py`

- [ ] **Step 1: Write failing tests for new formats**

Add to `tests/test_chapter_splitter.py`:

```python
def test_split_chinese_numeral_headings():
    text = """
一、 您与我们订立的合同
这部分讲的是本合同包括哪些部分。
1 合同构成
合同由条款、保险单等构成。
2 合同成立与生效
合同成立日期在保险单上载明。

二、 我们保什么
这部分讲的是保障内容。
3 保险期间
保险期间由您与我们约定。
"""
    chapters = split_into_chapters(text)
    assert len(chapters) == 5
    assert chapters[0][0] == "一、 您与我们订立的合同"
    assert chapters[1][0] == "1 合同构成"
    assert chapters[2][0] == "2 合同成立与生效"
    assert chapters[3][0] == "二、 我们保什么"
    assert chapters[4][0] == "3 保险期间"


def test_split_hierarchical_numbered_headings():
    text = """
1 总则
这是总则内容。
1.1 细则
这是细则内容。
1.1.1 补充条款
这是补充条款内容。
2 保险责任
这是保险责任内容。
"""
    chapters = split_into_chapters(text)
    assert len(chapters) == 4
    assert chapters[0][0] == "1 总则"
    assert chapters[1][0] == "1.1 细则"
    assert chapters[2][0] == "1.1.1 补充条款"
    assert chapters[3][0] == "2 保险责任"
```

- [ ] **Step 2: Run new tests to verify they fail**

```bash
pytest tests/test_chapter_splitter.py::test_split_chinese_numeral_headings tests/test_chapter_splitter.py::test_split_hierarchical_numbered_headings -v
```

Expected: FAIL — new patterns not yet implemented.

- [ ] **Step 3: Update `src/chapter_splitter.py` with new patterns**

Replace the entire file content with:

```python
import re
from typing import List, Tuple

CHAPTER_PATTERN = re.compile(
    r"(?:^|\n)\s*(第[一二三四五六七八九十百千零\d]+章\s+[^\n]+)",
    re.MULTILINE,
)
ARTICLE_PATTERN = re.compile(
    r"(?:^|\n)\s*(第[一二三四五六七八九十百千零\d]+[条节]\s+[^\n]+)",
    re.MULTILINE,
)
CHINESE_NUM_PATTERN = re.compile(
    r"(?:^|\n)\s*([一二三四五六七八九十百千零]+、\s*[^\n]+)",
    re.MULTILINE,
)
NUMBERED_PATTERN = re.compile(
    r"(?:^|\n)\s*(\d+(?:\.\d+)*\s+[^\n]+)",
    re.MULTILINE,
)

PATTERNS = [CHAPTER_PATTERN, ARTICLE_PATTERN, CHINESE_NUM_PATTERN, NUMBERED_PATTERN]


def split_into_chapters(text: str) -> List[Tuple[str, str]]:
    """Split policy text into chapters/articles."""
    if not text or not text.strip():
        return []

    for pattern in PATTERNS:
        matches = list(pattern.finditer(text))
        if matches:
            chapters = []
            for i, match in enumerate(matches):
                title = match.group(1).strip()
                start = match.end()
                end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
                content = text[start:end].strip()
                chapters.append((title, content))
            return chapters

    return [("全文", text.strip())]
```

- [ ] **Step 4: Run all chapter_splitter tests**

```bash
pytest tests/test_chapter_splitter.py -v
```

Expected: 5 tests pass (3 existing + 2 new).

- [ ] **Step 5: Run full test suite**

```bash
pytest tests/ -v
```

Expected: All 18+ tests pass.

- [ ] **Step 6: Commit**

```bash
git add src/chapter_splitter.py tests/test_chapter_splitter.py
git commit -m "feat: support Chinese numeral, Arabic numeral, and hierarchical chapter formats"
```

---

## Self-Review Checklist

1. **Spec coverage:**
   - Chinese numeral + `、` format ✅
   - Arabic numeral + space format ✅
   - Hierarchical `1.1` / `1.1.1` format ✅
   - Existing `第X章` / `第X条` still works ✅

2. **Placeholder scan:** No placeholders found.

3. **Type consistency:** `split_into_chapters(text: str) -> List[Tuple[str, str]]` unchanged.
