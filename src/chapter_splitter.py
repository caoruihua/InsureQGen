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


def split_into_chapters(text: str) -> List[Tuple[str, str]]:
    """Split policy text into chapters/articles."""
    if not text or not text.strip():
        return []

    matches = list(CHAPTER_PATTERN.finditer(text))
    pattern = CHAPTER_PATTERN
    if not matches:
        matches = list(ARTICLE_PATTERN.finditer(text))
        pattern = ARTICLE_PATTERN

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
