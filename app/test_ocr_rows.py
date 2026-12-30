
from extraction.ocr_table_extractor import group_words_into_rows


def make_word(text, x, y, height=10):
    return {
        "text": text,
        "x": x,
        "y": y,
        "width": 20,
        "height": height,
        "confidence": 95.0
    }


def test_words_on_same_line_are_grouped():
    words = [
        make_word("Customer", 10, 10),
        make_word("ID", 40, 10),
        make_word("1001", 150, 11),
    ]

    rows = group_words_into_rows(words, y_tolerance=5)

    assert len(rows) == 1
    assert [word["text"] for word in rows[0]] == [
        "Customer", "ID", "1001"
    ]


def test_words_on_different_lines_are_separated():
    words = [
        make_word("Customer", 10, 10),
        make_word("1001", 150, 10),
        make_word("Name", 10, 40),
        make_word("Rahul", 150, 40),
    ]

    rows = group_words_into_rows(words, y_tolerance=5)

    assert len(rows) == 2


def test_words_are_sorted_by_position():
    words = [
        make_word("1001", 150, 10),
        make_word("Customer", 10, 10),
    ]

    rows = group_words_into_rows(words, y_tolerance=5)

    assert [word["text"] for word in rows[0]] == [
        "Customer", "1001"
    ]


def test_empty_input_returns_empty_rows():
    assert group_words_into_rows([]) == []
