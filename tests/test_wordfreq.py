"""Unit and CLI tests for the wordfreq package."""

from __future__ import annotations

import io
import json
import subprocess
import sys
from pathlib import Path

import pytest

from wordfreq.cli import count_words, format_table, main

REPO_ROOT = Path(__file__).resolve().parent.parent


def _write_sample(tmp_path: Path, text: str, name: str = "sample.txt") -> Path:
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return path


def _run_module(*args: str, stdin: str = "") -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "wordfreq", *args],
        cwd=REPO_ROOT,
        input=stdin,
        capture_output=True,
        text=True,
        check=False,
    )


def test_count_words_basic_ranking() -> None:
    text = "Apple banana apple, cherry! Banana apple."
    assert count_words(text) == [("apple", 3), ("banana", 2), ("cherry", 1)]


def test_format_table_tsv() -> None:
    assert format_table([("apple", 3), ("banana", 2)]) == "apple\t3\nbanana\t2"


def test_cli_top_and_min_len(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("to be or not to be that is the question", encoding="utf-8")
    rc = main([str(sample), "--min-len", "3", "--top", "2"])
    assert rc == 0
    out = capsys.readouterr().out
    assert out.strip().splitlines() == ["not\t1", "question\t1"]


# --- count_words unit tests -------------------------------------------------


@pytest.mark.parametrize("text", ["b a c a b", "c b a b a", "a b c a b"])
def test_count_words_ties_are_broken_alphabetically(text: str) -> None:
    assert count_words(text) == [("a", 2), ("b", 2), ("c", 1)]


def test_count_words_tie_break_decides_which_words_survive_top() -> None:
    assert count_words("zebra mango apple", top=2) == [("apple", 1), ("mango", 1)]


def test_count_words_lowercases_by_default() -> None:
    assert count_words("Apple APPLE apple") == [("apple", 3)]


def test_count_words_ignore_case_false_preserves_case() -> None:
    assert count_words("Apple apple APPLE", ignore_case=False) == [
        ("APPLE", 1),
        ("Apple", 1),
        ("apple", 1),
    ]


def test_count_words_tokens_are_ascii_alphanumeric_runs() -> None:
    assert count_words("don't re-use 3rd café") == [
        ("3rd", 1),
        ("caf", 1),
        ("don", 1),
        ("re", 1),
        ("t", 1),
        ("use", 1),
    ]


def test_count_words_min_len_filters_short_words() -> None:
    assert count_words("a an the an", min_len=2) == [("an", 2), ("the", 1)]


def test_count_words_top_zero_returns_no_rows() -> None:
    assert count_words("a b", top=0) == []


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"min_len": 0}, "min_len must be >= 1"),
        ({"min_len": -1}, "min_len must be >= 1"),
        ({"top": -1}, "top must be >= 0"),
    ],
)
def test_count_words_rejects_invalid_arguments(kwargs: dict[str, int], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        count_words("a b c", **kwargs)


def test_format_table_empty_returns_empty_string() -> None:
    assert format_table([]) == ""


# --- main() CLI tests -------------------------------------------------------


def test_cli_tsv_output_ends_with_single_newline(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = _write_sample(tmp_path, "b a b")
    assert main([str(sample)]) == 0
    assert capsys.readouterr().out == "b\t2\na\t1\n"


def test_cli_tie_breaking_is_alphabetical(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = _write_sample(tmp_path, "pear fig apple fig pear kiwi")
    assert main([str(sample)]) == 0
    assert capsys.readouterr().out == "fig\t2\npear\t2\napple\t1\nkiwi\t1\n"


def test_cli_case_sensitive_preserves_case(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = _write_sample(tmp_path, "Apple apple APPLE apple")
    assert main([str(sample), "--case-sensitive"]) == 0
    assert capsys.readouterr().out == "apple\t2\nAPPLE\t1\nApple\t1\n"


def test_cli_reads_stdin_when_no_path_given(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("Hello hello world\n"))
    assert main([]) == 0
    assert capsys.readouterr().out == "hello\t2\nworld\t1\n"


def test_cli_dash_path_reads_stdin(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("one two"))
    assert main(["-"]) == 0
    assert capsys.readouterr().out == "one\t1\ntwo\t1\n"


def test_cli_stdin_honors_case_sensitive(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("Hi hi"))
    assert main(["--case-sensitive"]) == 0
    assert capsys.readouterr().out == "Hi\t1\nhi\t1\n"


def test_cli_empty_tsv_output_prints_nothing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = _write_sample(tmp_path, "!!! --- ...")
    assert main([str(sample)]) == 0
    assert capsys.readouterr().out == ""


def test_cli_top_zero_succeeds_with_no_rows(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = _write_sample(tmp_path, "alpha beta")
    assert main([str(sample), "--top", "0"]) == 0
    assert capsys.readouterr().out == ""


def test_cli_json_output_is_array_with_single_trailing_newline(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = _write_sample(tmp_path, "b a b")
    assert main(["--json", str(sample)]) == 0
    out = capsys.readouterr().out
    assert out.endswith("\n")
    assert not out.endswith("\n\n")
    assert json.loads(out) == [{"word": "b", "count": 2}, {"word": "a", "count": 1}]


def test_cli_json_empty_input_prints_empty_array(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = _write_sample(tmp_path, "")
    assert main(["--json", str(sample)]) == 0
    assert capsys.readouterr().out == "[]\n"


def test_cli_json_top_zero_prints_empty_array(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = _write_sample(tmp_path, "alpha beta")
    assert main(["--json", "--top", "0", str(sample)]) == 0
    assert capsys.readouterr().out == "[]\n"


@pytest.mark.parametrize(
    "extra_args",
    [
        ["--top", "-1"],
        ["--top", "abc"],
        ["--top"],
        ["--min-len", "0"],
        ["--min-len", "-2"],
        ["--min-len", "x"],
        ["--unknown-flag"],
    ],
)
def test_cli_invalid_arguments_exit_2_with_stderr(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], extra_args: list[str]
) -> None:
    sample = _write_sample(tmp_path, "alpha beta")
    assert main([str(sample), *extra_args]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err != ""


def test_cli_missing_file_exits_2_with_stderr(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    missing = tmp_path / "missing.txt"
    assert main([str(missing)]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "cannot read" in captured.err
    assert str(missing) in captured.err


# --- python -m wordfreq tests -----------------------------------------------


def test_python_m_wordfreq_reads_file(tmp_path: Path) -> None:
    sample = _write_sample(tmp_path, "b a b")
    result = _run_module(str(sample))
    assert result.returncode == 0
    assert result.stdout == "b\t2\na\t1\n"


def test_python_m_wordfreq_reads_stdin_by_default() -> None:
    result = _run_module(stdin="b a b\n")
    assert result.returncode == 0
    assert result.stdout == "b\t2\na\t1\n"


def test_python_m_wordfreq_json_output_ends_with_single_newline(tmp_path: Path) -> None:
    sample = _write_sample(tmp_path, "b a b")
    result = _run_module("--json", str(sample))
    assert result.returncode == 0
    assert result.stdout.endswith("\n")
    assert not result.stdout.endswith("\n\n")
    assert json.loads(result.stdout) == [{"word": "b", "count": 2}, {"word": "a", "count": 1}]


def test_python_m_wordfreq_invalid_argument_exits_2() -> None:
    result = _run_module("--top", "-1", stdin="a b")
    assert result.returncode == 2
    assert result.stdout == ""
    assert result.stderr != ""


def test_python_m_wordfreq_missing_file_exits_2(tmp_path: Path) -> None:
    result = _run_module(str(tmp_path / "missing.txt"))
    assert result.returncode == 2
    assert result.stdout == ""
    assert result.stderr != ""
