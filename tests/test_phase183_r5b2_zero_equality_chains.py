"""Owned zero-chain compression with exact typed evidence and public regression."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase176_r3r55_equality_display_isolated import projection as zero_projection
from phase178_r17r3_common_renderer.projection import MergedEmissionOwner, group_emission_owners

# Independent measured regression expectations, never used by production.
EXPECTED = {
    (22, 23): r'仮定および[R4]より, $\left(2\iota_{3}\right) \circ α = 2α = 0$.',
    (49, 50): r'[R6]および既に示した零等式より, $\eta_{3} \circ \left(2\iota_{4}\right) = 2\eta_{3} = 0$.',
    (53, 54): r'仮定および[R6]より, $α \circ \left(2\iota_{i}\right) = 2α = 0$.',
    (139, 140): r'(2) および[R6]および既に示した零等式より, $2\left(\eta_{3} \circ Eα \circ \eta_{i + 1}\right) = \eta_{3} \circ \left(2\left(Eα \circ \eta_{i + 1}\right)\right) = 0$.',
}


def expected_r5b2_format(lines, owners, plan, reasons):
    """Independent exact R4-to-R5B2 edit specification for regression tests."""
    expected = list(lines)
    for pos, _, _, _, prefix in reasons:
        expected[pos] = prefix + expected[pos]
    edits = []
    for (a, b), text in EXPECTED.items():
        start, end = owners[a][0], owners[b][0]
        assert end == start + 2 and expected[start+1] == ''
        edits.append((start, end, text))
    for start, end, text in sorted(edits, reverse=True):
        expected[start:end+1] = [text]
    for pos, n in reversed(plan):
        shifted = pos - 2 * sum(start < pos for start, _, _ in edits)
        expected[shifted:shifted] = [f'### ({n}) の証明', '']
    return expected


def example(monkeypatch, *, prior=False, single=False, shared=False):
    from expression import HomotopyElement, Zero
    from proof import InferenceRule, ProofRule, ProofStep, Relation, RelationType
    from phase165_r52_partial_proof import ProofSearchStatus
    from phase168_r3_3_proof_narrative_model import ProofNarrativeModel, NarrativeCitation
    from phase179_r18_common_finite_order_renderer import projection as finite
    from relation_rules import zero_equality_implies_zero_inference_rule

    a, b = (HomotopyElement(s, 3, 4, 3) for s in ('a', 'b'))
    source = ProofStep('source', (), ProofRule.GIVEN)
    known = ProofStep(Relation(b, Zero(), RelationType.ZERO), (source,) if prior else (),
                      ProofRule.INFERENCE if prior else ProofRule.HYPOTHESIS,
                      inference_rule=InferenceRule('known zero') if prior else None)
    eq = ProofStep(Relation(a, b, RelationType.EQUALITY), (source,), ProofRule.INFERENCE,
                   inference_rule=InferenceRule('synthetic equality'))
    result = ProofStep(Relation(a, Zero(), RelationType.ZERO), (known, eq), ProofRule.INFERENCE,
                       inference_rule=zero_equality_implies_zero_inference_rule())
    root = ProofStep('root', (result, eq) if shared else (result,), ProofRule.INFERENCE,
                     inference_rule=InferenceRule('root'))
    second = ProofStep('second root', (root,), ProofRule.INFERENCE,
                       inference_rule=InferenceRule('second root'))
    steps = (source, known, eq, result, root) if single else (source, known, eq, result, root, second)
    model = ProofNarrativeModel(steps=steps, citations=(NarrativeCitation(1, None, (0,), statement_bodies=('source',)),),
        step_citation_numbers=((1,),) + ((),) * (len(steps)-1), root_index=4 if single else None,
        root_indices=(4,) if single else (4, 5), hypothesis_indices=() if prior else (1,),
        status=ProofSearchStatus.COMPLETE)
    lines = ['使用する結果', '', 'source', '', '証明', '']
    owners = {}
    if prior:
        owners[1] = (len(lines), '$b = 0$.')
        lines.extend(('$b = 0$.', ''))
    for i, text in ((2, '[R1]より, $a = b$.'), (3, '$a = 0$.'), (4, 'root.')):
        owners[i] = (len(lines), text)
        lines.extend((text, ''))
    if not single:
        owners[5] = (len(lines), 'second root.')
        lines.extend(('second root.', ''))
    lines.append('□')
    # Synthetic fixture only: mock the local replay/notation boundaries. The
    # live regression below must pass with both actual implementations intact.
    monkeypatch.setattr(finite, 'replayable_inference', lambda statement, step: statement == step.conclusion)
    values = ((known.conclusion, 'b = 0'), (eq.conclusion, 'a = b'), (result.conclusion, 'a = 0'))
    monkeypatch.setattr(zero_projection, '_group_proof_statement_latex',
                        lambda claim, **kwargs: (next((s for c, s in values if c == claim), None), None))
    return lines, model, owners


@pytest.mark.parametrize('prior,single', [(False, False), (True, False), (True, True)])
def test_owned_zero_chain_preserves_every_step(prior, single, monkeypatch):
    lines, model, owners = example(monkeypatch, prior=prior, single=single)
    saved = (list(lines), dict(owners), model.steps, model.citations)
    output, merged = zero_projection.project_owned_zero_transfer_chains(lines, model, owners)
    reason = '[R1]および既に示した零等式より, ' if prior else '[R1]より, '
    pos = owners[2][0]
    assert output == lines[:pos] + [reason + '$a = b = 0$.'] + lines[pos+3:]
    assert merged[2] == merged[3] == MergedEmissionOwner(pos, output[pos], (2, 3))
    assert set(merged) == set(owners)
    assert group_emission_owners(merged, output)[pos][1] == (2, 3)
    assert (lines, owners, model.steps, model.citations) == saved


@pytest.mark.parametrize('failure', ['shared', 'replay', 'protected', 'bad_math', 'unowned',
                                    'bad_source', 'partial', 'wrong_type', 'missing_witness', 'root'])
def test_declines_unproved_or_unsafe_merges(failure, monkeypatch):
    from phase179_r18_common_finite_order_renderer import projection as finite
    from phase165_r52_partial_proof import ProofSearchStatus
    lines, model, owners = example(monkeypatch, prior=failure == 'missing_witness', shared=failure == 'shared')
    protected = ()
    if failure == 'replay':
        monkeypatch.setattr(finite, 'replayable_inference', lambda *args: False)
    elif failure == 'protected':
        protected = (2,)
    elif failure == 'bad_math':
        pos = owners[2][0]
        lines[pos] = '[R1]より, $a = c$.'
        owners[2] = (pos, lines[pos])
    elif failure == 'unowned':
        lines[owners[2][0]+1] = 'unowned sentence'
    elif failure == 'bad_source':
        model = replace(model, citations=())
    elif failure == 'partial':
        model = replace(model, status=ProofSearchStatus.PARTIAL)
    elif failure == 'wrong_type':
        # Wrong conclusion even though the printed row still looks identical.
        from proof import Relation, RelationType
        from expression import HomotopyElement, Zero
        wrong = replace(model.steps[3], conclusion=Relation(HomotopyElement('c', 3, 4, 3), Zero(), RelationType.ZERO))
        root = replace(model.steps[4], premises=(wrong,))
        second = replace(model.steps[5], premises=(root,))
        model = replace(model, steps=model.steps[:3]+(wrong,root,second))
    elif failure == 'missing_witness':
        pos = owners[1][0]
        del owners[1]
        lines[pos] = ''
    elif failure == 'root':
        model = replace(model, root_indices=(3, 5))
    saved = (list(lines), dict(owners))
    output, result = zero_projection.project_owned_zero_transfer_chains(lines, model, owners, protected=protected)
    assert output is lines and result is owners and (lines, owners) == saved


def test_live_lemma52_four_checked_merges():
    from phase168_r3_29_order_projection import project_step_representatives
    from phase171_r20r13_eta_sentence_layout import projection as layout
    from phase183_r3b_proof_sections import plan_owned_proof_sections
    from phase183_r4_premise_references import plan_direct_premise_references
    from tests.test_phase183_r2_web_layout import ProofDOM, _reference_boundary, _row_text
    from web_app import create_app

    real = layout.format_complete_proof_sentences
    recorded = []

    def capture(lines, model, **kwargs):
        owners = dict(kwargs['equation_owners'])
        positions = {id(step): i for i, step in enumerate(model.steps)}
        parents = tuple(tuple(positions[id(p)] for p in s.premises) for s in model.steps)
        reps = project_step_representatives(model)
        plan = plan_owned_proof_sections(lines, model.root_indices, parents, reps, owners)
        reasons = plan_direct_premise_references(model.root_indices, model.hypothesis_indices,
                                                 parents, reps, owners, plan)
        compressed, mapped = zero_projection.project_owned_zero_transfer_chains(
            lines, model, owners, protected=kwargs['equation_protected'])
        groups = group_emission_owners(mapped, compressed)
        assert {members for _, members in groups.values() if len(members)>1} == set(EXPECTED)
        assert len(groups) == 64 and set(mapped) == set(owners) and len(owners) == 68
        from tests.test_phase183_r5b3c_root_equality_chains import expected_r5b3c_format
        from tests.test_phase183_r6b1_exactness_narrative import expected_r6b1_format
        from tests.test_phase183_r6b2_direct_consequence_narrative import expected_r6b2_format
        from tests.test_phase183_r6b3_case_representative_narrative import expected_r6b3_format
        from tests.test_phase183_r6b4_indeterminacy_narrative import expected_r6b4_format
        from tests.test_phase183_r6b5_primary_membership_narrative import expected_r6b5_format
        from tests.test_phase183_r6b6_hopf_narrative import expected_r6b6_format
        from tests.test_phase183_r6b7_bracket_narrative import expected_r6b7_format
        from tests.test_phase183_r6b10a_bracket_alias import expected_r6b10a_format
        from tests.test_phase183_r6b10b_representative_alias import expected_r6b10b_format
        from tests.test_phase183_r6b11a_representative_conclusion_reason import expected_r6b11a_format
        from tests.test_phase183_r6b11b_hopf_conclusion_reason import expected_r6b11b_format
        from tests.test_phase183_r6b11c_projected_coset_reason import expected_r6b11c_format
        from tests.test_phase183_r6b11d_exactness_conclusion_narrative import expected_r6b11d_format
        from tests.test_phase183_r6b12a_low_dimensional_case_narrative import expected_r6b12a_format
        assert real(lines, model, **kwargs) == expected_r6b12a_format(expected_r6b11d_format(expected_r6b11c_format(expected_r6b11b_format(expected_r6b11a_format(expected_r6b10b_format(expected_r6b10a_format(expected_r6b7_format(expected_r6b6_format(expected_r6b5_format(expected_r6b4_format(expected_r6b3_format(
            expected_r6b2_format(expected_r6b1_format(layout.split_completed_proof_sentences(
                expected_r5b3c_format(lines, owners, plan, reasons))))))))))))))))
        assert kwargs['equation_owners'] == owners
        recorded.append(model)
        return real(lines, model, **kwargs)

    app = create_app()
    app.config.update(TESTING=True)
    with patch.object(layout, 'format_complete_proof_sentences', capture):
        response = app.test_client().get('/statements?chapter=5&statement=lemma-5-2')
    assert response.status_code == 200 and len(recorded) == 1
    model = recorded[0]
    assert len(model.steps) == 223 and len(model.citations) == 13
    parsed = ProofDOM(response.get_data(as_text=True), 'statement-proof-rendered-lines')
    assert len(parsed.rows) == 71 and _reference_boundary(parsed.rows) == (24, 25)
    assert len(parsed.math) == 208 and len(parsed.ids) == len(set(parsed.ids)) == 117
    assert sum('仮定' in _row_text(row) for row in parsed.rows[:24]) == 7
    assert sum(_row_text(row).count('仮定') for row in parsed.rows[:24]) == 9
    assert sum('(1) の証明で得た' in _row_text(row) for row in parsed.rows[:24]) == 2
