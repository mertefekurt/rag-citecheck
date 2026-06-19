"""Domain models for citation evaluation."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any


class IssueCode(str, Enum):
    MISSING_CITATION = "missing-citation"
    UNKNOWN_CITATION = "unknown-citation"
    UNSUPPORTED_CLAIM = "unsupported-claim"
    UNVERIFIED_QUOTE = "unverified-quote"
    INVALID_RECORD = "invalid-record"


@dataclass(frozen=True)
class Source:
    id: str
    text: str
    metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> Source:
        source_id = value.get("id")
        text = value.get("text")
        if not isinstance(source_id, str) or not source_id.strip():
            raise ValueError("source.id must be a non-empty string")
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"source {source_id!r} must contain non-empty text")
        metadata = value.get("metadata", {})
        if not isinstance(metadata, dict):
            raise ValueError(f"source {source_id!r} metadata must be an object")
        return cls(id=source_id, text=text, metadata=metadata)


@dataclass(frozen=True)
class EvaluationRecord:
    id: str
    question: str
    answer: str
    sources: tuple[Source, ...]

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> EvaluationRecord:
        record_id = value.get("id")
        question = value.get("question")
        answer = value.get("answer")
        raw_sources = value.get("sources")
        if not isinstance(record_id, str) or not record_id.strip():
            raise ValueError("id must be a non-empty string")
        if not isinstance(question, str) or not question.strip():
            raise ValueError(f"record {record_id!r} question must be a non-empty string")
        if not isinstance(answer, str) or not answer.strip():
            raise ValueError(f"record {record_id!r} answer must be a non-empty string")
        if not isinstance(raw_sources, list) or not raw_sources:
            raise ValueError(f"record {record_id!r} sources must be a non-empty array")
        sources = tuple(Source.from_dict(item) for item in raw_sources if isinstance(item, dict))
        if len(sources) != len(raw_sources):
            raise ValueError(f"record {record_id!r} contains a non-object source")
        if len({source.id for source in sources}) != len(sources):
            raise ValueError(f"record {record_id!r} contains duplicate source ids")
        return cls(id=record_id, question=question, answer=answer, sources=sources)


@dataclass(frozen=True)
class Issue:
    code: IssueCode
    message: str
    sentence: str | None = None
    citations: tuple[str, ...] = ()
    support_score: float | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ClaimResult:
    sentence: str
    citations: tuple[str, ...]
    support_score: float | None
    passed: bool

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class RecordResult:
    record_id: str
    passed: bool
    claims: tuple[ClaimResult, ...]
    issues: tuple[Issue, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "record_id": self.record_id,
            "passed": self.passed,
            "claims": [claim.to_dict() for claim in self.claims],
            "issues": [issue.to_dict() for issue in self.issues],
        }


@dataclass(frozen=True)
class RunResult:
    records: tuple[RecordResult, ...]

    @property
    def passed(self) -> bool:
        return all(record.passed for record in self.records)

    @property
    def issue_count(self) -> int:
        return sum(len(record.issues) for record in self.records)

    def to_dict(self) -> dict[str, Any]:
        passed_count = sum(record.passed for record in self.records)
        return {
            "passed": self.passed,
            "summary": {
                "records": len(self.records),
                "passed": passed_count,
                "failed": len(self.records) - passed_count,
                "issues": self.issue_count,
            },
            "records": [record.to_dict() for record in self.records],
        }
