from collections import Counter
from dataclasses import FrozenInstanceError

import pytest

from web_completed_group_catalog import (
    AUDIT_GATE,
    AUDIT_HEAD,
    CompletedGroupCategory,
    GroupProofStatus,
    completed_groups,
    find_completed_group,
    group_proof_status,
)


def test_exact_measured_inventory_and_categories():
    expected_unstable = {(n, k) for k in range(1, 8) for n in range(2, k + 2)}
    expected_bases = {(8, 6), (9, 7)}
    expected_regression = {(3, 1), (5, 3), (6, 4)}
    entries = completed_groups()
    assert len(entries) == 33
    assert {(e.n, e.k) for e in entries} == (
        expected_unstable | expected_bases | expected_regression
    )
    assert {(e.n, e.k) for e in entries if e.category is CompletedGroupCategory.UNSTABLE} == expected_unstable
    assert {(e.n, e.k) for e in entries if e.category is CompletedGroupCategory.STABLE_BASE} == expected_bases
    assert {(e.n, e.k) for e in entries if e.category is CompletedGroupCategory.STABLE_REGRESSION} == expected_regression
    assert Counter(e.category.value for e in entries) == {
        "unstable": 28, "stable_base": 2, "stable_regression": 3,
    }
    assert [(e.k, e.n) for e in entries] == sorted((e.k, e.n) for e in entries)
    assert all(e.status is GroupProofStatus.COMPLETE for e in entries)
    assert all(find_completed_group(e.n, e.k) is e for e in entries)
    assert all(group_proof_status(e.n, e.k) is GroupProofStatus.COMPLETE for e in entries)


@pytest.mark.parametrize("n,k", [
    (15, 0), (5, 1), (7, 1), (9, 1), (13, 1), (5, 2),
    (7, 2), (9, 2), (11, 2), (7, 3), (9, 3), (7, 4),
    (2, 8), (2, 33), (100, 1), (9, 8),
])
def test_unmeasured_is_neither_complete_nor_incomplete(n, k):
    assert find_completed_group(n, k) is None
    assert group_proof_status(n, k) is GroupProofStatus.UNMEASURED
    assert group_proof_status(n, k) is not GroupProofStatus.INCOMPLETE


@pytest.mark.parametrize("n,k", [(True, 1), (2, False), (2.0, 1), (2, "1"), (None, 1)])
def test_noninteger_coordinates_rejected(n, k):
    with pytest.raises(TypeError):
        group_proof_status(n, k)


@pytest.mark.parametrize("n,k", [(0, 1), (1, 1), (2, -1)])
def test_outside_catalog_domain_rejected(n, k):
    with pytest.raises(ValueError):
        find_completed_group(n, k)


def test_immutable_and_audited_origin():
    assert AUDIT_HEAD == "04a23899559f6e712121a7a85efc8a2411315f94"
    assert AUDIT_GATE == "PASS_PHASE181_R1_PRIOR_GROUP_EXPLORER_AUDIT"
    entries = completed_groups()
    assert isinstance(entries, tuple)
    with pytest.raises(FrozenInstanceError):
        entries[0].n = 99
    assert find_completed_group(7, 7).category is CompletedGroupCategory.UNSTABLE
