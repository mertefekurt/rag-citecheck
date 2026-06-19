import pytest

from rag_citecheck.models import EvaluationRecord


def test_record_rejects_duplicate_source_ids() -> None:
    with pytest.raises(ValueError, match="duplicate source ids"):
        EvaluationRecord.from_dict(
            {
                "id": "x",
                "question": "q",
                "answer": "a",
                "sources": [{"id": "s", "text": "one"}, {"id": "s", "text": "two"}],
            }
        )


def test_record_rejects_missing_answer() -> None:
    with pytest.raises(ValueError, match="answer"):
        EvaluationRecord.from_dict(
            {"id": "x", "question": "q", "sources": [{"id": "s", "text": "one"}]}
        )
