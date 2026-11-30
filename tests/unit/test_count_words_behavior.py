# Criterion (AC#1): count_words extracts [A-Za-z0-9]+ tokens, lowercases by default,
# preserves case when ignore_case=False, filters by min_len, and sorts by (-count, word).

from wordfreq.cli import count_words


def test_count_words_extracts_alnum_tokens_splits_on_punctuation_and_underscore():
    result = count_words("hello, world! 123 foo_bar")
    words = {word for word, _count in result}
    assert words == {"hello", "world", "123", "foo", "bar"}


def test_count_words_default_lowercases_tokens_merges_case_variants():
    result = count_words("Hello HELLO hello")
    assert result == [("hello", 3)]


def test_count_words_ignore_case_false_preserves_case_keeps_variants_separate():
    result = count_words("Hello hello", ignore_case=False)
    assert sorted(result) == [("Hello", 1), ("hello", 1)]


def test_count_words_min_len_excludes_tokens_shorter_than_threshold():
    result = count_words("a bb ccc", min_len=2)
    words = {word for word, _count in result}
    assert words == {"bb", "ccc"}


def test_count_words_sorts_by_descending_count_first():
    result = count_words("b a b c c c")
    assert result == [("c", 3), ("b", 2), ("a", 1)]


def test_count_words_ties_sorted_alphabetically_by_word():
    result = count_words("b a")
    assert result == [("a", 1), ("b", 1)]
