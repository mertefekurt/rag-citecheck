# RAG Citecheck

![RAG Citecheck cover](assets/readme-cover.svg)

Deterministic citation and claim-support checks for RAG evaluation datasets. It is a compact working note as much as a project: commands, file map, and the reasoning are kept close together.

| Detail | Value |
| --- | --- |
| Area | model evaluation |
| Entry | `rag-citecheck` |
| Input | JSONL records |
| Output | readable terminal output |

## Working map

![Project flow](assets/readme-diagram.svg)

## Try the sample

```bash
git clone https://github.com/mertefekurt/rag-citecheck.git
cd rag-citecheck
python -m pip install -e ".[dev]"
rag-citecheck examples/eval.jsonl
```
