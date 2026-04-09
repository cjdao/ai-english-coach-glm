import re


def clean_text(text: str) -> str:
    """清洗 OCR 或提取的原始文本。"""
    # 统一换行符
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # 去除常见页眉页脚模式
    text = re.sub(r"^\s*\d+\s*$", "", text, flags=re.MULTILINE)  # 独立数字（页码）
    text = re.sub(r"新概念英语.*?第\s*\d+\s*页", "", text)

    # 合并被换行打断的英文单词（行尾连字符）
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)

    # 多个空行合并为两个换行
    text = re.sub(r"\n{3,}", "\n\n", text)

    # 去除行首行尾空白
    lines = [line.strip() for line in text.split("\n")]
    text = "\n".join(lines)

    return text.strip()
