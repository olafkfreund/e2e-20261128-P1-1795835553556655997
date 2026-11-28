# Criterion (AC#3): main reads stdin by default or with '-', honors --case-sensitive,
# --top, --min-len and --json, terminates non-empty TSV and JSON output with "\n",
# writes nothing for an empty TSV result, and --top 0 succeeds (exit 0) with no rows.

import io
import json

import pytest

from wordfreq.cli import main


def _tsv_rows(output):
    """Return the tab-separated lines of TSV output as lists of fields."""
    return [line.split("\t") for line in output.splitlines() if "\t" in line]


@pytest.fixture
def stdin_text(monkeypatch):
    """Provide a helper that swaps sys.stdin for an in-memory text stream."""

    def _set(text):
        monkeypatch.setattr("sys.stdin", io.StringIO(text))

    return _set


def test_main_default_reads_stdin_and_counts_words(stdin_text, capsys):
    stdin_text("apple apple banana\n")

    exit_code = main([])

    rows = _tsv_rows(capsys.readouterr().out)
    assert exit_code == 0
    assert ["apple", "2"] in rows


@pytest.mark.parametrize(
    "argv",
    [["-"], ["--", "-"]],
    ids=["dash-arg", "double-dash-dash-arg"],
)
def test_main_dash_argument_reads_stdin_and_counts_words(stdin_text, capsys, argv):
    stdin_text("apple apple banana\n")

    exit_code = main(argv)

    rows = _tsv_rows(capsys.readouterr().out)
    assert exit_code == 0
    assert ["apple", "2"] in rows


def test_main_case_sensitive_flag_keeps_case_variants_separate(stdin_text, capsys):
    stdin_text("Apple apple\n")

    exit_code = main(["--case-sensitive"])

    rows = _tsv_rows(capsys.readouterr().out)
    assert exit_code == 0
    assert ["Apple", "1"] in rows
    assert ["apple", "1"] in rows


def test_main_default_case_folds_case_variants_together(stdin_text, capsys):
    stdin_text("Apple apple\n")

    exit_code = main([])

    rows = _tsv_rows(capsys.readouterr().out)
    assert exit_code == 0
    assert ["apple", "2"] in rows


def test_main_min_len_flag_excludes_short_words(stdin_text, capsys):
    stdin_text("a bb ccc\n")

    exit_code = main(["--min-len", "2"])

    words = [row[0] for row in _tsv_rows(capsys.readouterr().out)]
    assert exit_code == 0
    assert "a" not in words
    assert "bb" in words
    assert "ccc" in words


def test_main_top_flag_limits_number_of_rows(stdin_text, capsys):
    stdin_text("apple apple apple banana banana cherry\n")

    exit_code = main(["--top", "1"])

    rows = _tsv_rows(capsys.readouterr().out)
    assert exit_code == 0
    assert len(rows) == 1
    assert rows[0][0] == "apple"


def test_main_tsv_output_ends_with_newline(stdin_text, capsys):
    stdin_text("apple banana\n")

    main([])

    assert capsys.readouterr().out.endswith("\n")


def test_main_json_flag_outputs_parseable_json_ending_with_newline(stdin_text, capsys):
    stdin_text("apple apple banana\n")

    exit_code = main(["--json"])

    out = capsys.readouterr().out
    assert exit_code == 0
    assert out.endswith("\n")
    json.loads(out)


def test_main_empty_input_tsv_writes_nothing(stdin_text, capsys):
    stdin_text("")

    exit_code = main([])

    assert exit_code == 0
    assert capsys.readouterr().out == ""


def test_main_top_zero_succeeds_with_no_rows(stdin_text, capsys):
    stdin_text("apple apple banana\n")

    exit_code = main(["--top", "0"])

    out = capsys.readouterr().out
    assert exit_code == 0
    assert _tsv_rows(out) == []
