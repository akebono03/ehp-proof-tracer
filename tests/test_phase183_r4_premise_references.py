"""R4: direct premise references preserve all original proof content."""
from unittest.mock import patch

import pytest

from phase183_r3b_proof_sections import plan_owned_proof_sections
from phase183_r4_premise_references import (
    plan_direct_premise_references, premise_reference_prefix,
)


def example():
    # 0 is a hypothesis; 1 is a source. 4 is the checked representative
    # copy of root 3. Root 5 uses it, and root 6 uses both earlier roots.
    lines = ['使用する結果', '', 'source', '', '証明', '', '$a=b$.', '',
             '$b=c$.', '', '[R1]より, $c=d$.', '', '$d=e$.', '', '□']
    roots = (3, 5, 6)
    hypotheses = (0,)
    parents = ((), (), (0,), (2,), (2,), (4, 1), (0, 3, 5))
    reps = (0, 1, 2, 3, 3, 5, 6)
    owners = {i: (p, lines[p]) for i, p in ((2, 6), (3, 8), (5, 10), (6, 12))}
    plan = plan_owned_proof_sections(lines, roots, parents, reps, owners)
    assert plan == ((6, 1), (10, 2), (12, 3))
    return lines, roots, hypotheses, parents, reps, owners, plan


def test_direct_only_and_shared_root_identity():
    lines, roots, hypotheses, parents, reps, owners, plan = example()
    saved = (list(lines), dict(owners))
    actual = plan_direct_premise_references(roots, hypotheses, parents, reps, owners, plan)
    assert actual == ((6, 2, True, (), '仮定より, '),
                      (10, 5, False, (1,), '(1) および'),
                      (12, 6, True, (1, 2), '仮定および(1)および(2)より, '))
    # Node 3 has an indirect hypothesis only. Root 5 also does not acquire
    # the hypothesis through its prior-root premise.
    assert all(i != 3 for _, i, *_ in actual)
    assert (lines, owners) == saved


@pytest.mark.parametrize('text,hypothesis,prior,expected', [
    ('$x=0$.', True, (), '仮定より, '),
    ('[R2]を用いて, $x=0$.', True, (), '仮定および'),
    ('完全性より, $x=0$.', False, (3,), '(3) および'),
    ('$x=0$.', False, (2,), '(2) より, '),
    ('[R1]より, $x=0$.', False, (), ''),
    ('符号を解消して, $x=0$.', False, (1,), '(1) より, '),
])
def test_grammar_does_not_change_existing_reason(text, hypothesis, prior, expected):
    assert premise_reference_prefix(text, hypothesis, prior) == expected


@pytest.mark.parametrize('failure', ['empty_plan', 'duplicate_hypothesis', 'derived_hypothesis', 'root_hypothesis'])
def test_invalid_hypothesis_or_section_plan_declines(failure):
    _, roots, hypotheses, parents, reps, owners, plan = example()
    if failure == 'empty_plan':
        plan = ()
    elif failure == 'duplicate_hypothesis':
        hypotheses = (0, 0)
    elif failure == 'derived_hypothesis':
        hypotheses = (2,)
    elif failure == 'root_hypothesis':
        hypotheses = (3,)
    assert plan_direct_premise_references(roots, hypotheses, parents, reps, owners, plan) == ()


def test_live_lemma52_direct_references_and_no_indirect_references():
    from phase168_r3_29_order_projection import project_step_representatives
    from phase171_r20r13_eta_sentence_layout import projection
    from web_app import create_app
    from tests.test_phase183_r2_web_layout import ProofDOM, _row_text, _reference_boundary

    real = projection.format_complete_proof_sentences
    observed = []

    def capture(lines, model, **kwargs):
        owners = dict(kwargs['equation_owners'])
        positions = {id(step): i for i, step in enumerate(model.steps)}
        parents = tuple(tuple(positions[id(p)] for p in s.premises) for s in model.steps)
        reps = project_step_representatives(model)
        plan = plan_owned_proof_sections(lines, model.root_indices, parents, reps, owners)
        reasons = plan_direct_premise_references(model.root_indices, model.hypothesis_indices,
                                                parents, reps, owners, plan)
        # Fixed indices are independent regression evidence, not production inputs.
        assert [i for _, i, h, _, _ in reasons if h] == [22, 23, 24, 33, 53, 54, 55, 56, 57, 60, 64, 90]
        assert [(i, prior) for _, i, _, prior, _ in reasons if prior] == [
            (139, (2,)), (205, (3,)), (206, (3,)), (220, (1,)), (221, (1,))]
        from tests.test_phase183_r5b3c_root_equality_chains import expected_r5b3c_format
        expected = expected_r5b3c_format(lines, owners, plan, reasons)
        output = real(lines, model, **kwargs)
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
        assert output == expected_r6b12a_format(expected_r6b11d_format(expected_r6b11c_format(expected_r6b11b_format(expected_r6b11a_format(expected_r6b10b_format(expected_r6b10a_format(expected_r6b7_format(expected_r6b6_format(expected_r6b5_format(expected_r6b4_format(expected_r6b3_format(expected_r6b2_format(
            expected_r6b1_format(projection.split_completed_proof_sentences(expected)))))))))))))))
        assert kwargs['equation_owners'] == owners
        observed.append(model)
        return output

    app = create_app()
    app.config.update(TESTING=True)
    with patch.object(projection, 'format_complete_proof_sentences', capture):
        response = app.test_client().get('/statements?chapter=5&statement=lemma-5-2')
    assert response.status_code == 200 and len(observed) == 1
    parsed = ProofDOM(response.get_data(as_text=True), 'statement-proof-rendered-lines')
    assert len(parsed.rows) == 71 and _reference_boundary(parsed.rows) == (24, 25)
    assert len(parsed.math) == 208 and len(parsed.ids) == len(set(parsed.ids)) == 117
    assert sum('仮定' in _row_text(row) for row in parsed.rows[:24]) == 7
    assert sum(_row_text(row).count('仮定') for row in parsed.rows[:24]) == 9
    assert sum('(1) の証明で得た' in _row_text(row) for row in parsed.rows[:24]) == 2
    assert len(observed[0].steps) == 223 and len(observed[0].citations) == 13
