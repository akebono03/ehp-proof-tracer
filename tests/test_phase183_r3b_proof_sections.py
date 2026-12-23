"""R3B: sections are derived from actual emitted rows and exact ancestry."""
from unittest.mock import patch

import pytest

from phase183_r3b_proof_sections import plan_owned_proof_sections, project_owned_proof_sections


def fixture_data():
    # Node 3 shares the representative of node 1. Node 5 uses roots 2 and 4.
    lines = ['使用する結果', '', 'source', '', '証明', '', 'same.', '',
             'first root.', '', 'same.', '', 'third root.', '', '□']
    roots = (2, 4, 5)
    parents = ((), (0,), (1,), (0,), (3,), (2, 4))
    reps = (0, 1, 2, 1, 4, 5)
    owners = {1: (6, lines[6]), 2: (8, lines[8]), 4: (10, lines[10]), 5: (12, lines[12])}
    return lines, roots, parents, reps, owners


def test_shared_representatives_and_duplicate_sentence_text():
    lines, roots, parents, reps, owners = fixture_data()
    snapshot = (list(lines), dict(owners))
    assert plan_owned_proof_sections(lines, roots, parents, reps, owners) == ((6, 1), (10, 2), (12, 3))
    assert (lines, owners) == snapshot


@pytest.mark.parametrize('failure', ['unowned', 'wrong_text', 'duplicate_position', 'order',
                                     'future_root', 'missing_parent', 'missing_root'])
def test_ambiguous_ownership_never_guesses(failure):
    lines, roots, parents, reps, owners = fixture_data()
    if failure == 'unowned':
        lines[7] = 'unknown owner'
    elif failure == 'wrong_text':
        owners[1] = (6, 'different')
    elif failure == 'duplicate_position':
        owners[0] = owners[1]
    elif failure == 'order':
        owners[2], owners[4] = owners[4], owners[2]
    elif failure == 'future_root':
        roots = (5, 2, 4)
    elif failure == 'missing_parent':
        parents = parents[:3] + ((None,),) + parents[4:]
    elif failure == 'missing_root':
        owners[5] = owners.pop(1)
    assert plan_owned_proof_sections(lines, roots, parents, reps, owners) == ()


def test_single_root_remains_unchanged():
    from types import SimpleNamespace
    lines, _, _, _, owners = fixture_data()
    model = SimpleNamespace(root_index=2, root_indices=(2,))
    assert project_owned_proof_sections(lines, model, owners) is lines
    assert project_owned_proof_sections(lines, SimpleNamespace(root_index=None, root_indices=()), owners) is lines


def test_live_statement_headings_are_only_owned_insertions():
    from phase171_r20r13_eta_sentence_layout import projection
    from phase168_r3_29_order_projection import project_step_representatives
    from tests.test_phase183_r2_web_layout import ProofDOM, _row_text, _reference_boundary
    from web_app import create_app

    real = projection.format_complete_proof_sentences
    observed = []

    def capture(lines, model, **kwargs):
        owners = dict(kwargs['equation_owners'])
        positions = {id(step): i for i, step in enumerate(model.steps)}
        parents = tuple(tuple(positions[id(p)] for p in step.premises) for step in model.steps)
        reps = project_step_representatives(model)
        plan = plan_owned_proof_sections(lines, model.root_indices, parents, reps, owners)
        assert [number for _, number in plan] == [1, 2, 3, 4]
        output = real(lines, model, **kwargs)
        from phase183_r4_premise_references import plan_direct_premise_references
        reasons = plan_direct_premise_references(
            model.root_indices, model.hypothesis_indices, parents, reps, owners, plan)
        from tests.test_phase183_r5b3c_root_equality_chains import expected_r5b3c_format
        expected = expected_r5b3c_format(lines, owners, plan, reasons)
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
        observed.append((model, plan))
        return output

    app = create_app()
    app.config.update(TESTING=True)
    with patch.object(projection, 'format_complete_proof_sentences', capture):
        response = app.test_client().get('/statements?chapter=5&statement=lemma-5-2')
    assert response.status_code == 200 and len(observed) == 1
    model, plan = observed[0]
    assert len(model.steps) == 223 and len(model.citations) == 13
    html = response.get_data(as_text=True)
    parsed = ProofDOM(html, 'statement-proof-rendered-lines')
    separator, heading = _reference_boundary(parsed.rows)
    assert (len(parsed.rows), separator, heading) == (71, 24, 25)
    sections = [(i, _row_text(row)) for i, row in enumerate(parsed.rows)
                if row[0][:2] == ('start', 'h4') and i < separator]
    assert sections == [(0, '(1) の証明'), (6, '(2) の証明'),
                        (17, '(3) の証明'), (21, '(4) の証明')]
    assert _row_text(parsed.rows[separator - 1]) == '□'
    assert len(parsed.math) == 208 and len(parsed.ids) == len(set(parsed.ids)) == 117
