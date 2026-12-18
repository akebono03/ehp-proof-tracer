"""The existing certified order-four paragraph has one checked partition."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase171_r20r12_verified_cyclic_narrative import projection as cyclic
from phase171_r20r13_eta_sentence_layout import projection as layout
from phase178_r17r3_common_renderer.projection import (
    ExpandedEmissionOwner, MergedEmissionOwner, group_emission_owners,
)
from web_app import create_app


PARTITION = ((41,), (43,), (55, 56), (57,))
MEMBERS = (41, 43, 55, 56, 57)


@pytest.fixture(scope="module")
def public_example():
    app = create_app()
    app.config.update(TESTING=True)
    received = []
    real = layout._split_tracked_or_legacy_with_owners

    def capture(lines, owners, grouped_rows, combined_rows, *, model=None):
        received.append((list(lines), dict(owners), model))
        return real(lines, owners, grouped_rows, combined_rows, model=model)

    with patch.object(layout, "_split_tracked_or_legacy_with_owners", capture):
        response = app.test_client().get("/?n=3&k=3")
    assert response.status_code == 200 and len(received) == 1
    rows, owners, model = received[0]
    assert len(rows) == 97 and len(owners) == 26 and model.root_index == 59
    assert len(model.steps) == 60
    assert all(owners[i] == MergedEmissionOwner(92, rows[92], MEMBERS) for i in MEMBERS)
    return rows, owners, model


def test_public_partition_retains_every_key_and_the_legacy_text(public_example):
    rows, owners, model = public_example
    before = list(rows), dict(owners)
    identities = tuple(id(step) for step in model.steps)
    parts = cyclic.verified_order_four_summary_partition(model)
    assert tuple(indices for _, indices in parts) == PARTITION
    assert " ".join(text for text, _ in parts) == cyclic.verified_order_four_summary(model) == rows[92]
    with patch.object(layout, "split_owned_proof_sentences",
                      wraps=layout.split_owned_proof_sentences) as owned:
        result = layout._split_tracked_or_legacy(rows, owners, tuple(rows), tuple(rows), model=model)
    owned.assert_called_once_with(rows, owners, partitions={92: PARTITION})
    split, updated = layout.split_owned_proof_sentences(rows, owners, partitions={92: PARTITION})
    assert result == split == layout.split_completed_proof_sentences(rows)
    assert len(split) == 103 and updated.keys() == owners.keys()
    assert updated[41] == (92, split[92])
    assert updated[43] == (94, split[94])
    assert updated[55] == updated[56] == MergedEmissionOwner(96, split[96], (55, 56))
    assert updated[57] == (98, split[98])
    assert updated[58] == (90, rows[90]) and updated[59] == (100, rows[94])
    assert len(group_emission_owners(updated, split)) == 25
    assert (rows, owners) == before and identities == tuple(id(step) for step in model.steps)


def test_expansion_before_checked_partition_shifts_all_owners():
    rows = ["証明", "A. B.", "", "C. D.", "", "E.", "□"]
    merged = MergedEmissionOwner(3, rows[3], (7, 8, 9))
    owners = {1: (1, rows[1]), 7: merged, 8: merged, 9: merged, 10: (5, rows[5])}
    copies = list(rows), dict(owners)
    result, updated = layout.split_owned_proof_sentences(
        rows, owners, partitions={3: ((7,), (8, 9))})
    assert result == layout.split_completed_proof_sentences(rows)
    assert updated[1] == ExpandedEmissionOwner(3, "B.", ((1, "A."), (3, "B.")))
    assert updated[7] == (5, "C.")
    assert updated[8] == updated[9] == MergedEmissionOwner(7, "D.", (8, 9))
    assert updated[10] == (9, "E.") and set(updated) == set(owners)
    assert (rows, owners) == copies


@pytest.mark.parametrize("partition", [
    {1: ((7,), (8,))},
    {1: ((8, 9), (7,))},
    {1: ((7, 8), (8, 9))},
    {1: ((), (7, 8, 9))},
    {3: ((7,), (8, 9))},
], ids=["missing", "reordered", "duplicate", "empty", "wrong_position"])
def test_invalid_partition_is_atomic(partition):
    rows = ["証明", "A. B.", "", "C.", "□"]
    merged = MergedEmissionOwner(1, rows[1], (7, 8, 9))
    owners = {i: merged for i in merged.step_indices}
    before = list(rows), dict(owners)
    with pytest.raises(ValueError):
        layout.split_owned_proof_sentences(rows, owners, partitions=partition)
    assert (rows, owners) == before


@pytest.mark.parametrize("kind", ["missing", "reordered", "wrong_member", "duplicate_text"])
def test_wrong_or_ambiguous_summary_stays_legacy(public_example, kind):
    raw, raw_owners, model = public_example
    rows, owners = list(raw), dict(raw_owners)
    members = MEMBERS
    if kind == "missing":
        del owners[41]
        members = MEMBERS[1:]
    elif kind == "reordered":
        members = MEMBERS[::-1]
    elif kind == "wrong_member":
        del owners[41]
        members = (44,) + MEMBERS[1:]
    else:
        rows[96:96] = [rows[92], ""]
    entry = MergedEmissionOwner(92, rows[92], members)
    owners.update((i, entry) for i in members)
    before = list(rows), dict(owners)
    with patch.object(layout, "split_owned_proof_sentences") as owned:
        result = layout._split_tracked_or_legacy(rows, owners, tuple(rows), tuple(rows), model=model)
    owned.assert_not_called()
    assert result == layout.split_completed_proof_sentences(rows)
    assert (rows, owners) == before


@pytest.mark.parametrize("kind", ["partial", "new_citation"])
def test_model_without_checked_ownership_certificate_stays_legacy(public_example, kind):
    rows, owners, model = public_example
    if kind == "partial":
        changed = replace(model, status=ProofSearchStatus.PARTIAL)
    else:
        numbers = list(model.step_citation_numbers)
        numbers[43] = (1,)
        changed = replace(model, step_citation_numbers=tuple(numbers))
    assert cyclic.verified_order_four_summary_partition(changed) is None
    with patch.object(layout, "split_owned_proof_sentences") as owned:
        result = layout._split_tracked_or_legacy(rows, owners, tuple(rows), tuple(rows), model=changed)
    owned.assert_not_called()
    assert result == layout.split_completed_proof_sentences(rows)
