"""Ownership contracts for the already verified Hopf chain and lift display."""
from __future__ import annotations

from unittest.mock import patch

import pytest

from phase175_r3r11_cited_hopf_narrative import projection as hopf
from phase175_r3r12_hopf_conclusion import projection as lift
from phase178_r17r3_common_renderer.projection import (
    ExpandedEmissionOwner, MergedEmissionOwner, group_emission_owners,
)
from web_app import create_app


# Exact read-only D5C5C1 public-route observations. These are test fixtures,
# never production matching criteria or evidence of new mathematical steps.
BEFORE = ['使用する結果',
 '',
 "**[R1] 先行DB $\\pi_{6}^{2} = \\mathbb{Z}/4\\{\\eta_{2} \\circ \\nu'\\}$, (k=4).**",
 '',
 '**[R2] Lemma 5.7.**',
 '',
 "$E(\\eta_2\\circ\\nu')=0$.",
 '',
 '**[R3] Proposition 4.2 (4.4).**',
 '',
 '$\\pi_i^n\\xrightarrow{E}\\pi_{i+1}^{n+1}\\xrightarrow{H}\\pi_{i+1}^{2n+1}\\xrightarrow{\\Delta}\\pi_{i-1}^{n}\\xrightarrow{E}\\pi_i^{n+1}$ '
 'は完全.',
 '',
 '**[R4] 先行DB $\\pi_{7}^{5} = \\mathbb{Z}/2\\{\\eta_{5}^{2}\\}$, (k=2).**',
 '',
 '**[R5] Chapter V, i).**',
 '',
 '$n\\ge 2$ に対し, $\\eta_n=E^{n-2}\\eta_2$ と定義する.',
 '',
 '**[R6] Proposition 2.2.**',
 '',
 '$H(\\alpha\\circ E\\beta)=H(\\alpha)\\circ E\\beta$.',
 '',
 '**[R7] (5.3).**',
 '',
 "$H\\left(\\nu'\\right) = \\eta_{5}$.",
 '',
 '証明',
 '',
 '$\\pi_{7}^{3}$の群構造を決定する.',
 '',
 "[R1]より, $\\pi_{6}^{2} = \\mathbb{Z}/4\\{\\eta_{2} \\circ \\nu'\\}$.",
 '',
 "[R2]より, $E(\\eta_{2}\\circ \\nu')=0$.",
 '',
 '$E:\\pi_{6}^{2}\\to \\pi_{7}^{3}$ は零写像.',
 '',
 '[R3]より, $\\pi_{6}^{2} \\xrightarrow{E} \\pi_{7}^{3} \\xrightarrow{H} \\pi_{7}^{5}$ は完全.',
 '',
 '完全性より, $H: \\pi_{7}^{3}\\to \\pi_{7}^{5}$ は単射.',
 '',
 '[R4]より, $\\pi_{7}^{5} = \\mathbb{Z}/2\\{\\eta_{5}^{2}\\}$.',
 '',
 '[R5]より, $E(\\eta_{5})=\\eta_{6}$.',
 '',
 "$\\nu' \\circ \\eta_{6} = \\nu' \\circ E\\eta_{5}$.",
 '',
 "$H\\left(\\nu' \\circ \\eta_{6}\\right) = H\\left(\\nu' \\circ E\\eta_{5}\\right)$.",
 '',
 "$H\\left(\\nu' \\circ E\\eta_{5}\\right) = H\\left(\\nu'\\right) \\circ E\\eta_{5}$.",
 '',
 "[R7]より, $H\\left(\\nu'\\right) = \\eta_{5}$.",
 '',
 "$H\\left(\\nu' \\circ E\\eta_{5}\\right) = \\eta_{5} \\circ E\\eta_{5}$.",
 '',
 "$H\\left(\\nu' \\circ \\eta_{6}\\right) = \\eta_{5} \\circ E\\eta_{5}$.",
 '',
 '$\\eta_{5} \\circ E\\eta_{5} = \\eta_{5}^{2}$.',
 '',
 "$H\\left(\\nu' \\circ \\eta_{6}\\right) = \\eta_{5}^{2}$.",
 '',
 "以上より, $\\pi_{7}^{3} = \\mathbb{Z}/2\\{\\nu' \\circ \\eta_{6}\\}$.",
 '',
 '□']
