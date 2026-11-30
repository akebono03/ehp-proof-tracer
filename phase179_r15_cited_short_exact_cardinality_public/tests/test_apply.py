"""Validate replacement boundaries without importing production modules."""
import pytest

from phase179_r15_cited_short_exact_cardinality_public.apply import (
    BRIDGE_ANCHOR, BRIDGE_REPLACEMENT, PROVIDER_ANCHOR, PROVIDER_REPLACEMENT,
    HISTORICAL, HISTORICAL_REPLACEMENT, SHARED, planned_text,
)


def test_shared_changes_only_reviewed_functions():
    original=('def build_shared_typed_bridge():\n    if True:\n'+BRIDGE_ANCHOR+
              '\n\ndef shared_expansion_provider():\n    def expand():\n'+PROVIDER_ANCHOR+
              '\n    return expand\n\ndef untouched():\n    return 1\n')
    expected=original.replace(BRIDGE_ANCHOR,BRIDGE_REPLACEMENT).replace(PROVIDER_ANCHOR,PROVIDER_REPLACEMENT)
    assert planned_text(SHARED,original)==expected
    with pytest.raises(RuntimeError,match='ANCHOR_NOT_UNIQUE'):
        planned_text(SHARED,original.replace(BRIDGE_ANCHOR,'        return None'))


def test_historical_full_function_replacement():
    original='import pytest\n\ndef test_isolated_merge_and_default_boundary(isolated):\n    return None\n\ndef untouched():\n    return 1\n'
    expected=original.replace('def test_isolated_merge_and_default_boundary(isolated):\n    return None',HISTORICAL_REPLACEMENT)
    assert planned_text(HISTORICAL,original)==expected
