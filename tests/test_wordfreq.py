"""Unit and CLI tests for the wordfreq package."""

from __future__ import annotations

import io
import json
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from wordfreq.cli import count_words, format_table, main

if TYPE_CHECKING:
    from collections.abc import Sequence

REPO_ROOT = Path(__file__).resolve().parent.parent


def _run_module(
    args: Sequence[str], stdin: str = ""
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "wordfreq", *args],
        input=stdin,
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
        check=False,
        timeout=60,
    )


def test_count_words_basic_ranking() -> None:
    text = "Apple banana apple, cherry! Banana apple."
    assert count_words(text) == [("apple", 3), ("banana", 2), ("cherry", 1)]


def test_count_words_ties_break_alphabetically() -> None:
    text = "pear fig apple fig pear kiwi"
    assert count_words(text) == [
        ("fig", 2),
        ("pear", 2),
        ("apple", 1),
        ("kiwi", 1),
    ]


def test_count_words_tokens_are_ascii_alphanumeric() -> None:
    text = "don't café 42 42"
    assert count_words(text) == [("42", 2), ("caf", 1), ("don", 1), ("t", 1)]


def test_count_words_lowercases_by_default() -> None:
    assert count_words("Apple APPLE apple") == [("apple", 3)]


def test_count_words_preserves_case_when_not_ignoring_case() -> None:
    assert count_words("Apple apple APPLE apple", ignore_case=False) == [
        ("apple", 2),
        ("APPLE", 1),
        ("Apple", 1),
    ]


def test_count_words_min_len_filters_short_tokens() -> None:
    assert count_words("a an the to be", min_len=2) == [
        ("an", 1),
        ("be", 1),
        ("the", 1),
        ("to", 1),
    ]


def test_count_words_top_limits_rows() -> None:
    assert count_words("a b c a b a", top=2) == [("a", 3), ("b", 2)]


def test_count_words_top_zero_returns_no_rows() -> None:
    assert count_words("a b c", top=0) == []


def test_count_words_empty_text_returns_empty_list() -> None:
    assert count_words("") == []


def test_count_words_rejects_min_len_below_one() -> None:
    with pytest.raises(ValueError, match="min_len must be >= 1"):
        count_words("a", min_len=0)


def test_count_words_rejects_negative_top() -> None:
    with pytest.raises(ValueError, match="top must be >= 0"):
        count_words("a", top=-1)


def test_format_table_tsv() -> None:
    assert format_table([("apple", 3), ("banana", 2)]) == "apple\t3\nbanana\t2"


def test_format_table_empty_returns_empty_string() -> None:
    assert format_table([]) == ""


def test_cli_top_and_min_len(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("to be or not to be that is the question", encoding="utf-8")
    rc = main([str(sample), "--min-len", "3", "--top", "2"])
    assert rc == 0
    out = capsys.readouterr().out
    assert out.strip().splitlines() == ["not\t1", "question\t1"]


def test_cli_reads_stdin_by_default(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("b a b\n"))
    assert main([]) == 0
    assert capsys.readouterr().out == "b\t2\na\t1\n"


def test_cli_dash_path_reads_stdin(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("b a b\n"))
    assert main(["-"]) == 0
    assert capsys.readouterr().out == "b\t2\na\t1\n"


def test_cli_default_is_case_insensitive(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("Apple apple"))
    assert main([]) == 0
    assert capsys.readouterr().out == "apple\t2\n"


def test_cli_case_sensitive_keeps_case_distinct(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("Apple apple"))
    assert main(["--case-sensitive"]) == 0
    assert capsys.readouterr().out == "Apple\t1\napple\t1\n"


def test_cli_tsv_ends_with_single_newline(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("one two two"))
    assert main([]) == 0
    out = capsys.readouterr().out
    assert out == "two\t2\none\t1\n"
    assert out.endswith("\n")
    assert not out.endswith("\n\n")


def test_cli_empty_tsv_prints_nothing(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("!!! ???"))
    assert main([]) == 0
    assert capsys.readouterr().out == ""


def test_cli_top_zero_succeeds_with_no_rows(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("a b c"))
    assert main(["--top", "0"]) == 0
    assert capsys.readouterr().out == ""


def test_cli_json_output_ends_with_single_newline(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("b a b\n"))
    assert main(["--json"]) == 0
    out = capsys.readouterr().out
    assert json.loads(out) == [{"word": "b", "count": 2}, {"word": "a", "count": 1}]
    assert out.endswith("\n")
    assert not out.endswith("\n\n")


def test_cli_json_empty_input_emits_empty_array(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO(""))
    assert main(["--json"]) == 0
    assert capsys.readouterr().out == "[]\n"


@pytest.mark.parametrize(
    "args",
    [
        ["--top", "-1"],
        ["--min-len", "0"],
        ["--min-len", "-3"],
        ["--top", "abc"],
        ["--min-len", "x"],
        ["--unknown-flag"],
    ],
)
def test_cli_invalid_arguments_exit_2(
    args: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(args) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err != ""


def test_cli_missing_file_exits_2(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    missing = tmp_path / "missing.txt"
    assert main([str(missing)]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert str(missing) in captured.err


def test_cli_non_utf8_file_exits_2(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    binary = tmp_path / "binary.txt"
    binary.write_bytes(b"\xff\xfe\xfd")
    assert main([str(binary)]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err != ""


def test_python_m_wordfreq_reads_stdin() -> None:
    result = _run_module([], stdin="b a b\n")
    assert result.returncode == 0
    assert result.stdout == "b\t2\na\t1\n"
    assert result.stderr == ""


def test_python_m_wordfreq_json_output() -> None:
    result = _run_module(["--json"], stdin="b a b\n")
    assert result.returncode == 0
    assert json.loads(result.stdout) == [
        {"word": "b", "count": 2},
        {"word": "a", "count": 1},
    ]
    assert result.stdout.endswith("\n")
    assert not result.stdout.endswith("\n\n")


def test_python_m_wordfreq_missing_file_exits_2(tmp_path: Path) -> None:
    missing = tmp_path / "missing.txt"
    result = _run_module([str(missing)])
    assert result.returncode == 2
    assert result.stdout == ""
    assert result.stderr != ""


def test_python_m_wordfreq_invalid_argument_exits_2() -> None:
    result = _run_module(["--top", "-1"], stdin="a b")
    assert result.returncode == 2
    assert result.stdout == ""
    assert result.stderr != ""
