"""Explicit provenance of a checked pre-emission presentation transfer."""
from typing import NamedTuple


class PreEmissionTransfer(NamedTuple):
    """An accepted omission branch and its retained target at this stage.

    Source indices include previously hidden members accepted by the same
    branch. This record is not an emission owner or a new proof premise.
    """
    reason: str
    source_indices: tuple[int, ...]
    target_index: int
    already_hidden_indices: tuple[int, ...]
