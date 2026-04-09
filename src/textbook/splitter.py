import re

from src.textbook.models import PageData


# 课文开头的常见标记
LESSON_PATTERNS = [
    re.compile(r"Lesson\s+(\d+)", re.IGNORECASE),
    re.compile(r"第\s*(\d+)\s*课"),
    re.compile(r"Unit\s+(\d+)", re.IGNORECASE),
    re.compile(r"L\s*(\d+)\s*[,.)]"),
]


def find_lesson_boundaries(pages: list[PageData]) -> list[tuple[int, int]]:
    """找到每课的起始和结束页码。

    跳过目录页中的 Lesson 标记。

    Returns:
        list of (start_page_index, end_page_index)
    """
    boundaries = []  # (page_index, lesson_number)

    for i, page in enumerate(pages):
        # 跳过目录页
        if _is_contents_page(page):
            continue

        # 只检查页面开头几行
        first_lines = page.text[:200] if page.text else ""
        for pattern in LESSON_PATTERNS:
            match = pattern.search(first_lines)
            if match:
                lesson_num = int(match.group(1))
                boundaries.append((i, lesson_num))
                break

    # 构建范围
    ranges = []
    for idx, (start_page, lesson_num) in enumerate(boundaries):
        if idx + 1 < len(boundaries):
            end_page = boundaries[idx + 1][0] - 1
        else:
            end_page = len(pages) - 1
        ranges.append((start_page, end_page, lesson_num))

    return ranges


# 目录页关键词（用来过滤目录中被误识别的条目）
CONTENTS_KEYWORDS = ["CONTENTS", "目录", "目　录", "Table of Contents"]


def _is_contents_page(page: PageData) -> bool:
    """判断是否是目录页。"""
    text = page.text[:300] if page.text else ""
    return any(kw in text for kw in CONTENTS_KEYWORDS)


def group_pages_by_lesson(pages: list[PageData]) -> list[dict]:
    """按课文切分页面，返回分组列表。

    自动过滤目录页。

    Returns:
        [{"lesson_number": int, "pages": [PageData, ...]}, ...]
    """
    ranges = find_lesson_boundaries(pages)

    if not ranges:
        # 没检测到课文边界，整个文件作为一组
        return [{"lesson_number": 0, "pages": pages}]

    groups = []
    for start, end, lesson_num in ranges:
        group_pages = pages[start:end + 1]

        # 过滤：只有 1 页且内容极短（<100字符），可能是误识别
        if len(group_pages) == 1 and len(group_pages[0].text.strip()) < 100:
            continue

        groups.append({
            "lesson_number": lesson_num,
            "pages": group_pages,
        })

    return groups
