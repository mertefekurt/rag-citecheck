import json
from pathlib import Path

import pytest

from rag_citecheck.io import load_records


def record() -> dict:
    return {
        "id": "x",
        "question": "question",
        "answer": "answer",
        "sources": [{"id": "s", "text": "source text"}],
    }


def test_loads_json_array(tmp_path: Path) -> None:
    path = tmp_path / "records.json"
    path.write_text(json.dumps([record()]), encoding="utf-8")
    assert load_records(path)[0].id == "x"


def test_reports_invalid_jsonl_line(tmp_path: Path) -> None:
    path = tmp_path / "records.jsonl"
    path.write_text(f"{json.dumps(record())}\nnot-json\n", encoding="utf-8")
    with pytest.raises(ValueError, match="line 2"):
        load_records(path)
