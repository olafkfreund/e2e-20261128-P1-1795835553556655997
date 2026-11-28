# AC#1: count_words extracts tokens, lowercases by default, preserves case,
# filters by min_len, and sorts by (-count, word).

import pytest

from wordfreq.cli import count_words


def test_count_words_extracts_alnum_tokens_excluding_punctuation_and_underscore():
    result = count_words("hello, world! 123 foo_bar")
    tokens = {word for word, _ in result}
    assert tokens == {"hello", "world", "123", "foo", "bar"}


def test_count_words_lowercases_by_default_merges_case_variants():
    result = count_words("Hello HELLO hello")
    assert list(result) == [("hello", 3)]


def test_count_words_ignore_case_false_preserves_case_as_distinct_words():
    result = count_words("Hello hello", ignore_case=False)
    assert {word: count for word, count in result} == {"Hello": 1, "hello": 1}


def test_count_words_min_len_filters_short_tokens():
    result = count_words("a bb ccc", min_len=2)
    assert {word for word, _ in result} == {"bb", "ccc"}


def test_count_words_min_len_excludes_tokens_shorter_than_threshold():
    result = count_words("a bb ccc", min_len=3)
    assert [word for word, _ in result] == ["ccc"]


def test_count_words_sorts_by_descending_count_then_ascending_word():
    result = count_words("b a b c c")
    assert list(result) == [("b", 2), ("c", 2), ("a", 1)]


@pytest.mark.parametrize(
    "text,expected",
    [
        ("zeta alpha zeta", [("zeta", 2), ("alpha", 1)]),
        ("x y x y z", [("x", 2), ("y", 2), ("z", 1)]),
    ],
    ids=["higher_count_first", "tied_counts_alphabetical"],
)
def test_count_words_sort_order_by_count_then_word(text, expected):
    assert list(count_words(text)) == expected
