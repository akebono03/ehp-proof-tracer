"""Test-only replay of the R16 unconnected provider boundary."""
from contextlib import contextmanager
from unittest.mock import patch

from phase179_r16_cited_short_exact_nonzero_isolated import rule


@contextmanager
def without_r16_public_connection():
    with patch.object(rule, 'expand_cited_short_exact_nonzero', return_value=()):
        yield
