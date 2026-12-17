"""Checked composite image merges retain the exact existing proof-step owners."""
from __future__ import annotations

from dataclasses import replace
from unittest.mock import patch

import pytest

from homotopy_groups import TodaPrimaryGroupZeroStatement
from phase165_r52_partial_proof import ProofSearchStatus
from phase165_r52_r9_shared_math import build_shared_typed_bridge
from phase165_r55_nk_only_goal import search_group_from_registered_goal
from phase166_r3t_goal_source_binding.goal_source import resolve_specialized_goal_citing_id
from phase168_r3_4_link_bridge import build_linked_proof_narrative_model
from phase168_r3_41p13_trust_boundary import verify_proof_tree_for_narrative
from phase174_r3_r7_r70_verified_narrative_projection import projection as general
from proof import Relation, RelationType
from phase178_r17r3_common_renderer.projection import (
    ExpandedEmissionOwner, MergedEmissionOwner, group_emission_owners,
)


@pytest.fixture(scope="module")
def verified_model():
    bridge = build_shared_typed_bridge()
    contexts = []
    result = search_group_from_registered_goal(n=6, k=5, bridge=bridge, context_sink=contexts.append)
    assert result.status is ProofSearchStatus.COMPLETE and not result.open_goals
    assert len(contexts) == 1
    # This target is derived, not a positioned assertion. Mirror the canonical
    # web_group_proof handoff; keep the source-leaf and inference replay checks.
    citing = resolve_specialized_goal_citing_id(bridge, result.conclusion)
    assert citing is None
    valid_derived_group = (
        isinstance(result.conclusion, Relation)
        and result.conclusion.relation_type is RelationType.EQUALITY
        and result.conclusion.lhs == result.target
    ) or (
        isinstance(result.conclusion, TodaPrimaryGroupZeroStatement)
        and result.conclusion.group == result.target
    )
    assert valid_derived_group
    verify_proof_tree_for_narrative(
        result, contexts[0], citing_assertion_id=None, derived_target_without_citing_id=True,
    )
    return build_linked_proof_narrative_model(result, contexts[0])


@pytest.fixture
def example():
    lines = [
        "証明", "", r"$E(\nu_{5})=\nu_{6}$.", "", r"$E(\eta_{8}^{2})=\eta_{9}^{2}$.",
        "", r"[R2]より, $\nu_{6} \circ \eta_{9} = 0$.",
        "", r"[R2]より, $E(\nu_{5} \circ \eta_{8}^{2})=0$.", "", "□",
    ]
    owners = {1: (2, lines[2]), 2: (4, lines[4]), 6: (6, lines[6]), 7: (8, lines[8])}
    combined = (r"懸垂と合成の関係および [R2]より, "
                r"$E(\nu_{5} \circ \eta_{8}^{2})=\nu_{6} \circ \eta_{9}^{2}=0$.")
    return lines, owners, combined


def test_typed_composite_merge_preserves_every_existing_key(verified_model, example):
    lines, owners, combined = example
    before, owner_before = list(lines), dict(owners)
    rows, updated = general.project_owned_general_narrative(lines, verified_model, owners)
    assert rows == general.project_verified_general_narrative(lines, verified_model)
    assert rows == lines[:2] + [combined, ""] + lines[8:]
    entry = MergedEmissionOwner(2, combined, (1, 2, 6))
    assert updated == {1: entry, 2: entry, 6: entry, 7: (4, lines[8])}
    assert group_emission_owners(updated, rows) == {
        2: (combined, (1, 2, 6)), 4: (lines[8], (7,)),
    }
    assert rows[4] is lines[8] and lines == before and owners == owner_before


@pytest.mark.parametrize("kind", ["missing", "wrong", "merged", "expanded"])
def test_unsupported_or_wrong_owner_declines_transfer(verified_model, example, kind):
    lines, owners, combined = example
    if kind == "missing":
        del owners[2]
    elif kind == "wrong":
        owners[2], owners[6] = owners[6], owners[2]
    elif kind == "merged":
        owner = MergedEmissionOwner(2, lines[2], (1, 10))
        owners[1] = owners[10] = owner
    else:
        owners[1] = ExpandedEmissionOwner(4, lines[4], ((2, lines[2]), (4, lines[4])))
        del owners[2]
    before = dict(owners)
    rows, updated = general.project_owned_general_narrative(lines, verified_model, owners)
    assert rows == general.project_verified_general_narrative(lines, verified_model)
    assert rows[2] == combined and updated is None and owners == before


def test_extra_nonblank_row_and_ambiguous_text_do_not_merge(verified_model, example):
    lines, owners, _ = example
    for text in ("unrelated proof row.", lines[2]):
        rows = list(lines)
        rows[3] = text
        projected, updated = general.project_owned_general_narrative(rows, verified_model, owners)
        assert projected == rows and updated == owners and updated is not owners


@pytest.mark.parametrize("stage", ["_project_delta_consequence", "_project_zero_root_explanation"])
def test_other_text_stage_identity_loss_disables_transfer(verified_model, example, stage):
    lines, owners, combined = example

    def recreate(rows, *args):
        output = list(rows)
        output[4] = "".join([rows[4][:-1], rows[4][-1:]])
        assert output[4] == rows[4] and output[4] is not rows[4]
        return output

    with patch.object(general, stage, side_effect=recreate):
        rows, updated = general.project_owned_general_narrative(lines, verified_model, owners)
    assert rows[2] == combined and updated is None


def test_incomplete_model_cannot_transfer(verified_model, example):
    lines, owners, _ = example
    rows, updated = general.project_owned_general_narrative(
        lines, replace(verified_model, status=ProofSearchStatus.PARTIAL), owners)
    assert rows == lines and updated is None
