"""Only checked definition specialization may carry an indirect source tag."""
from dataclasses import replace

import pytest

from expression import Multiple, Suspension
from phase168_r3_4_link_bridge import build_linked_proof_narrative_model
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase168_r3_12_body_binding import build_narrative_body_lines
from phase168_r3_29_order_projection import project_narrative_order, project_scoped_step_representatives
from phase169_r3k_narrative_projection import (
    project_eta_definition_citation_numbers, project_specialization_citation_numbers,
    project_generator_order_reason,
)
from phase176_r3r55_equality_display_isolated.projection import project_zero_transfer_chains
from phase182_lemma52_closure import (
    build_lemma52_closure_bridge, lemma52_closure_scope, reconstruct_lemma52_closure,
)
from proof import ProofRule, Relation, RelationType
from statement_proof_scope import verify_statement_proof


@pytest.fixture(scope='module')
def live():
    bridge = build_lemma52_closure_bridge()
    scope = lemma52_closure_scope()
    result = reconstruct_lemma52_closure(bridge, scope=scope)
    assert verify_statement_proof(result, bridge, scope=scope) == (204, 16)
    model = build_linked_proof_narrative_model(result, bridge)
    reps = project_scoped_step_representatives(model)
    order = tuple(dict.fromkeys(reps[e.step_index] for e in project_narrative_order(model)))
    body = {line.step_index: line for line in build_narrative_body_lines(result, model)}
    hidden, chains = project_zero_transfer_chains(model, order, body)
    return result, model, order, body, hidden, chains


def test_live_definition_source_is_bound_to_actual_specializations(live):
    from tests.test_phase183_r5b3c_root_equality_chains import assert_root_display
    result, model, order, body, hidden, chains = live
    eta = tuple(c.number for c in model.citations if c.reference.locator == 'Chapter V, i)')
    assert len(eta) == 1
    visible = [i for i in order if project_eta_definition_citation_numbers(model, model.steps[i]) and i not in hidden]
    assert len(visible) == 1
    step = model.steps[visible[0]]
    assert project_eta_definition_citation_numbers(model, step) == eta
    carried = [i for i in chains if project_specialization_citation_numbers(model, model.steps[i], hidden)]
    assert len(carried) == 1
    chain = model.steps[carried[0]]
    assert project_specialization_citation_numbers(model, chain, hidden) == eta
    assert project_specialization_citation_numbers(model, chain) == ()
    assert isinstance(step.conclusion.lhs, Suspension)
    assert not isinstance(step.conclusion.lhs.expression, Multiple)
    assert isinstance(chain.conclusion.lhs, Suspension)
    assert isinstance(chain.conclusion.lhs.expression, Multiple)
    prose = render_model_backed_narrative_markdown(result, model).split('\n証明\n', 1)[1]
    tag = f'[R{eta[0]}]'
    from tests.test_phase183_r6b6_hopf_narrative import EXPECTED as R6B6, expected_r6b6_previous_body
    from tests.test_phase183_r6b7_bracket_narrative import expected_r6b7_previous_body
    from tests.test_phase183_r6b10a_bracket_alias import expected_r6b10a_previous_body
    from tests.test_phase183_r6b10b_representative_alias import expected_r6b10b_previous_body
    from tests.test_phase183_r6b11a_representative_conclusion_reason import expected_r6b11a_previous_body
    from tests.test_phase183_r6b11b_hopf_conclusion_reason import expected_r6b11b_previous_body
    from tests.test_phase183_r6b11c_projected_coset_reason import expected_r6b11c_previous_body
    from tests.test_phase183_r6b11d_exactness_conclusion_narrative import expected_r6b11d_previous_body
    from tests.test_phase183_r6b12a_low_dimensional_case_narrative import expected_r6b12a_previous_body
    previous = expected_r6b6_previous_body(expected_r6b7_previous_body(expected_r6b10a_previous_body(expected_r6b10b_previous_body(expected_r6b11a_previous_body(expected_r6b11b_previous_body(expected_r6b11c_previous_body(expected_r6b11d_previous_body(expected_r6b12a_previous_body(prose)))))))))
    assert f'{tag}より, ${body[visible[0]].statement_latex}$.' in previous
    assert visible[0] in R6B6[0][2] and f'${body[visible[0]].statement_latex}$' in R6B6[0][1]
    assert prose.splitlines().count(R6B6[0][1]) == 1 and tag in R6B6[0][1]
    from tests.test_phase183_r6b2_direct_consequence_narrative import EXPECTED, LEMMA
    before, after, keys, _ = EXPECTED[LEMMA][0]
    assert carried[0] == keys[0]
    assert before[0] == f'{tag}の定義と既に示した零等式より, {chains[carried[0]]}'
    assert previous.splitlines().count(after) == 1
    assert R6B6[1][0][-1] == after and R6B6[1][2][-2:] == keys
    assert prose.splitlines().count(R6B6[1][1]) == 1 and after not in prose.splitlines()
    assert tag in R6B6[1][1] and chains[carried[0]].split("$")[1] in R6B6[1][1]
    assert prose.count(tag) == previous.count(tag) == 2
    for i in model.root_indices:
        assert_root_display(prose, i, body[i].statement_latex)


