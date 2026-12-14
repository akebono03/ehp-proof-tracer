"""Proof-backed generator-order prose; forged or absent steps fail closed."""
from __future__ import annotations

from types import SimpleNamespace

import pytest

from phase171_r2j_r4_r8_cyclic_structure.audit import build_cyclic_pi63_proof
from phase171_r20r12_verified_cyclic_narrative.projection import (
    suppress_exact_duplicate_body_lines, verified_order_four_summary,
)
from proof import ProofRule


@pytest.fixture(scope="module")
def prior_proof_model():
    root, ancestors, report = build_cyclic_pi63_proof()
    assert report["pi63_cyclic_group_proven"] is True
    return SimpleNamespace(
        steps=ancestors,
        root_index=next(i for i, step in enumerate(ancestors) if step is root),
    )


def test_real_prior_inferred_proof_has_cardinality_and_nonzero_double(prior_proof_model):
    paragraph = verified_order_four_summary(prior_proof_model)
    assert paragraph is not None
    assert r"\operatorname{ord}" in paragraph
    assert r"\neq0" in paragraph
    assert r"\cdot" in paragraph
    assert r"\longrightarrow" in paragraph
    assert "短完全列" in paragraph


def test_non_inferred_root_or_missing_ancestors_cannot_produce_prose(prior_proof_model):
    root = prior_proof_model.steps[prior_proof_model.root_index]
    forged = SimpleNamespace(conclusion=root.conclusion, rule=ProofRule.GIVEN, premises=())
    assert verified_order_four_summary(SimpleNamespace(steps=(forged,), root_index=0)) is None
    assert verified_order_four_summary(SimpleNamespace(steps=(root,), root_index=0)) is None
    assert verified_order_four_summary(SimpleNamespace(steps=(), root_index=None)) is None


def test_exact_duplicate_body_suppression_preserves_references_and_distinct_sources():
    rows = [
        "使用する結果", "", "[R1] source", "", "証明", "",
        "[R1]より, $E(\\eta_2)=\\eta_3$.", "",
        "[R1]より, $E(\\eta_2)=\\eta_3$.", "",
        "[R2]より, $E(\\eta_2)=\\eta_3$.", "",
        "以上より, $\\pi_6^3=\\mathbb{Z}/4$.",
    ]
    cleaned = suppress_exact_duplicate_body_lines(rows)
    assert cleaned.count("[R1]より, $E(\\eta_2)=\\eta_3$.") == 1
    assert "[R2]より, $E(\\eta_2)=\\eta_3$." in cleaned
    assert cleaned[2] == "[R1] source"
    assert cleaned[-1].startswith("以上より")


def test_duplicate_projection_rejects_invalid_input():
    with pytest.raises(TypeError):
        suppress_exact_duplicate_body_lines(["ok", None])


def test_duplicate_body_suppression_updates_only_retained_occurrence_owners():
    first, other = '[R1]より, $a=b$.', '[R2]より, $a=b$.'
    rows = [first, '証明', '', first, '', first, '', other, '', '$c=d$.', '', '□']
    owners = {1: (3, first), 2: (5, first), 3: (7, other), 4: (9, '$c=d$.'),
              5: (4, first), 6: (99, other), 7: (True, '証明'), 8: (9, '$c=d$.')}
    original = list(rows)
    result = suppress_exact_duplicate_body_lines(rows, owners=owners)
    assert result == suppress_exact_duplicate_body_lines(original)
    assert rows == original
    assert result == original[:5] + original[6:]
    assert owners == {1: (3, first), 3: (6, other)}
    assert suppress_exact_duplicate_body_lines(result, owners=owners) == result
    assert owners == {1: (3, first), 3: (6, other)}


def test_duplicate_body_ownership_is_synchronized_in_public_renderer():
    from unittest.mock import patch
    from phase171_r20r12_verified_cyclic_narrative import projection as cyclic
    from phase171_r20r13_eta_sentence_layout import projection as layout
    from web_group_proof import build_standard_web_group_proof_view

    real = cyclic.suppress_exact_duplicate_body_lines
    real_format = layout.format_complete_proof_sentences
    calls, formatted = [], []

    def record(lines, *, owners=None):
        assert owners is not None
        before, old = list(lines), dict(owners)
        output = real(lines, owners=owners)
        calls.append((before, old, list(output), dict(owners)))
        return output

    def record_format(lines, model, **kwargs):
        formatted.append((list(lines), dict(kwargs['equation_owners']), tuple(model.steps)))
        return real_format(lines, model, **kwargs)

    with patch.object(cyclic, 'suppress_exact_duplicate_body_lines', side_effect=record), patch.object(
            layout, 'format_complete_proof_sentences', side_effect=record_format):
        view = build_standard_web_group_proof_view(n=3, k=3, require_catalog_match=True)
    assert view.key == 'generic-complete-proof' and not view.partial_result
    (before, old, after, updated), = calls
    (entry, owners, steps), = formatted
    assert len(steps) == 60 and len(before) > len(after)
    assert after == real(before)
    for i in (52, 53, 54):
        pos, text = old[i]
        assert before[pos] == text
        assert updated[i] == (pos - 1, text)
        assert owners[i] == updated[i]
        assert entry[owners[i][0]] == text