OWNER_POSITIONS = {0: 30, 2: 32, 3: 34, 5: 36, 6: 38, 7: 40, 11: 42, 14: 44, 15: 46, 17: 48, 18: 50, 19: 52, 20: 54, 21: 56, 22: 58, 24: 60}
MERGED_STEPS = (11, 14, 15, 17, 18, 19, 20, 21, 22)
SUMMARY = "[R5], [R6], [R7]より, $H(\\nu' \\circ \\eta_{6})=H(\\nu' \\circ E\\eta_{5})=H(\\nu') \\circ E\\eta_{5}=\\eta_{5} \\circ E\\eta_{5}=\\eta_{5}^{2}$."
NORMALIZED = "[R2]より, $E(\\eta_{2} \\circ \\nu')=0$."
INSERTED = ['よって, $H: \\pi_{7}^{3}\\to \\pi_{7}^{5}$ は全射.', '', 'よって, $H: \\pi_{7}^{3}\\to \\pi_{7}^{5}$ は同型.', '']

@pytest.fixture(scope="module")
def verified_model():
    app = create_app()
    app.config.update(TESTING=True)
    observed = []
    real = hopf.project_owned_source_and_hopf_summary

    def capture(lines, model, owners, **kwargs):
        observed.append((list(lines), model, dict(owners), kwargs))
        return real(lines, model, owners, **kwargs)

    with patch.object(hopf, "project_owned_source_and_hopf_summary", capture):
        response = app.test_client().get("/?n=3&k=4")
    assert response.status_code == 200 and len(observed) == 1
    rows, model, owners, kwargs = observed[0]
    assert rows == BEFORE
    if not kwargs.get("reference_bodies_emitted", False):
        scope = hopf._completed_scope(model)
        assert scope is not None
        assert hopf._same_row_occurrences(rows, hopf._reference_body_lines(rows, model, scope))
    assert owners == {index: (pos, rows[pos]) for index, pos in OWNER_POSITIONS.items()}
    assert model.root_index == 24 and len(model.steps) == 25
    assert hopf._completed_scope(model) is not None
    assert lift._certified_hopf_lift(model)[3] == (6, 7, 22)
    return model


@pytest.fixture
def original():
    rows = list(BEFORE)
    return rows, {index: (pos, rows[pos]) for index, pos in OWNER_POSITIONS.items()}


@pytest.fixture
def compressed(original):
    rows, owners = original
    rows[32] = NORMALIZED
    rows = rows[:42] + [SUMMARY] + rows[59:]
    updated = {index: (pos, rows[pos]) for index, pos in OWNER_POSITIONS.items() if pos < 42}
    entry = MergedEmissionOwner(42, rows[42], MERGED_STEPS)
    updated.update({index: entry for index in MERGED_STEPS})
    updated[24] = (44, rows[44])
    return rows, updated


