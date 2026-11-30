# AC#3: main and `python -m wordfreq` read from sys.stdin by default and return 0 or 2
# Criterion: running `python -m wordfreq` as a subprocess reads stdin, prints ranked
# output and exits 0; it exits 2 for a missing file.
import subprocess
import sys

import pytest


@pytest.fixture
def run_module():
    def _run(*args, stdin_text=""):
        return subprocess.run(
            [sys.executable, "-m", "wordfreq", *args],
            input=stdin_text,
            capture_output=True,
            text=True,
            timeout=30,
        )

    return _run


def test_module_entrypoint_stdin_exits_zero(run_module):
    result = run_module(stdin_text="apple apple apple banana banana cherry\n")
    assert result.returncode == 0


def test_module_entrypoint_stdin_prints_ranked_output(run_module):
    result = run_module(stdin_text="apple apple apple banana banana cherry\n")
    assert result.stdout.index("apple") < result.stdout.index("banana")


def test_module_entrypoint_missing_file_exits_two(run_module, tmp_path):
    missing = tmp_path / "does_not_exist.txt"
    result = run_module(str(missing))
    assert result.returncode == 2
