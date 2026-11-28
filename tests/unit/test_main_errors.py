# AC#3: return 2 with non-empty stderr on invalid arguments or missing files;
# only negative --top exits 2.
#
# Subtask: main-invalid-args-exit-2
# Target: wordfreq/cli.py::main

import pytest

from wordfreq.cli import main


@pytest.fixture
def sample_input(tmp_path):
    path = tmp_path / "input.txt"
    path.write_text("the quick brown fox jumps over the lazy dog the end\n", encoding="utf-8")
    return path


@pytest.mark.parametrize(
    "argv_extra",
    [
        ["--top", "-1"],
        ["--top", "-10"],
    ],
    ids=["top-minus-one", "top-minus-ten"],
)
def test_main_negative_top_returns_2(sample_input, argv_extra):
    assert main([*argv_extra, str(sample_input)]) == 2


@pytest.mark.parametrize(
    "argv_extra",
    [
        ["--top", "-1"],
        ["--top", "-10"],
    ],
    ids=["top-minus-one", "top-minus-ten"],
)
def test_main_negative_top_writes_stderr(sample_input, argv_extra, capsys):
    main([*argv_extra, str(sample_input)])
    assert capsys.readouterr().err != ""


def test_main_min_len_zero_returns_2(sample_input):
    assert main(["--min-len", "0", str(sample_input)]) == 2


def test_main_min_len_zero_writes_stderr(sample_input, capsys):
    main(["--min-len", "0", str(sample_input)])
    assert capsys.readouterr().err != ""


@pytest.mark.parametrize(
    "argv",
    [
        ["--top", "abc"],
        ["--top", "1.5"],
        ["--min-len", "abc"],
        ["--min-len", "2.5"],
    ],
    ids=["top-non-integer-word", "top-float", "min-len-non-integer-word", "min-len-float"],
)
def test_main_non_integer_value_returns_2(sample_input, argv):
    assert main([*argv, str(sample_input)]) == 2


@pytest.mark.parametrize(
    "argv",
    [
        ["--top", "abc"],
        ["--top", "1.5"],
        ["--min-len", "abc"],
        ["--min-len", "2.5"],
    ],
    ids=["top-non-integer-word", "top-float", "min-len-non-integer-word", "min-len-float"],
)
def test_main_non_integer_value_writes_stderr(sample_input, argv, capsys):
    main([*argv, str(sample_input)])
    assert capsys.readouterr().err != ""


def test_main_missing_file_returns_2(tmp_path):
    missing = tmp_path / "does_not_exist.txt"
    assert main([str(missing)]) == 2


def test_main_missing_file_writes_stderr(tmp_path, capsys):
    missing = tmp_path / "does_not_exist.txt"
    main([str(missing)])
    assert capsys.readouterr().err != ""
