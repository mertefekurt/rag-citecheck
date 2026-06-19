import json
from pathlib import Path

from rag_citecheck.cli import run


def write_record(path: Path, answer: str) -> None:
    path.write_text(
        json.dumps(
            {
                "id": "x",
                "question": "What is France's capital?",
                "answer": answer,
                "sources": [{"id": "s", "text": "Paris is the capital of France."}],
            }
        ),
        encoding="utf-8",
    )


def test_cli_returns_zero_for_passing_file(tmp_path: Path) -> None:
    path = tmp_path / "record.json"
    write_record(path, "Paris is the capital of France [s].")
    assert run([str(path)]) == 0


def test_cli_returns_one_and_writes_json_report(tmp_path: Path) -> None:
    path = tmp_path / "record.json"
    report = tmp_path / "report.json"
    write_record(path, "Paris is the capital of France.")
    assert run([str(path), "--format", "json", "--output", str(report)]) == 1
    assert json.loads(report.read_text(encoding="utf-8"))["summary"]["failed"] == 1


def test_cli_returns_two_for_bad_threshold(tmp_path: Path) -> None:
    path = tmp_path / "record.json"
    write_record(path, "Paris is the capital of France [s].")
    assert run([str(path), "--min-support", "2"]) == 2
