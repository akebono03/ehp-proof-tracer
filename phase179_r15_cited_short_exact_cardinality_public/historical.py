"""Replay the R14 public state only in tests/audits."""
from contextlib import contextmanager
from unittest.mock import patch

from phase163_r4_registry_bridge import RegistryBridgeResult
from phase179_r14_cited_short_exact_cardinality_isolated import source, rule
from unified_statement_registry import UnifiedStatementRegistry


@contextmanager
def without_514_public_connection():
    with patch.object(source,'build_cited_514_source',
                      side_effect=lambda *a, **k: RegistryBridgeResult(UnifiedStatementRegistry(),(),())), \
         patch.object(rule,'expand_cited_short_exact_cardinality',return_value=()):
        yield
