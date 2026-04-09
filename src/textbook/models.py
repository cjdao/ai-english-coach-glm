from dataclasses import dataclass, field


@dataclass
class Vocabulary:
    word: str
    definition: str = ""
    phonetic: str = ""
    example: str = ""


@dataclass
class Exercise:
    type: str              # comprehension / vocabulary / grammar / translation
    question: str = ""
    answer: str = ""


@dataclass
class Lesson:
    lesson_number: int = 0
    title: str = ""
    text: str = ""
    vocabulary: list[Vocabulary] = field(default_factory=list)
    grammar_points: list[str] = field(default_factory=list)
    exercises: list[Exercise] = field(default_factory=list)
    raw_text: str = ""     # OCR 原始文本，用于调试

    def to_dict(self) -> dict:
        return {
            "lesson_number": self.lesson_number,
            "title": self.title,
            "text": self.text,
            "vocabulary": [
                {"word": v.word, "phonetic": v.phonetic,
                 "definition": v.definition, "example": v.example}
                for v in self.vocabulary
            ],
            "grammar_points": self.grammar_points,
            "exercises": [
                {"type": e.type, "question": e.question, "answer": e.answer}
                for e in self.exercises
            ],
        }


@dataclass
class PageData:
    page_num: int
    source: str            # "text_extraction" or "ocr"
    text: str
    blocks: list[dict] = field(default_factory=list)
