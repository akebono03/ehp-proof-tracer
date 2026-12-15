"""Extend only the verified legacy zero chains, with all emission owners."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase176_r3r55_equality_display_isolated import projection as zero
from phase178_r17r3_common_renderer.projection import group_emission_owners
from tests.test_phase183_r5b2_zero_equality_chains import EXPECTED, expected_r5b2_format

BEFORE = (EXPECTED[(139, 140)],
          r'$2\left(2\beta\right) = 2\left(\eta_{3} \circ Eα \circ \eta_{i + 1}\right) = 0$.',
          r'$4\beta = 2\left(2\beta\right) = 0$.')
AFTER = r'(2) および[R6]および既に示した零等式より, $4\beta = 2\left(2\beta\right) = 2\left(\eta_{3} \circ Eα \circ \eta_{i + 1}\right) = \eta_{3} \circ \left(2\left(Eα \circ \eta_{i + 1}\right)\right) = 0$.'


def expected_r5b3b_format(lines, owners, plan, reasons):
    """Independent regression of the exact permitted public edit."""
    output = expected_r5b2_format(lines, owners, plan, reasons)
    assert output.count(BEFORE[0]) == 1
    start = output.index(BEFORE[0])
    assert output[start:start+5] == [BEFORE[0], '', BEFORE[1], '', BEFORE[2]]
    return output[:start] + [AFTER] + output[start+5:]


@pytest.fixture(scope='module')
def live():
    from phase171_r20r13_eta_sentence_layout import projection as layout
    from web_app import create_app

    records = []
    real = layout.format_complete_proof_sentences

    def capture(lines, model, **kwargs):
        old = dict(kwargs['equation_owners'])
        protected = kwargs['equation_protected']
        output, owners = zero.project_owned_zero_transfer_chains(lines, model, old, protected=protected)
        assert len(group_emission_owners(owners, output)) == 64
        records.append((output, model, owners, protected))
        return real(lines, model, **kwargs)

    app = create_app()
    app.config.update(TESTING=True)
    with patch.object(layout, 'format_complete_proof_sentences', capture):
        response = app.test_client().get('/statements?chapter=5&statement=lemma-5-2')
    assert response.status_code == 200 and len(records) == 1
    return records[0]


def test_live_compound_chain_preserves_ownership(live):
    from phase183_r3b_proof_sections import project_owned_proof_sections
    lines, model, owners, protected = live
    saved = (list(lines), dict(owners), model.steps, model.citations)
    output, mapped = zero.extend_owned_zero_transfer_chains(lines, model, owners, protected=protected)
    groups = group_emission_owners(mapped, output)
    assert len(groups) == 62 and set(mapped) == set(owners) and len(mapped) == 68
    assert {members for _, members in groups.values() if len(members)>1} == {
        (22, 23), (49, 50), (53, 54), (139, 140, 142, 144)}
    assert mapped[120][1] == owners[120][1]
    public = project_owned_proof_sections(output, model, mapped)
    assert public.count(AFTER) == 1 and not any(s in public for s in BEFORE)
    assert (lines, owners, model.steps, model.citations) == saved


@pytest.mark.parametrize('failure', ['protected_seed', 'replay', 'missing_owner', 'wrong_text',
                                    'partial', 'missing_legacy_evidence', 'root'])
def test_extension_declines_unsafe_merges(live, failure, monkeypatch):
    from phase165_r52_partial_proof import ProofSearchStatus
    from phase179_r18_common_finite_order_renderer import projection as finite
    lines, model, owners, protected = live
    lines, owners = list(lines), dict(owners)
    if failure == 'protected_seed':
        protected = set(protected) | {139}
    elif failure == 'replay':
        monkeypatch.setattr(finite, 'replayable_inference', lambda *_: False)
    elif failure == 'missing_owner':
        owners.pop(142)
    elif failure == 'wrong_text':
        pos, _ = owners[142]
        lines[pos] = '$incorrect = 0$.'
        owners[142] = (pos, lines[pos])
    elif failure == 'partial':
        model = replace(model, status=ProofSearchStatus.PARTIAL)
    elif failure == 'missing_legacy_evidence':
        monkeypatch.setattr(zero, 'project_zero_transfer_chains', lambda *_: (frozenset(), {}))
    elif failure == 'root':
        model = replace(model, root_indices=model.root_indices[:2] + (142,) + model.root_indices[2:])
    saved = (list(lines), dict(owners))
    result, mapped = zero.extend_owned_zero_transfer_chains(lines, model, owners, protected=protected)
    assert result is lines and mapped is owners and (lines, owners) == saved
