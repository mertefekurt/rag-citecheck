from rag_citecheck.text import citations_in, split_sentences, support_score


def test_extracts_unique_citations_in_order() -> None:
    assert citations_in("One [a]. Again [a] and [b/2].") == ("a", "b/2")


def test_splits_sentences_and_newlines() -> None:
    assert split_sentences("First fact.\nSecond fact? Third fact!") == (
        "First fact.",
        "Second fact?",
        "Third fact!",
    )


def test_support_score_ignores_common_words() -> None:
    score = support_score(
        "Paris is the capital of France.",
        "France has Paris as its capital city.",
    )
    assert score == 1.0
