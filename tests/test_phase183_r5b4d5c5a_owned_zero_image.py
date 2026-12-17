"""One checked zero-image display edit preserves only its existing step owner."""
from __future__ import annotations

from dataclasses import replace
from unittest.mock import patch

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase165_r52_r9_shared_math import build_shared_typed_bridge
from phase165_r55_nk_only_goal import search_group_from_registered_goal
from phase166_r3t_goal_source_binding.goal_source import resolve_specialized_goal_citing_id
from phase168_r3_4_link_bridge import build_linked_proof_narrative_model
from phase168_r3_41p13_trust_boundary import verify_proof_tree_for_narrative
from phase175_r3r11_cited_hopf_narrative import projection as hopf
from phase175_r3r12_hopf_conclusion import projection as lift
from phase178_r17r3_common_renderer.projection import (
    ExpandedEmissionOwner, MergedEmissionOwner, group_emission_owners,
)


@pytest.fixture(scope="module")
def verified_model():
    bridge = build_shared_typed_bridge()
    contexts = []
    result = search_group_from_registered_goal(n=3, k=4, bridge=bridge, context_sink=contexts.append)
    assert result.status is ProofSearchStatus.COMPLETE and not result.open_goals
    assert len(contexts) == 1
    citing = resolve_specialized_goal_citing_id(bridge, result.conclusion)
    verify_proof_tree_for_narrative(result, contexts[0], citing_assertion_id=citing)
    return build_linked_proof_narrative_model(result, contexts[0])


@pytest.fixture
def example(verified_model):
    original = r"[R2]より, $E(\eta_{2}\circ \nu')=0$."
    replacement = r"[R2]より, $E(\eta_{2} \circ \nu')=0$."
    lines = ["証明", "", original, "", "separate row.", "", "□"]
    scope = hopf._completed_scope(verified_model)
    assert scope is not None
    edit = hopf._normalized_zero_image_edit(lines, verified_model, scope)
    assert edit is not None
    index, pos, value = edit
    assert pos == 2 and value == replacement
    other = next(i for i in sorted(scope) if i != index)
    return lines, scope, index, other, replacement


def test_checked_zero_image_updates_only_existing_owner(example, verified_model):
    lines, scope, index, other, replacement = example
    owners = {index: (2, lines[2]), other: (4, lines[4])}
    before, original_owners = list(lines), dict(owners)
    result, updated = hopf._project_normalized_zero_image(lines, verified_model, scope, owners)
    assert result == hopf._normalized_zero_image(lines, verified_model, scope)
    assert result[2] == replacement
    assert updated == {index: (2, replacement), other: (4, lines[4])}
    assert all(result[i] is lines[i] for i in range(len(lines)) if i != 2)
    assert group_emission_owners(updated, result)[2] == (replacement, (index,))
    assert lines == before and owners == original_owners


def test_wrong_or_missing_owner_never_acquires_checked_step(example, verified_model):
    lines, scope, index, other, replacement = example
    for owners in (None, {}, {other: (2, lines[2])}, {index: (4, lines[4])}):
        before = None if owners is None else dict(owners)
        result, updated = hopf._project_normalized_zero_image(lines, verified_model, scope, owners)
        assert result[2] == replacement
        assert updated is None and owners == before


def test_duplicate_display_cannot_supply_an_edit(example, verified_model):
    lines, scope, index, _, _ = example
    lines[4] = "".join([lines[2][:-1], lines[2][-1:]])
    assert lines[4] == lines[2] and lines[4] is not lines[2]
    owners = {index: (2, lines[2])}
    assert hopf._normalized_zero_image_edit(lines, verified_model, scope) is None
    result, updated = hopf._project_normalized_zero_image(lines, verified_model, scope, owners)
    assert result == lines and updated == owners and updated is not owners


@pytest.mark.parametrize("kind", ["merged", "expanded"])
def test_unsupported_owner_types_keep_legacy_display(example, verified_model, kind):
    lines, scope, index, other, replacement = example
    if kind == "merged":
        entry = MergedEmissionOwner(2, lines[2], (index, other))
        owners = {index: entry, other: entry}
    else:
        owners = {index: ExpandedEmissionOwner(4, lines[4], ((2, lines[2]), (4, lines[4])))}
    before = dict(owners)
    result, updated = hopf._project_normalized_zero_image(lines, verified_model, scope, owners)
    assert result[2] == replacement and updated is None and owners == before


def test_summary_retains_owner_only_across_unchanged_other_passes(example, verified_model):
    lines, _, index, other, replacement = example
    owners = {index: (2, lines[2]), other: (4, lines[4])}
    with patch.object(hopf, "_verified_hopf_chain_lines", side_effect=lambda rows, *args: list(rows)), \
            patch.object(lift, "project_verified_hopf_lift_conclusion", side_effect=lambda rows, *args: list(rows)):
        result, updated = hopf.project_owned_source_and_hopf_summary(
            lines, verified_model, owners, reference_bodies_emitted=True)
        legacy = hopf.project_verified_source_and_hopf_summary(
            lines, verified_model, reference_bodies_emitted=True)
    assert result == legacy and updated[index] == (2, replacement)
    assert updated[other] == owners[other] and owners[index] == (2, lines[2])


@pytest.mark.parametrize("stage", ["reference", "chain", "lift"])
def test_other_stage_recreated_equal_text_disables_owner_transfer(example, verified_model, stage):
    lines, _, index, other, replacement = example
    owners = {index: (2, lines[2]), other: (4, lines[4])}

    def recreate(rows, *args):
        result = list(rows)
        result[4] = "".join([rows[4][:-1], rows[4][-1:]])
        assert result[4] == rows[4] and result[4] is not rows[4]
        return result

    def unchanged(rows, *args):
        return list(rows)

    with patch.object(hopf, "_reference_body_lines", side_effect=recreate if stage == "reference" else unchanged), \
            patch.object(hopf, "_verified_hopf_chain_lines", side_effect=recreate if stage == "chain" else unchanged), \
            patch.object(lift, "project_verified_hopf_lift_conclusion", side_effect=recreate if stage == "lift" else unchanged):
        result, updated = hopf.project_owned_source_and_hopf_summary(lines, verified_model, owners)
    assert result[2] == replacement and updated is None
    assert owners == {index: (2, lines[2]), other: (4, lines[4])}


def test_incomplete_model_keeps_legacy_rows_and_no_owner_transfer(example, verified_model):
    lines, _, index, _, _ = example
    partial = replace(verified_model, status=ProofSearchStatus.PARTIAL)
    result, updated = hopf.project_owned_source_and_hopf_summary(
        lines, partial, {index: (2, lines[2])}, reference_bodies_emitted=True)
    assert result == lines and updated is None
