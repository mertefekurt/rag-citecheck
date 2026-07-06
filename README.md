# RAG Citecheck

| Field | Value |
| --- | --- |
| Category | model quality |
| Command | `rag-citecheck` |
| Inputs | `examples/eval.jsonl` |

Deterministic citation and claim-support checks for RAG evaluation datasets. I keep it small because this kind of check is most useful when it can run beside the work, not after the work has already shipped.

## Cover

![RAG Citecheck cover](assets/readme-cover.svg)

## Run path

```bash
git clone https://github.com/mertefekurt/rag-citecheck.git
cd rag-citecheck
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
rag-citecheck examples/eval.jsonl
```

## Repository notes

```text
.github/        CI workflow
examples/       sample inputs
src/            package source
tests/          test coverage
.gitignore      project file
pyproject.toml  package metadata
```
