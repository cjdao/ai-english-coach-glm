import argparse
import json
from pathlib import Path

import fitz

from src.config import Config
from src.llm import create_llm_provider
from src.llm.base import LLMProvider
from src.textbook.models import PageData, Lesson
from src.textbook.text_extractor import is_text_page, extract_text_page, page_to_image_bytes
from src.textbook.ocr_extractor import ocr_image
from src.textbook.cleaner import clean_text
from src.textbook.splitter import group_pages_by_lesson
from src.textbook.structurer import structure_lesson


def process_pdf(pdf_path: str, llm: LLMProvider = None) -> list[PageData]:
    """处理单个 PDF：逐页提取文字或 OCR。"""
    doc = fitz.open(pdf_path)
    pages = []

    for page in doc:
        if is_text_page(page):
            page_data = extract_text_page(page)
        else:
            image_bytes = page_to_image_bytes(page)
            page_data = ocr_image(image_bytes, page_num=page.number)
        pages.append(page_data)

    doc.close()
    return pages


def structure_pages(pages: list[PageData], llm: LLMProvider) -> list[Lesson]:
    """将页面分组按课文结构化。"""
    # 清洗文本
    for p in pages:
        p.text = clean_text(p.text)

    # 按课文切分
    groups = group_pages_by_lesson(pages)

    if not llm:
        # 无 LLM，返回原始数据
        return [
            Lesson(lesson_number=g["lesson_number"], raw_text=_combine(g["pages"]))
            for g in groups
        ]

    lessons = []
    for group in groups:
        combined = _combine(group["pages"])
        if not combined.strip():
            continue
        lesson = structure_lesson(combined, llm, lesson_hint=group["lesson_number"])
        if lesson:
            lessons.append(lesson)

    return lessons


def _combine(pages: list[PageData]) -> str:
    return "\n\n".join(p.text for p in pages if p.text.strip())


def save_lessons(lessons: list[Lesson], output_dir: str, book_name: str = ""):
    """保存结构化课文为 JSON 文件。"""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    for lesson in lessons:
        num = lesson.lesson_number or 0
        filename = f"lesson_{num:03d}.json" if num else "lesson_unknown.json"
        filepath = out / filename

        data = lesson.to_dict()
        data["book"] = book_name

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"  已保存 {len(lessons)} 课到 {out}")


def process_textbook_dir(input_dir: str, output_dir: str, llm: LLMProvider = None):
    """处理目录下所有 PDF 教材。"""
    input_path = Path(input_dir)

    for pdf_file in sorted(input_path.rglob("*.pdf")):
        # 书名 = 子文件夹名
        book_name = pdf_file.parent.name
        book_output = Path(output_dir) / book_name

        print(f"\n处理: {pdf_file.name}")
        print(f"  书名: {book_name}")
        print(f"  输出: {book_output}")

        pages = process_pdf(str(pdf_file), llm)
        print(f"  提取完成: {len(pages)} 页")

        text_count = sum(1 for p in pages if p.source == "text_extraction")
        ocr_count = sum(1 for p in pages if p.source == "ocr")
        print(f"  文字版: {text_count} 页, 扫描版: {ocr_count} 页")

        if llm:
            print("  结构化中...")
        else:
            print("  跳过结构化（无 LLM）")

        lessons = structure_pages(pages, llm)
        save_lessons(lessons, str(book_output), book_name)


def main():
    parser = argparse.ArgumentParser(description="教材处理工具")
    parser.add_argument("--input", default="./data/textbooks", help="教材 PDF 目录")
    parser.add_argument("--output", default="./data/textbooks", help="结构化 JSON 输出目录")
    parser.add_argument("--no-llm", action="store_true", help="不使用 LLM 结构化，只提取文本")
    parser.add_argument("--config", default="config.yaml", help="配置文件路径")
    args = parser.parse_args()

    llm = None
    if not args.no_llm:
        try:
            config = Config(args.config)
            llm = create_llm_provider(config.llm)
            print(f"LLM: {config.llm.get('provider')} / {config.llm.get('model')}")
        except Exception as e:
            print(f"LLM 初始化失败 ({e})，使用 --no-llm 模式")
            llm = None

    process_textbook_dir(args.input, args.output, llm)


if __name__ == "__main__":
    main()
