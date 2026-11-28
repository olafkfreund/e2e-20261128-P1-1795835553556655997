# Criterion (AC#4): pytest -q passes across tests/test_wordfreq.py.
# Acceptance criterion as written: `--top 0` succeeds with exit `0` and no rows;
# only a negative `--top` exits `2`.
# Subtask: verify the argparse type helper (_top_arg) accepts valid values and
# rejects invalid ones.
import argparse

import pytest

from wordfreq.cli import _top_arg


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("0", 0),
        ("1", 1),
        ("10", 10),
        ("250", 250),
    ],
    ids=["zero", "one", "ten", "two-hundred-fifty"],
)
def test_top_arg_non_negative_integer_returns_int(raw, expected):
    assert _top_arg(raw) == expected


@pytest.mark.parametrize(
    "raw",
    ["-1", "-10"],
    ids=["minus-one", "minus-ten"],
)
def test_top_arg_negative_integer_raises_argument_type_error(raw):
    with pytest.raises(argparse.ArgumentTypeError):
        _top_arg(raw)


@pytest.mark.parametrize(
    "raw",
    ["abc", "", "1.5", "ten"],
    ids=["letters", "empty", "float", "word"],
)
def test_top_arg_non_integer_raises_argument_type_error(raw):
    with pytest.raises(argparse.ArgumentTypeError):
        _top_arg(raw)
