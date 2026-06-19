"""Citation and support evaluation engine."""

from __future__ import annotations

from dataclasses import dataclass

from rag_citecheck.models import (
    ClaimResult,
    EvaluationRecord,
    Issue,
    IssueCode,
    RecordResult,
)
from rag_citecheck.text import (
    citations_in,
    content_tokens,
    normalized_text,
    quotes_in,
    split_sentences,
    strip_citations,
    support_score,
)


@dataclass(frozen=True)
class CheckConfig:
    min_support: float = 0.6
    min_claim_tokens: int = 3
    require_citations: bool = True
    verify_quotes: bool = True

    def __post_init__(self) -> None:
        if not 0 <= self.min_support <= 1:
            raise ValueError("min_support must be between 0 and 1")
        if self.min_claim_tokens < 1:
            raise ValueError("min_claim_tokens must be at least 1")


def check_record(record: EvaluationRecord, config: CheckConfig | None = None) -> RecordResult:
    config = config or CheckConfig()
    sources = {source.id: source for source in record.sources}
    claims: list[ClaimResult] = []
    issues: list[Issue] = []

    for sentence in split_sentences(record.answer):
        claim_text = strip_citations(sentence)
        citation_ids = citations_in(sentence)
        if len(content_tokens(claim_text)) < config.min_claim_tokens:
            continue

        valid_ids = tuple(citation_id for citation_id in citation_ids if citation_id in sources)
        unknown_ids = tuple(
            citation_id for citation_id in citation_ids if citation_id not in sources
        )
        if unknown_ids:
            issues.append(
                Issue(
                    code=IssueCode.UNKNOWN_CITATION,
                    message=f"unknown citation(s): {', '.join(unknown_ids)}",
                    sentence=sentence,
                    citations=unknown_ids,
                )
            )

        if config.require_citations and not citation_ids:
            issues.append(
                Issue(
                    code=IssueCode.MISSING_CITATION,
                    message="claim has no citation",
                    sentence=sentence,
                )
            )
            claims.append(
                ClaimResult(
                    sentence=sentence,
                    citations=(),
                    support_score=None,
                    passed=False,
                )
            )
            continue

        score = (
            max(support_score(claim_text, sources[citation_id].text) for citation_id in valid_ids)
            if valid_ids
            else None
        )
        claim_passed = (
            not config.require_citations
            if not citation_ids
            else score is not None and score >= config.min_support
        )
        if citation_ids and not claim_passed and not unknown_ids:
            issues.append(
                Issue(
                    code=IssueCode.UNSUPPORTED_CLAIM,
                    message=f"best support score is {score:.2f}; required {config.min_support:.2f}",
                    sentence=sentence,
                    citations=valid_ids,
                    support_score=score,
                )
            )

        if config.verify_quotes and valid_ids:
            cited_text = " ".join(
                normalized_text(sources[citation_id].text) for citation_id in valid_ids
            )
            for quote in quotes_in(claim_text):
                if normalized_text(quote) not in cited_text:
                    issues.append(
                        Issue(
                            code=IssueCode.UNVERIFIED_QUOTE,
                            message=f"quoted text is absent from cited sources: {quote!r}",
                            sentence=sentence,
                            citations=valid_ids,
                        )
                    )
                    claim_passed = False

        claims.append(
            ClaimResult(
                sentence=sentence,
                citations=citation_ids,
                support_score=score,
                passed=claim_passed and not unknown_ids,
            )
        )

    return RecordResult(
        record_id=record.id,
        passed=not issues,
        claims=tuple(claims),
        issues=tuple(issues),
    )
