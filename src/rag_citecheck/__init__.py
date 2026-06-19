"""Deterministic citation checks for retrieval-augmented generation."""

from rag_citecheck.checker import CheckConfig, check_record
from rag_citecheck.models import EvaluationRecord

__all__ = ["CheckConfig", "EvaluationRecord", "check_record"]
__version__ = "0.1.0"
