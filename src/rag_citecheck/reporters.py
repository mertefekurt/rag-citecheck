"""Terminal, JSON, and SARIF reporting."""

from __future__ import annotations

import json
from pathlib import Path

from rag_citecheck.models import IssueCode, RunResult

SYMBOLS = {True: "PASS", False: "FAIL"}


def terminal_report(result: RunResult) -> str:
    lines = []
    for record in result.records:
        lines.append(f"{SYMBOLS[record.passed]} {record.record_id}")
        for issue in record.issues:
            location = f" — {issue.sentence}" if issue.sentence else ""
            lines.append(f"  {issue.code.value}: {issue.message}{location}")
    summary = result.to_dict()["summary"]
    lines.extend(
        [
            "",
            (
                f"{summary['passed']}/{summary['records']} records passed; "
                f"{summary['issues']} issue(s)"
            ),
        ]
    )
    return "\n".join(lines)


def json_report(result: RunResult) -> str:
    return json.dumps(result.to_dict(), indent=2, ensure_ascii=False)


def sarif_report(result: RunResult, input_path: Path) -> str:
    rules = [
        {
            "id": code.value,
            "shortDescription": {"text": code.value.replace("-", " ").title()},
        }
        for code in IssueCode
        if code is not IssueCode.INVALID_RECORD
    ]
    sarif_results = []
    for record in result.records:
        for issue in record.issues:
            sarif_results.append(
                {
                    "ruleId": issue.code.value,
                    "level": "error",
                    "message": {"text": f"{record.record_id}: {issue.message}"},
                    "locations": [
                        {
                            "physicalLocation": {
                                "artifactLocation": {"uri": str(input_path)},
                            }
                        }
                    ],
                }
            )
    payload = {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "rag-citecheck",
                        "informationUri": "https://github.com/mertefekurt/rag-citecheck",
                        "rules": rules,
                    }
                },
                "results": sarif_results,
            }
        ],
    }
    return json.dumps(payload, indent=2)
