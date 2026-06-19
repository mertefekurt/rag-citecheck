"""Text parsing and deterministic similarity helpers."""

from __future__ import annotations

import re

CITATION_PATTERN = re.compile(r"\[([A-Za-z0-9][A-Za-z0-9._:/-]*)\]")
QUOTE_PATTERN = re.compile(r'["“]([^"”]{3,})["”]')
TOKEN_PATTERN = re.compile(r"[A-Za-z0-9]+(?:['’-][A-Za-z0-9]+)?")
SENTENCE_BOUNDARY = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"“])|\n+")

STOP_WORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "has",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "that",
    "the",
    "this",
    "to",
    "was",
    "were",
    "with",
}


def split_sentences(text: str) -> tuple[str, ...]:
    return tuple(part.strip() for part in SENTENCE_BOUNDARY.split(text) if part.strip())


def citations_in(text: str) -> tuple[str, ...]:
    return tuple(dict.fromkeys(CITATION_PATTERN.findall(text)))


def strip_citations(text: str) -> str:
    return CITATION_PATTERN.sub("", text).strip()


def content_tokens(text: str) -> frozenset[str]:
    tokens = (token.lower().replace("’", "'") for token in TOKEN_PATTERN.findall(text))
    return frozenset(token for token in tokens if token not in STOP_WORDS)


def support_score(claim: str, source: str) -> float:
    claim_tokens = content_tokens(claim)
    if not claim_tokens:
        return 1.0
    source_tokens = content_tokens(source)
    return len(claim_tokens & source_tokens) / len(claim_tokens)


def normalized_text(text: str) -> str:
    return " ".join(TOKEN_PATTERN.findall(text.lower().replace("’", "'")))


def quotes_in(text: str) -> tuple[str, ...]:
    return tuple(match.strip() for match in QUOTE_PATTERN.findall(text))
