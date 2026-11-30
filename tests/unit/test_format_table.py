# AC#2: format_table formats rows as word\tcount lines separated by \n and returns "" for empty input
import pytest

from wordfreq.cli import format_table


def test_format_table_two_rows_joined_with_newline_as_word_tab_count():
    rows = [("apple", 3), ("banana", 1)]

    result = format_table(rows)

    assert result == "apple\t3\nbanana\t1"


def test_format_table_single_row_is_word_tab_count():
    rows = [("apple", 3)]

    result = format_table(rows)

    assert result == "apple\t3"


def test_format_table_empty_input_returns_empty_string():
    result = format_table([])

    assert result == ""


@pytest.mark.parametrize(
    "rows,expected",
    [
        ([("the", 10), ("cat", 2), ("sat", 1)], "the\t10\ncat\t2\nsat\t1"),
        ([("zebra", 100)], "zebra\t100"),
    ],
    ids=["three_rows_in_given_order", "single_row_multi_digit_count"],
)
def test_format_table_rows_preserve_order_and_separators(rows, expected):
    result = format_table(rows)

    assert result == expected
