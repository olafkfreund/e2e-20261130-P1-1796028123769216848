# AC#3: `main` and `python -m wordfreq` read from `sys.stdin` by default when no
# `path` argument is given (or when `path` is "-"), honor `--case-sensitive`,
# `--top`, `--min-len`, and `--json`, terminate non-empty TSV output and `--json`
# output with a final `\n` (writing nothing for empty TSV output), and return `0`
# on success or `2` with non-empty `stderr` on invalid arguments or missing files.
# `--top 0` succeeds with exit `0` and no rows; only a negative `--top` exits `2`.

import io
import json
import subprocess
import sys

import pytest

from wordfreq.cli import main

SAMPLE = "apple apple banana Apple cherry cherry cherry"


@pytest.fixture
def stdin_text(monkeypatch):
    def _set(text):
        monkeypatch.setattr(sys, "stdin", io.StringIO(text))

    return _set


def test_main_default_stdin_reads_sys_stdin_tsv_rows(stdin_text, capsys):
    stdin_text(SAMPLE)
    main([])
    assert capsys.readouterr().out == "apple\t3\ncherry\t3\nbanana\t1\n"


def test_main_dash_path_reads_sys_stdin(stdin_text, capsys):
    stdin_text(SAMPLE)
    main(["-"])
    assert capsys.readouterr().out == "apple\t3\ncherry\t3\nbanana\t1\n"


def test_main_default_stdin_returns_zero_on_success(stdin_text):
    stdin_text(SAMPLE)
    assert main([]) == 0


def test_main_case_sensitive_keeps_case_variants_separate(stdin_text, capsys):
    stdin_text(SAMPLE)
    main(["--case-sensitive"])
    assert capsys.readouterr().out == (
        "cherry\t3\napple\t2\nApple\t1\nbanana\t1\n"
    )


def test_main_top_limits_output_rows(stdin_text, capsys):
    stdin_text(SAMPLE)
    main(["--top", "2"])
    assert capsys.readouterr().out == "apple\t3\ncherry\t3\n"


def test_main_top_zero_returns_zero(stdin_text):
    stdin_text(SAMPLE)
    assert main(["--top", "0"]) == 0


def test_main_top_zero_emits_no_rows(stdin_text, capsys):
    stdin_text(SAMPLE)
    main(["--top", "0"])
    assert capsys.readouterr().out == ""


def test_main_negative_top_returns_two(stdin_text):
    stdin_text(SAMPLE)
    assert main(["--top", "-1"]) == 2


def test_main_negative_top_writes_stderr(stdin_text, capsys):
    stdin_text(SAMPLE)
    main(["--top", "-1"])
    assert capsys.readouterr().err != ""


def test_main_min_len_filters_short_words(stdin_text, capsys):
    stdin_text(SAMPLE)
    main(["--min-len", "6"])
    assert capsys.readouterr().out == "cherry\t3\nbanana\t1\n"


def test_main_json_flag_outputs_parseable_json(stdin_text, capsys):
    stdin_text(SAMPLE)
    main(["--json"])
    json.loads(capsys.readouterr().out)


def test_main_json_output_ends_with_newline(stdin_text, capsys):
    stdin_text(SAMPLE)
    main(["--json"])
    assert capsys.readouterr().out.endswith("\n")


def test_main_tsv_output_ends_with_newline(stdin_text, capsys):
    stdin_text(SAMPLE)
    main([])
    assert capsys.readouterr().out.endswith("\n")


def test_main_empty_tsv_output_writes_nothing(stdin_text, capsys):
    stdin_text("")
    main([])
    assert capsys.readouterr().out == ""


def test_main_empty_tsv_output_returns_zero(stdin_text):
    stdin_text("")
    assert main([]) == 0


def test_main_missing_file_returns_two(tmp_path):
    assert main([str(tmp_path / "does_not_exist.txt")]) == 2


def test_main_missing_file_writes_stderr(tmp_path, capsys):
    main([str(tmp_path / "does_not_exist.txt")])
    assert capsys.readouterr().err != ""


def test_python_m_wordfreq_reads_stdin_and_ends_with_newline():
    result = subprocess.run(
        [sys.executable, "-m", "wordfreq"],
        input=SAMPLE,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.stdout.endswith("\n")