def test_complete_chain_and_lift_keep_all_existing_keys(original, verified_model):
    rows, owners = original
    before = list(rows), dict(owners)
    identities = tuple(id(step) for step in verified_model.steps)
    result, updated = hopf.project_owned_source_and_hopf_summary(
        rows, verified_model, owners, reference_bodies_emitted=True,
    )
    legacy = hopf.project_verified_source_and_hopf_summary(
        rows, verified_model, reference_bodies_emitted=True,
    )
    normalized = list(rows)
    normalized[32] = NORMALIZED
    expected = normalized[:42] + [SUMMARY, ""] + INSERTED + normalized[60:]
    assert result == legacy == expected
    assert updated.keys() == owners.keys() and len(updated) == 16
    entry = MergedEmissionOwner(42, SUMMARY, MERGED_STEPS)
    assert all(updated[index] == entry for index in MERGED_STEPS)
    assert updated[2] == (32, NORMALIZED) and updated[24] == (48, rows[60])
    groups = group_emission_owners(updated, result)
    assert len(groups) == 8 and 44 not in groups and 46 not in groups and 23 not in updated
    assert groups[42] == (SUMMARY, MERGED_STEPS)
    assert all(result[pos] is rows[pos] for pos in range(42) if pos != 32)
    assert result[48] is rows[60] and result[-1] is rows[-1]
    assert (rows, owners) == before and identities == tuple(id(step) for step in verified_model.steps)


@pytest.mark.parametrize("kind", ["missing", "wrong", "merged", "expanded"])
def test_uncertified_chain_owners_keep_legacy_text(original, verified_model, kind):
    rows, owners = original
    if kind == "missing":
        del owners[14]
    elif kind == "wrong":
        owners[14], owners[15] = owners[15], owners[14]
    elif kind == "merged":
        entry = MergedEmissionOwner(44, rows[44], (14, 12))
        owners[14] = owners[12] = entry
    else:
        del owners[15]
        owners[14] = ExpandedEmissionOwner(46, rows[46], ((44, rows[44]), (46, rows[46])))
    before = dict(owners)
    result, updated = hopf.project_owned_source_and_hopf_summary(
        rows, verified_model, owners, reference_bodies_emitted=True,
    )
    assert result == hopf.project_verified_source_and_hopf_summary(
        rows, verified_model, reference_bodies_emitted=True,
    )
    assert updated is None and owners == before


def test_intervening_unrelated_row_prevents_chain_transfer(original, verified_model):
    rows, owners = original
    rows.insert(45, "別の説明.")
    owners = {index: (pos + (pos >= 45), text) for index, (pos, text) in owners.items()}
    before = dict(owners)
    result, updated = hopf.project_owned_source_and_hopf_summary(
        rows, verified_model, owners, reference_bodies_emitted=True,
    )
    assert result == hopf.project_verified_source_and_hopf_summary(
        rows, verified_model, reference_bodies_emitted=True,
    )
    assert "別の説明." in result and updated is None and owners == before


@pytest.mark.parametrize("kind", ["missing_root", "wrong_image", "emitted_cyclic"])
def test_lift_requires_certified_anchor_ownership(compressed, verified_model, kind):
    rows, owners = compressed
    if kind == "missing_root":
        del owners[24]
    elif kind == "wrong_image":
        # Keep the map structurally valid but substitute an unrelated member.
        entry = MergedEmissionOwner(42, rows[42], MERGED_STEPS[:-1] + (12,))
        del owners[22]
        owners.update({i: entry for i in entry.step_indices})
    else:
        owners[23] = (28, rows[28])
    before = dict(owners)
    result, updated = hopf._run_owned_summary_stage(
        lift.project_verified_hopf_lift_conclusion, rows, owners, verified_model,
    )
    assert result == lift.project_verified_hopf_lift_conclusion(rows, verified_model)
    assert result[44:48] == INSERTED
    assert updated is None and owners == before


def test_duplicate_group_conclusion_stays_on_legacy_path(compressed, verified_model):
    rows, owners = compressed
    duplicate = rows[44].removeprefix("以上より, ")
    rows[44:44] = [duplicate, ""]
    owners[24] = (46, rows[46])
    owners[23] = (44, duplicate)
    before = dict(owners)
    result, updated = hopf._run_owned_summary_stage(
        lift.project_verified_hopf_lift_conclusion, rows, owners, verified_model,
    )
    assert result == lift.project_verified_hopf_lift_conclusion(rows, verified_model)
    assert duplicate not in result and result[44:48] == INSERTED
    assert updated is None and owners == before
