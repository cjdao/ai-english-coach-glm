import io

import numpy as np
from PIL import Image
from rapidocr_onnxruntime import RapidOCR

from src.textbook.models import PageData


_ocr_engine = None


def _get_ocr():
    global _ocr_engine
    if _ocr_engine is None:
        _ocr_engine = RapidOCR()
    return _ocr_engine


def ocr_image(image_bytes: bytes, page_num: int = -1) -> PageData:
    """对图片字节执行 OCR，返回 PageData。"""
    img = Image.open(io.BytesIO(image_bytes))
    img_array = np.array(img)

    ocr = _get_ocr()
    result, _ = ocr(img_array)

    lines = []
    if result:
        for item in result:
            lines.append({
                "text": item[1],
                "confidence": float(item[2]),
                "bbox": item[0],
            })

    full_text = "\n".join(line["text"] for line in lines)

    return PageData(
        page_num=page_num,
        source="ocr",
        text=full_text,
        blocks=lines,
    )
