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


def split_into_chapters(text: str) -> List[Tuple[str, str]]:
    """Split policy text into chapters/articles."""
    if not text or not text.strip():
        return []

    # Collect matches from all patterns
    all_matches = []
    for pattern in PATTERNS:
        for match in pattern.finditer(text):
            all_matches.append((match.start(), match.end(), match.group(1).strip()))

    if not all_matches:
        return [("全文", text.strip())]

    # Sort by start position
    all_matches.sort(key=lambda x: x[0])

    # Deduplicate by start position
    seen_starts = set()
    unique_matches = []
    for start, end, title in all_matches:
        if start not in seen_starts:
            seen_starts.add(start)
            unique_matches.append((start, end, title))

    # Build chapters
    chapters = []
    for i, (start, end, title) in enumerate(unique_matches):
        next_start = unique_matches[i + 1][0] if i + 1 < len(unique_matches) else len(text)
        content = text[end:next_start].strip()
        chapters.append((title, content))

    # Deduplicate by title: if same title appears multiple times (table of contents vs body),
    # keep the one with longer content (the body copy)
    title_best = {}
    for title, content in chapters:
        if title not in title_best or len(content) > len(title_best[title]):
            title_best[title] = content

    # Reconstruct list in original order, keeping only the best version of each title
    seen = set()
    result = []
    for title, content in chapters:
        if title in seen:
            continue
        if content == title_best[title]:
            result.append((title, content))
            seen.add(title)

    return result
