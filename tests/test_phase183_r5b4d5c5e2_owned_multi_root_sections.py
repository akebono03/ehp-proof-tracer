"""Retain checked section row ownership through the existing common split."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase171_r20r13_eta_sentence_layout import projection as layout
import phase183_r3b_proof_sections as sections
from phase178_r17r3_common_renderer.projection import (
    MergedEmissionOwner, ProjectionRows, group_emission_owners,
)
from web_app import create_app


@pytest.fixture(scope="module")
def public_example():
    app = create_app()
    app.config.update(TESTING=True)
    captured = []
    real = sections.project_owned_proof_sections_with_owners

    def observe(lines, model, owners):
        before = list(lines), dict(owners)
        rows, updated = real(lines, model, owners)
        assert before == (lines, owners)
        captured.append((list(lines), model, dict(owners), rows, updated))
        return rows, updated

    with patch.object(sections, "project_owned_proof_sections_with_owners", observe):
        with patch.object(layout, "split_owned_proof_sentences",
                          wraps=layout.split_owned_proof_sentences) as split:
            response = app.test_client().get("/statements?chapter=5&statement=lemma-5-2")
    assert response.status_code == 200 and len(captured) == 1
    lines, model, owners, rows, updated = captured[0]
    split.assert_called_once_with(rows, updated)
    return lines, model, owners, rows, updated


def test_public_sections_retain_all_keys_and_exact_legacy_text(public_example):
    lines, model, owners, rows, updated = public_example
    assert model.root_indices == (35, 88, 146, 222)
    assert len(model.steps) == 223 and len(model.citations) == 13
    assert rows == sections.project_owned_proof_sections(lines, model, owners)
    assert len(owners) == len(updated) == 68 and updated.keys() == owners.keys()
    groups = group_emission_owners(updated, rows)
    assert len(groups) == 60
    assert [updated[r][0] for r in model.root_indices] == [108, 164, 176, 188]
    for pos, number in zip((62, 110, 166, 178), range(1, 5)):
        assert rows[pos] == f"### ({number}) の証明"
        assert pos not in groups and pos + 1 not in groups
    assert updated[221] == updated[222] == MergedEmissionOwner(188, rows[188], (221, 222))
    assert rows[188].startswith("(1) より, ")
    final, mapped = layout.split_owned_proof_sentences(rows, updated)
    assert final == layout.split_completed_proof_sentences(rows) and mapped == updated


@pytest.mark.parametrize("kind", ["missing", "wrong_text", "duplicate", "partial",
                                 "open", "hypotheses", "roots"])
def test_ineligible_sections_do_not_publish_ownership(public_example, kind):
    raw_lines, model, raw_owners, _, _ = public_example
    lines, owners = list(raw_lines), dict(raw_owners)
    if kind == "missing":
        owners.pop(5)
    elif kind == "wrong_text":
        owners[5] = (62, "wrong")
    elif kind == "duplicate":
        owners[6] = owners[5]
    elif kind == "partial":
        model = replace(model, status=ProofSearchStatus.PARTIAL)
    elif kind == "open":
        model = replace(model, open_goals=(object(),))
    elif kind == "hypotheses":
        model = replace(model, hypothesis_indices=model.hypothesis_indices[:-1])
    elif kind == "roots":
        model = replace(model, root_indices=tuple(reversed(model.root_indices)))
    before = list(lines), dict(owners)
    rows, updated = sections.project_owned_proof_sections_with_owners(lines, model, owners)
    assert updated is None
    assert rows == sections.project_owned_proof_sections(lines, model, owners)
    assert (lines, owners) == before


def test_duplicate_display_rows_keep_distinct_origins(public_example):
    original, model, original_owners, _, _ = public_example
    lines, owners = list(original), dict(original_owners)
    lines[64] = lines[62]
    owners[6] = (64, lines[64])
    before = list(lines), dict(owners)
    rows, updated = sections.project_owned_proof_sections_with_owners(lines, model, owners)
    assert updated is not None and updated[5] == (64, rows[64])
    assert updated[6] == (66, rows[66]) and rows[64] == rows[66]
    assert (lines, owners) == before


def test_failed_synchronization_preserves_historical_output(public_example):
    lines, model, owners, expected, _ = public_example
    before = list(lines), dict(owners)
    with patch.object(ProjectionRows, "synchronize", side_effect=ValueError("invalid origins")):
        rows, updated = sections.project_owned_proof_sections_with_owners(lines, model, owners)
    assert rows == expected and updated is None
    assert (lines, owners) == before


def test_unsupported_merged_sentence_split_stays_legacy(public_example):
    original, model, original_owners, _, _ = public_example
    lines, owners = list(original), dict(original_owners)
    lines[84] = "A. B."
    owners[22] = owners[23] = MergedEmissionOwner(84, lines[84], (22, 23))
    rows, updated = sections.project_owned_proof_sections_with_owners(lines, model, owners)
    assert updated is not None
    with patch.object(layout, "split_owned_proof_sentences") as split:
        final = layout._split_tracked_or_legacy(rows, updated, tuple(rows), tuple(rows), model=model)
    split.assert_not_called()
    assert final == layout.split_completed_proof_sentences(rows)
