"""Read-only inventory of the Phase 181 R1 verified public proof scope.

A catalog entry records a historical measurement, not a live search result
or a transferable proof certificate. The ordinary Web trust boundary remains
required when opening a proof. No DB lookup or proof search is performed here.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


AUDIT_HEAD = "04a23899559f6e712121a7a85efc8a2411315f94"
AUDIT_GATE = "PASS_PHASE181_R1_PRIOR_GROUP_EXPLORER_AUDIT"


class GroupProofStatus(str, Enum):
    COMPLETE = "complete"
    INCOMPLETE = "incomplete"
    UNMEASURED = "unmeasured"


class CompletedGroupCategory(str, Enum):
    UNSTABLE = "unstable"
    STABLE_BASE = "stable_base"
    STABLE_REGRESSION = "stable_regression"


@dataclass(frozen=True)
class CompletedGroupEntry:
    n: int
    k: int
    category: CompletedGroupCategory

    @property
    def status(self) -> GroupProofStatus:
        return GroupProofStatus.COMPLETE


# Explicit measured scope, not a general mathematical completion rule.
# Each row is (n, measured stems); no stable fallback is implied.
_UNSTABLE_ROWS = (
    (2, (1, 2, 3, 4, 5, 6, 7)),
    (3, (2, 3, 4, 5, 6, 7)),
    (4, (3, 4, 5, 6, 7)),
    (5, (4, 5, 6, 7)),
    (6, (5, 6, 7)),
    (7, (6, 7)),
    (8, (7,)),
)
_STABLE_BASE = ((8, 6), (9, 7))
_STABLE_REGRESSION = ((3, 1), (5, 3), (6, 4))

_COMPLETED_GROUPS = tuple(sorted(
    [CompletedGroupEntry(n, k, CompletedGroupCategory.UNSTABLE)
     for n, stems in _UNSTABLE_ROWS for k in stems]
    + [CompletedGroupEntry(n, k, CompletedGroupCategory.STABLE_BASE)
       for n, k in _STABLE_BASE]
    + [CompletedGroupEntry(n, k, CompletedGroupCategory.STABLE_REGRESSION)
       for n, k in _STABLE_REGRESSION],
    key=lambda entry: (entry.k, entry.n),
))


def completed_groups() -> tuple[CompletedGroupEntry, ...]:
    """Return the immutable, stem-first measured inventory."""
    return _COMPLETED_GROUPS


def find_completed_group(n: int, k: int) -> CompletedGroupEntry | None:
    """Look up only explicitly measured coordinates; reject invalid inputs."""
    if type(n) is not int or type(k) is not int:
        raise TypeError("n and k must be integers")
    if n < 2 or k < 0:
        raise ValueError("catalog requires n >= 2 and k >= 0")
    return next((entry for entry in _COMPLETED_GROUPS
                 if (entry.n, entry.k) == (n, k)), None)


def group_proof_status(n: int, k: int) -> GroupProofStatus:
    """Report measured completion, never infer failure from missing evidence."""
    entry = find_completed_group(n, k)
    return entry.status if entry is not None else GroupProofStatus.UNMEASURED
