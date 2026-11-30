"""Test/audit-only reconstruction of the R12 source inventory."""
from contextlib import contextmanager
from unittest.mock import patch

from phase163_r4_registry_bridge import RegistryBridgeResult
from phase179_r12_lemma514_source_isolated import source
from unified_statement_registry import UnifiedStatementRegistry


@contextmanager
def without_lemma514_public_source():
    """Remove only the last appended source, leaving all other sources intact."""
    with patch.object(source, 'build_cited_lemma514_source',
                      side_effect=lambda *a, **k: RegistryBridgeResult(UnifiedStatementRegistry(), (), ())):
        yield
