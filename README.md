# rag-citecheck

RAG answers often look grounded because they contain citations. That does not mean the cited
chunks exist, support the adjacent claims, or contain the text presented as a quote.

`rag-citecheck` is a local, deterministic quality gate for JSON/JSONL RAG evaluation sets. It
checks inline citations such as `[policy-12]`, scores claim support against the referenced
chunks, and produces reports suitable for humans or CI.

![A terminal report showing two passing RAG citation checks](assets/code-snapshot.png)

## What it catches

- factual-looking sentences with no citation
- references to source IDs that were not retrieved
- claims whose content words have weak overlap with every cited chunk
- quoted text that is absent from the cited sources
- malformed records and duplicate source IDs

No API key, model download, vector database, or network access is required. The score is
intentionally explainable: it is the recall of a claim's normalized content tokens from the
best cited source.

## Install

```bash
git clone https://github.com/mertefekurt/rag-citecheck.git
cd rag-citecheck
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

For development tools:

```bash
python -m pip install -e ".[dev]"
```

## Input format

Each JSONL line represents one evaluated answer:

```json
{
  "id": "france-capital",
  "question": "What is the capital of France?",
  "answer": "Paris is the capital of France [france-1].",
  "sources": [
    {
      "id": "france-1",
      "text": "Paris is the capital and most populous city of France.",
      "metadata": {"url": "https://example.com/france"}
    }
  ]
}
```

A JSON object or array is also accepted. Source metadata is preserved for upstream tooling but
is not used to inflate the support score.

## Usage

Run the default terminal check:

```bash
rag-citecheck examples/eval.jsonl
```

```text
PASS france-capital
PASS python-creator

2/2 records passed; 0 issue(s)
```

Tune the threshold or create a machine-readable artifact:

```bash
rag-citecheck eval.jsonl --min-support 0.7
rag-citecheck eval.jsonl --format json --output reports/citations.json
rag-citecheck eval.jsonl --format sarif --output reports/citations.sarif
```

| Option | Purpose |
| --- | --- |
| `--min-support FLOAT` | Required content-token recall from the best cited source |
| `--min-claim-tokens N` | Ignore short fragments that are unlikely to be claims |
| `--allow-uncited` | Evaluate cited claims without requiring every claim to cite |
| `--skip-quote-check` | Disable verbatim quote verification |
| `--format terminal\|json\|sarif` | Select local, pipeline, or code-scanning output |
| `--output PATH` | Write the report instead of printing it |

Exit code `0` means every record passed, `1` means checks found issues, and `2` means the input
or configuration is invalid.

## How the check works

```mermaid
flowchart LR
    A[JSON or JSONL records] --> B[split answer into claims]
    B --> C[resolve inline source IDs]
    C --> D[normalize content tokens]
    D --> E[score each claim against cited chunks]
    E --> F[verify quoted text]
    F --> G[terminal, JSON, or SARIF report]
```

The method is deliberately conservative and reproducible. It is useful as a fast regression
gate before slower model-based groundedness judges, not as a replacement for semantic
evaluation. Paraphrases with little lexical overlap may require a lower threshold.

## Project layout

```text
src/rag_citecheck/
├── checker.py    evaluation rules and thresholds
├── cli.py        command-line behavior and exit codes
├── io.py         JSON and JSONL validation
├── models.py     typed records, claims, issues, and results
├── reporters.py  terminal, JSON, and SARIF output
└── text.py       citation parsing and support scoring
```

## Tests

```bash
ruff check .
ruff format --check .
pytest
```

The suite covers citation parsing, support scoring, malformed datasets, missing and unknown
citations, unsupported claims, quote verification, CLI exit codes, and report generation.
CI enforces linting, formatting, an 85% coverage floor, and a real example run.

## License

MIT
