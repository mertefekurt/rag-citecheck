"""Command-line interface."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from rag_citecheck.checker import CheckConfig, check_record
from rag_citecheck.io import load_records
from rag_citecheck.models import RunResult
from rag_citecheck.reporters import json_report, sarif_report, terminal_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="rag-citecheck",
        description="Check whether RAG answers cite existing sources that support their claims.",
    )
    parser.add_argument("input", type=Path, help="JSON or JSONL evaluation file")
    parser.add_argument(
        "--min-support",
        type=float,
        default=0.6,
        metavar="FLOAT",
        help="minimum claim-token recall from a cited source (default: 0.6)",
    )
    parser.add_argument(
        "--min-claim-tokens",
        type=int,
        default=3,
        metavar="N",
        help="ignore fragments with fewer content tokens (default: 3)",
    )
    parser.add_argument(
        "--format",
        choices=("terminal", "json", "sarif"),
        default="terminal",
        help="report format (default: terminal)",
    )
    parser.add_argument("--output", type=Path, help="write report to a file")
    parser.add_argument(
        "--allow-uncited",
        action="store_true",
        help="score cited claims but do not fail uncited claims",
    )
    parser.add_argument(
        "--skip-quote-check",
        action="store_true",
        help="do not require quoted text to appear verbatim in cited sources",
    )
    return parser


def run(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        config = CheckConfig(
            min_support=args.min_support,
            min_claim_tokens=args.min_claim_tokens,
            require_citations=not args.allow_uncited,
            verify_quotes=not args.skip_quote_check,
        )
        records = load_records(args.input)
        result = RunResult(tuple(check_record(record, config) for record in records))
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2

    report = {
        "terminal": terminal_report,
        "json": json_report,
        "sarif": lambda value: sarif_report(value, args.input),
    }[args.format](result)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(f"{report}\n", encoding="utf-8")
    else:
        print(report)
    return 0 if result.passed else 1


def main() -> None:
    raise SystemExit(run())


if __name__ == "__main__":
    main()