def test_no_unrestricted_ancestor_citation_or_unlinked_definition(live):
    _, model, order, _, hidden, _ = live
    candidates = [model.steps[i] for i in order if project_eta_definition_citation_numbers(model, model.steps[i])]
    assert len(candidates) == 2
    step = next(s for s in candidates if len(s.premises) == 1)
    parent = step.premises[0]
    assert project_eta_definition_citation_numbers(model, replace(step, premises=())) == ()
    assert project_eta_definition_citation_numbers(model, replace(step, rule=ProofRule.GIVEN)) == ()
    source = parent.premises[0]
    unlinked = replace(parent, premises=(replace(source),))
    assert project_eta_definition_citation_numbers(model, replace(step, premises=(unlinked,))) == ()
    wrong = Relation(step.conclusion.lhs, step.conclusion.lhs, RelationType.EQUALITY)
    assert project_eta_definition_citation_numbers(model, replace(step, conclusion=wrong)) == ()
    numbers = list(model.step_citation_numbers)
    numbers[next(i for i, s in enumerate(model.steps) if s is source)] = ()
    assert project_eta_definition_citation_numbers(replace(model, step_citation_numbers=tuple(numbers)), step) == ()
    for i in order:
        s = model.steps[i]
        if s.inference_rule and s.inference_rule.name == 'integer multiplication associates':
            assert project_specialization_citation_numbers(model, s, hidden) == ()


def test_order_reason_requires_the_actual_cyclic_generator(live):
    result, model, order, body, _, _ = live
    steps = [i for i in order if project_generator_order_reason(model.steps[i])]
    assert steps
    prose = render_model_backed_narrative_markdown(result, model).split('\n証明\n', 1)[1]
    for i in steps:
        step = model.steps[i]
        assert project_generator_order_reason(replace(step, premises=())) is None
        assert project_generator_order_reason(replace(step, rule=ProofRule.GIVEN)) is None
        rel = step.conclusion
        wrong = replace(rel, lhs=Multiple(rel.lhs.coefficient + 1, rel.lhs.expression))
        assert project_generator_order_reason(replace(step, conclusion=wrong)) is None
        sentence = f'生成元の位数より, ${body[i].statement_latex}$.'
        from tests.test_phase183_r6b6_hopf_narrative import EXPECTED as R6B6
        if i in R6B6[1][2]:
            assert sentence in R6B6[1][0]
            assert prose.splitlines().count(R6B6[1][1]) == 1
            assert sentence not in prose.splitlines()
            assert body[i].statement_latex in R6B6[1][1]
        else:
            assert sentence in prose
