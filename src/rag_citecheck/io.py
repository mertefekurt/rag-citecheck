"""Input loading for JSON and JSONL evaluation files."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from rag_citecheck.models import EvaluationRecord


def load_records(path: Path) -> tuple[EvaluationRecord, ...]:
    if not path.is_file():
        raise ValueError(f"input file does not exist: {path}")
    try:
        if path.suffix.lower() == ".jsonl":
            values = _load_jsonl(path)
        else:
            raw = json.loads(path.read_text(encoding="utf-8"))
            values = raw if isinstance(raw, list) else [raw]
    except json.JSONDecodeError as error:
        raise ValueError(f"invalid JSON in {path}: {error}") from error

    if not values:
        raise ValueError("input contains no records")
    if not all(isinstance(value, dict) for value in values):
        raise ValueError("each evaluation record must be a JSON object")
    return tuple(EvaluationRecord.from_dict(value) for value in values)


def _load_jsonl(path: Path) -> list[Any]:
    values: list[Any] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            values.append(json.loads(line))
        except json.JSONDecodeError as error:
            raise ValueError(f"invalid JSON on line {line_number} of {path}: {error}") from error
    return values
