"""Test-only replay of the pre-R11 source inventory."""
from contextlib import contextmanager
from unittest.mock import patch

from phase163_r4_registry_bridge import RegistryBridgeResult
from phase179_r10_lemma513_hopf_image_isolated import source
from unified_statement_registry import UnifiedStatementRegistry


@contextmanager
def without_lemma513_public_source():
    """Disable only the newly connected source, never patch the live solver."""
    with patch.object(source, 'build_cited_lemma513_source',
                      side_effect=lambda *a, **k: RegistryBridgeResult(UnifiedStatementRegistry(), (), ())):
        yield
