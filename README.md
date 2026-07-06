# RAG Citecheck

![stack](https://img.shields.io/badge/stack-Python-b45309?style=flat-square) ![python](https://img.shields.io/badge/python-3.10-be185d?style=flat-square) ![license](https://img.shields.io/badge/license-MIT-4b5563?style=flat-square) ![ci](https://img.shields.io/badge/ci-GitHub%20Actions-2563eb?style=flat-square)

![RAG Citecheck cover](assets/readme-cover.svg)

Deterministic citation and claim-support checks for RAG evaluation datasets.

## Use case

- quick local checks around retrieval quality
- small CI jobs where a readable report is enough
- review workflows that need deterministic output
- examples based on `examples/eval.jsonl`

## Local setup

```bash
git clone https://github.com/mertefekurt/rag-citecheck.git
cd rag-citecheck
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

## CLI

```bash
rag-citecheck examples/eval.jsonl
```

## Quality check

```bash
python -m pip install -e ".[dev]"
ruff check .
pytest
python -m rag_citecheck --help
```
