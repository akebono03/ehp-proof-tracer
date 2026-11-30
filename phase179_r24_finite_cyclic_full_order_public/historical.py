"""Test-only reconstruction of the pre-R24 public provider boundary."""
from contextlib import contextmanager
from unittest.mock import patch

from phase179_r24_finite_cyclic_full_order_public import provider


@contextmanager
def without_r24_public_connection():
    with patch.object(provider, 'public_full_order_options', return_value=()):
        yield
