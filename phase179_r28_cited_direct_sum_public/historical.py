"""Test-only historical reconstruction; never used by public search."""
from contextlib import contextmanager
from unittest.mock import patch

from phase179_r28_cited_direct_sum_public import provider


@contextmanager
def without_r28_public_connection():
    # Disable at construction: captured historical providers remain historical.
    with patch.object(provider, 'build_public_direct_sum_provider',
                      side_effect=lambda original, **kwargs: original):
        yield
