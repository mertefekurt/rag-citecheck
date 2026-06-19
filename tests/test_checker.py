from rag_citecheck.checker import CheckConfig, check_record
from rag_citecheck.models import EvaluationRecord, IssueCode


def make_record(answer: str) -> EvaluationRecord:
    return EvaluationRecord.from_dict(
        {
            "id": "capital",
            "question": "What is France's capital?",
            "answer": answer,
            "sources": [
                {
                    "id": "france",
                    "text": "Paris is the capital and most populous city of France.",
                }
            ],
        }
    )


def test_supported_citation_passes() -> None:
    result = check_record(make_record("Paris is the capital of France [france]."))
    assert result.passed
    assert result.claims[0].support_score == 1.0


def test_missing_citation_fails() -> None:
    result = check_record(make_record("Paris is the capital of France."))
    assert result.issues[0].code is IssueCode.MISSING_CITATION


def test_unknown_citation_fails() -> None:
    result = check_record(make_record("Paris is the capital of France [missing]."))
    assert result.issues[0].code is IssueCode.UNKNOWN_CITATION


def test_unsupported_claim_fails() -> None:
    result = check_record(make_record("Berlin is the capital of Germany [france]."))
    assert result.issues[0].code is IssueCode.UNSUPPORTED_CLAIM


def test_unverified_quote_fails_even_with_token_support() -> None:
    result = check_record(make_record('Paris is "France’s coastal capital" [france].'))
    assert any(issue.code is IssueCode.UNVERIFIED_QUOTE for issue in result.issues)


def test_allow_uncited_skips_missing_citation_issue() -> None:
    result = check_record(
        make_record("Paris is the capital of France."),
        CheckConfig(require_citations=False),
    )
    assert result.passed
    assert result.claims[0].passed
