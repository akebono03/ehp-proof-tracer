"""Exact replacement and fail-closed patch boundary checks."""
import pytest

from phase179_r17_cited_short_exact_nonzero_public.apply import (
    HISTORICAL, HISTORICAL_REPLACEMENT, PROVIDER_ANCHOR, PROVIDER_REPLACEMENT,
    SHARED, planned_text,
)


def test_shared_replacement_is_local():
    original = ('def build_shared_typed_bridge():\n    return 1\n\n'
                'def shared_expansion_provider():\n    def expand():\n'
                + PROVIDER_ANCHOR + '\n\ndef untouched():\n    return 2\n')
    assert planned_text(SHARED, original) == original.replace(PROVIDER_ANCHOR, PROVIDER_REPLACEMENT)
    with pytest.raises(RuntimeError, match='ANCHOR_NOT_UNIQUE'):
        planned_text(SHARED, original.replace(PROVIDER_ANCHOR, '        return ()\n    return expand'))
    with pytest.raises(RuntimeError, match='ANCHOR_NOT_UNIQUE'):
        planned_text(SHARED, original.replace(PROVIDER_ANCHOR, PROVIDER_REPLACEMENT))


def test_historical_replacement_is_local():
    original = ('import pytest\n\ndef test_default_provider_remains_unconnected(case):\n'
                '    return None\n\ndef untouched():\n    return 1\n')
    expected = original.replace('def test_default_provider_remains_unconnected(case):\n    return None',
                                HISTORICAL_REPLACEMENT)
    assert planned_text(HISTORICAL, original) == expected
