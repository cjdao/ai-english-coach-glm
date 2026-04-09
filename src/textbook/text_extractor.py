import fitz

from src.textbook.models import PageData


TEXT_THRESHOLD = 50  # 字符少于此值视为扫描页


def is_text_page(page) -> bool:
    """判断页面是否为文字版。"""
    return len(page.get_text().strip()) >= TEXT_THRESHOLD


def extract_text_page(page) -> PageData:
    """提取文字版 PDF 页面。"""
    blocks = []
    for block in page.get_text("dict")["blocks"]:
        if block["type"] != 0:
            continue
        block_text = "".join(
            span["text"]
            for line in block.get("lines", [])
            for span in line.get("spans", [])
        )
        blocks.append({"text": block_text, "bbox": block["bbox"]})

    return PageData(
        page_num=page.number,
        source="text_extraction",
        text=page.get_text(),
        blocks=blocks,
    )


def page_to_image_bytes(page, dpi: int = 200) -> bytes:
    """将 PDF 页面转为 PNG 图片字节。"""
    pix = page.get_pixmap(dpi=dpi)
    return pix.tobytes("png")
