import re
from typing import List, Tuple

CHAPTER_PATTERN = re.compile(
    r"(?:^|\n)\s*(第[一二三四五六七八九十百千零\d]+章[ \t]+[^\n]+)",
    re.MULTILINE,
)
ARTICLE_PATTERN = re.compile(
    r"(?:^|\n)\s*(第[一二三四五六七八九十百千零\d]+[条节][ \t]+[^\n]+)",
    re.MULTILINE,
)
CHINESE_NUM_PATTERN = re.compile(
    r"(?:^|\n)\s*([一二三四五六七八九十百千零]+、[ \t]*[^\s\n][^\n]*)",
    re.MULTILINE,
)
NUMBERED_PATTERN = re.compile(
    r"(?:^|\n)\s*(\d+(?:\.\d+)*[ \t]+[^\s\n][^\n]{0,35})",
    re.MULTILINE,
)

PATTERNS = [CHAPTER_PATTERN, ARTICLE_PATTERN, CHINESE_NUM_PATTERN, NUMBERED_PATTERN]


def _split_with_matches(text: str, matches: list) -> List[Tuple[str, str]]:
    """Helper: split text by a list of regex match objects."""
    if not matches:
        return [("全文", text.strip())]

    matches = sorted(matches, key=lambda m: m.start())

    # Deduplicate by start position
    seen_starts = set()
    unique_matches = []
    for match in matches:
        if match.start() not in seen_starts:
            seen_starts.add(match.start())
            unique_matches.append(match)

    chapters = []
    for i, match in enumerate(unique_matches):
        title = match.group(1).strip()
        start = match.end()
        end = unique_matches[i + 1].start() if i + 1 < len(unique_matches) else len(text)
        content = text[start:end].strip()
        chapters.append((title, content))

    return chapters


def split_into_chapters(text: str) -> List[Tuple[str, str]]:
    """Split policy text into chapters/articles."""
    if not text or not text.strip():
        return []

    # Priority 1: traditional chapter format (第X章)
    matches = list(CHAPTER_PATTERN.finditer(text))
    if matches:
        return _split_with_matches(text, matches)

    # Priority 2: traditional article format (第X条/节)
    matches = list(ARTICLE_PATTERN.finditer(text))
    if matches:
        return _split_with_matches(text, matches)

    # Priority 3: new formats — merge Chinese numeral and numbered headings
    new_matches = []
    for pattern in [CHINESE_NUM_PATTERN, NUMBERED_PATTERN]:
        new_matches.extend(pattern.finditer(text))

    if new_matches:
        chapters = _split_with_matches(text, new_matches)
        # Deduplicate by title: keep the one with longer content (body over table of contents)
        title_best = {}
        for title, content in chapters:
            if title not in title_best or len(content) > len(title_best[title]):
                title_best[title] = content

        seen = set()
        result = []
        for title, content in chapters:
            if title in seen:
                continue
            if content == title_best[title]:
                result.append((title, content))
                seen.add(title)
        return result

    return [("全文", text.strip())]
