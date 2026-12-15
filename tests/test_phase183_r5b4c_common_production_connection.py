"""One owned equality entry for complete proofs; guard old display passes."""
from dataclasses import replace

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase171_r20r13_eta_sentence_layout import projection as layout
from phase176_r3r55_equality_display_isolated import projection as zero
from phase178_r17r3_common_renderer.projection import MergedEmissionOwner, group_emission_owners
from phase179_r33_common_equality_chain_renderer import projection as cited
from phase183_r3b_proof_sections import project_owned_proof_sections
from tests.test_phase183_r5b2_zero_equality_chains import example
from tests.test_phase183_r5b4b_common_projection_context import with_preamble
from tests.test_phase180_r11b2b_double_image_elision import canonical, substitution_input


@pytest.mark.parametrize('single', [True, False])
def test_formatter_uses_common_projection_for_both_shapes(monkeypatch, single):
    if single:
        lines, model, owners, _ = with_preamble(monkeypatch)
    else:
        lines, model, owners = example(monkeypatch, prior=True, single=False)
    saved = (list(lines), dict(owners), model.steps, model.citations)
    stages = []
    for name in ('project_owned_zero_transfer_chains', 'extend_owned_zero_transfer_chains',
                 'project_owned_root_equality_chains'):
        original = getattr(zero, name)
        def record(rows, passed, mapped, *, protected=(), original=original, name=name):
            result, updated = original(rows, passed, mapped, protected=protected)
            assert passed is model and protected == (model.root_indices[0],)
            stages.append((name, result, updated))
            return result, updated
        monkeypatch.setattr(zero, name, record)
    legacy_calls = []
    def retain(rows, passed, **kwargs):
        legacy_calls.append((rows, kwargs['equation_owners']))
        return list(rows)
    monkeypatch.setattr(layout, '_format_single_root_proof_sentences', retain)
    output = layout.format_complete_proof_sentences(lines, model, equation_owners=owners,
                                                    equation_protected=(model.root_indices[0],))
    assert [name for name, _, _ in stages] == [
        'project_owned_zero_transfer_chains', 'extend_owned_zero_transfer_chains',
        'project_owned_root_equality_chains']
    _, rows, mapped = stages[-1]
    assert set(mapped) == set(owners) and mapped[2] == mapped[3]
    assert isinstance(mapped[2], MergedEmissionOwner)
    assert group_emission_owners(mapped, rows)[mapped[2][0]][1] == (2, 3)
    if single:
        assert legacy_calls == [(rows, mapped)] and output == rows
    else:
        assert not legacy_calls
        assert output == layout.split_completed_proof_sentences(project_owned_proof_sections(rows, model, mapped))
    assert (lines, owners, model.steps, model.citations) == saved


@pytest.mark.parametrize('violation', ['drop', 'duplicate'])
def test_legacy_projection_cannot_lose_or_duplicate_merged_row(monkeypatch, violation):
    lines, model, owners, _ = with_preamble(monkeypatch)
    calls = []
    def legacy(rows, passed, **kwargs):
        current = kwargs['equation_owners']
        calls.append((rows, current))
        entry = current[2]
        if not isinstance(entry, MergedEmissionOwner):
            return list(rows)
        result = list(rows)
        if violation == 'drop':
            result.pop(entry.position)
        else:
            result.insert(entry.position, entry.text)
        return result
    monkeypatch.setattr(layout, '_format_single_root_proof_sentences', legacy)
    before = (list(lines), dict(owners))
    assert layout.format_complete_proof_sentences(lines, model, equation_owners=owners) == lines
    assert len(calls) == 2 and isinstance(calls[0][1][2], MergedEmissionOwner)
    assert calls[1] == (lines, owners) and (lines, owners) == before


def test_incomplete_proof_does_not_enter_common_pipeline(monkeypatch):
    lines, model, owners, _ = with_preamble(monkeypatch)
    monkeypatch.setattr(zero, 'project_owned_equality_chains',
                        lambda *a, **k: pytest.fail('incomplete proof entered common pipeline'))
    incomplete = replace(model, status=ProofSearchStatus.PARTIAL)
    assert layout.format_complete_proof_sentences(lines, incomplete, equation_owners=owners) is lines


def test_no_owners_preserves_historical_formatter(monkeypatch):
    lines, model, _, _ = with_preamble(monkeypatch)
    calls = []
    def legacy(rows, passed, **kwargs):
        calls.append((rows, passed, kwargs['equation_owners']))
        return ['legacy display']
    monkeypatch.setattr(layout, '_format_single_root_proof_sentences', legacy)
    assert layout.format_complete_proof_sentences(lines, model) == ['legacy display']
    assert calls == [(lines, model, None)]


@pytest.mark.parametrize('location', ['outside', 'inside'])
def test_cited_substitution_respects_explicit_merged_rows(substitution_input, location):
    # Use an actual screened proof and its measured substitution interval.
    # The injected second owner is deliberately synthetic display metadata;
    # this test verifies only interval protection and occurrence tracking.
    model, raw, (before, expected_after, expected_rows) = substitution_input
    index = 58 if location == 'outside' else 47
    extra = next(i for i in range(len(model.steps)) if i not in before)
    pos, text = before[index]
    record = MergedEmissionOwner(pos, text, (extra, index))
    owners = dict(before)
    owners[extra] = owners[index] = record
    snapshot = dict(owners)
    output = cited.project_cited_substitution(raw, model, owners)
    if location == 'inside':
        assert output is raw and owners == snapshot
    else:
        assert output == expected_rows
        assert set(owners) == set(expected_after) | {extra}
        assert owners[extra] == owners[index] == MergedEmissionOwner(expected_after[index][0], text, (extra, index))
        assert all(owners[i] == value for i, value in expected_after.items() if i != index)
        assert group_emission_owners(owners, output)[expected_after[index][0]][1] == (extra, index)
