import pytest

from src.textbook.models import Lesson, Vocabulary, Exercise, PageData
from src.textbook.cleaner import clean_text
from src.textbook.splitter import group_pages_by_lesson


class TestModels:
    def test_lesson_to_dict(self):
        lesson = Lesson(
            lesson_number=1,
            title="Hello",
            text="Hello world",
            vocabulary=[Vocabulary(word="hello", definition="你好")],
            grammar_points=["greeting"],
            exercises=[Exercise(type="comprehension", question="Say hi", answer="Hello")],
        )
        d = lesson.to_dict()
        assert d["lesson_number"] == 1
        assert d["title"] == "Hello"
        assert len(d["vocabulary"]) == 1
        assert d["vocabulary"][0]["word"] == "hello"
        assert len(d["exercises"]) == 1

    def test_lesson_defaults(self):
        lesson = Lesson()
        assert lesson.lesson_number == 0
        assert lesson.vocabulary == []
        assert lesson.exercises == []


class TestCleaner:
    def test_merge_hyphenated_words(self):
        text = "This is a test\nword that is hyphen-\nated."
        result = clean_text(text)
        assert "hyphenated" in result

    def test_remove_page_numbers(self):
        text = "Some text\n\n42\n\nMore text"
        result = clean_text(text)
        assert "42" not in result.split("\n")

    def test_collapse_blank_lines(self):
        text = "Line 1\n\n\n\n\nLine 2"
        result = clean_text(text)
        assert result.count("\n\n") <= 1

    def test_strip_whitespace(self):
        text = "  hello  \n  world  "
        result = clean_text(text)
        assert result.startswith("hello")
        assert result.endswith("world")


class TestSplitter:
    def test_split_by_lesson(self):
        pages = [
            PageData(page_num=0, source="ocr", text="Lesson 1\nExcuse me!"),
            PageData(page_num=1, source="ocr", text="New words and expressions"),
            PageData(page_num=2, source="ocr", text="Lesson 2\nIs this your pen?"),
            PageData(page_num=3, source="ocr", text="New words and expressions"),
        ]
        groups = group_pages_by_lesson(pages)
        assert len(groups) == 2
        assert groups[0]["lesson_number"] == 1
        assert len(groups[0]["pages"]) == 2
        assert groups[1]["lesson_number"] == 2

    def test_filter_contents_page(self):
        pages = [
            PageData(page_num=0, source="ocr", text="CONTENTS\n目录\nLesson 1 ... 5\nLesson 2 ... 10"),
            PageData(page_num=1, source="ocr",
                     text="Lesson 1\nExcuse me!\nListen to the tape then answer this question. "
                          "Whose handbag is it? This is a full lesson with enough content to pass the filter."),
            PageData(page_num=2, source="ocr",
                     text="New words and expressions\nexcuse /iks'kjuiz/ v. 原谅\nhandbag /handbaeg/ n. 手提包"),
        ]
        groups = group_pages_by_lesson(pages)
        assert len(groups) == 1
        assert groups[0]["lesson_number"] == 1

    def test_no_boundaries(self):
        pages = [
            PageData(page_num=0, source="ocr", text="Just some text"),
            PageData(page_num=1, source="ocr", text="More text"),
        ]
        groups = group_pages_by_lesson(pages)
        assert len(groups) == 1
        assert groups[0]["lesson_number"] == 0

    def test_filter_short_single_page(self):
        pages = [
            PageData(page_num=0, source="ocr", text="Lesson 5\nhi"),  # < 100 chars
            PageData(page_num=1, source="ocr", text="Lesson 6\nA real lesson with enough content here"),
        ]
        groups = group_pages_by_lesson(pages)
        # Lesson 5 should be filtered (single page, <100 chars)
        assert all(g["lesson_number"] != 5 for g in groups)
