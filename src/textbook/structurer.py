import json

from src.llm.base import LLMProvider
from src.textbook.models import Lesson, Vocabulary, Exercise


STRUCTURE_PROMPT = """以下是从英语教材中提取的原始文本，可能包含 OCR 错误或格式混乱。

请整理成以下 JSON 格式：
{
  "lesson_number": 课号（整数）,
  "title": "课文标题",
  "text": "课文正文完整内容",
  "vocabulary": [{"word": "英文单词", "phonetic": "音标", "definition": "中文释义", "example": "例句"}],
  "grammar_points": ["语法点1", "语法点2"],
  "exercises": [{"type": "comprehension/vocabulary/grammar/translation", "question": "题目内容", "answer": "答案"}]
}

原始文本：
---
{raw_text}
---

要求：
1. 修正明显的 OCR 错误（如 thc→the, 0→o）
2. 严格分离课文正文和词汇表
3. 如果无法区分词汇和课文，把主要内容放在 text 字段
4. 练习题保留完整题干
5. 只输出 JSON，不要其他内容"""


def structure_lesson(raw_text: str, llm: LLMProvider, lesson_hint: int = 0) -> Lesson | None:
    """用 LLM 将原始文本整理成结构化 Lesson。"""
    prompt = STRUCTURE_PROMPT.format(raw_text=raw_text)

    try:
        response = llm.generate(prompt)
        content = response.content.strip()

        # 提取 JSON（LLM 可能输出 markdown 代码块包裹的内容）
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()

        data = json.loads(content)
    except (json.JSONDecodeError, Exception) as e:
        return Lesson(
            lesson_number=lesson_hint,
            raw_text=raw_text,
            text=f"[结构化失败: {e}]",
        )

    vocab_list = [
        Vocabulary(
            word=v.get("word", ""),
            phonetic=v.get("phonetic", ""),
            definition=v.get("definition", ""),
            example=v.get("example", ""),
        )
        for v in data.get("vocabulary", [])
    ]

    exercise_list = [
        Exercise(
            type=e.get("type", ""),
            question=e.get("question", ""),
            answer=e.get("answer", ""),
        )
        for e in data.get("exercises", [])
    ]

    return Lesson(
        lesson_number=data.get("lesson_number", lesson_hint),
        title=data.get("title", ""),
        text=data.get("text", ""),
        vocabulary=vocab_list,
        grammar_points=data.get("grammar_points", []),
        exercises=exercise_list,
        raw_text=raw_text,
    )
