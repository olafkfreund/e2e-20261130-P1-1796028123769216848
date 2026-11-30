# AC#3: return 0 on success or 2 with non-empty stderr on invalid arguments or missing files; --top 0 succeeds
#
# Verify main returns 0 on success including --top 0 with no rows, and 2 with
# non-empty stderr for negative --top, invalid --min-len, bad arguments and
# missing files.

import pytest

from wordfreq.cli import main


@pytest.fixture
def text_file(tmp_path):
    path = tmp_path / "input.txt"
    path.write_text("the quick brown fox jumps over the lazy dog the end\n", encoding="utf-8")
    return path


@pytest.fixture
def empty_file(tmp_path):
    path = tmp_path / "empty.txt"
    path.write_text("", encoding="utf-8")
    return path


def test_main_valid_file_returns_zero(text_file):
    assert main([str(text_file)]) == 0


def test_main_top_zero_with_no_rows_returns_zero(empty_file):
    assert main(["--top", "0", str(empty_file)]) == 0


def test_main_top_zero_with_rows_returns_zero(text_file):
    assert main(["--top", "0", str(text_file)]) == 0


def test_main_negative_top_returns_two(text_file):
    assert main(["--top", "-1", str(text_file)]) == 2


def test_main_negative_top_writes_nonempty_stderr(text_file, capsys):
    main(["--top", "-1", str(text_file)])
    assert capsys.readouterr().err != ""


@pytest.mark.parametrize(
    "bad_min_len",
    ["abc", "-3", "1.5"],
    ids=["non_numeric", "negative", "fractional"],
)
def test_main_invalid_min_len_returns_two(text_file, bad_min_len):
    assert main(["--min-len", bad_min_len, str(text_file)]) == 2


@pytest.mark.parametrize(
    "bad_min_len",
    ["abc", "-3", "1.5"],
    ids=["non_numeric", "negative", "fractional"],
)
def test_main_invalid_min_len_writes_nonempty_stderr(text_file, capsys, bad_min_len):
    main(["--min-len", bad_min_len, str(text_file)])
    assert capsys.readouterr().err != ""


def test_main_unknown_flag_returns_two(text_file):
    assert main(["--no-such-flag", str(text_file)]) == 2


def test_main_unknown_flag_writes_nonempty_stderr(text_file, capsys):
    main(["--no-such-flag", str(text_file)])
    assert capsys.readouterr().err != ""


def test_main_missing_file_returns_two(tmp_path):
    assert main([str(tmp_path / "does_not_exist.txt")]) == 2


def test_main_missing_file_writes_nonempty_stderr(tmp_path, capsys):
    main([str(tmp_path / "does_not_exist.txt")])
    assert capsys.readouterr().err != ""
