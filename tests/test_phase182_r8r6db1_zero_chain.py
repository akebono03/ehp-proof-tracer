"""Zero-transfer presentation does not replace proof nodes or their citations."""
from dataclasses import replace
from types import SimpleNamespace

from expression import HomotopyElement, Zero
from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_3_proof_narrative_model import ProofNarrativeModel
from phase176_r3r55_equality_display_isolated.projection import project_zero_transfer_chains, project_zero_reason
from proof import InferenceRule, ProofRule, ProofStep, Relation, RelationType
from relation_rules import zero_equality_implies_zero_inference_rule


def fixture():
    a, b = (HomotopyElement(s, 3, 4, 3) for s in ('a', 'b'))
    zero = ProofStep(Relation(b, Zero(), RelationType.ZERO), (), ProofRule.GIVEN)
    eq = ProofStep(Relation(a, b, RelationType.EQUALITY), (), ProofRule.INFERENCE,
                   inference_rule=InferenceRule('already verified equality'))
    transfer = ProofStep(Relation(a, Zero(), RelationType.ZERO), (zero, eq), ProofRule.INFERENCE,
                         inference_rule=zero_equality_implies_zero_inference_rule())
    root = ProofStep('root', (transfer,), ProofRule.INFERENCE, inference_rule=InferenceRule('root'))
    model = ProofNarrativeModel(steps=(zero, eq, transfer, root), citations=(),
                                step_citation_numbers=((1,), (), (), ()), root_index=None,
                                root_indices=(3,), status=ProofSearchStatus.COMPLETE)
    # A direct source premise must remain separate rather than disappear into
    # a chain. Use an already-derived zero for the positive test below.
    derived = replace(zero, rule=ProofRule.INFERENCE, inference_rule=InferenceRule('known zero'))
    transfer = replace(transfer, premises=(derived, eq))
    root = replace(root, premises=(transfer,))
    model = replace(model, steps=(derived, eq, transfer, root), step_citation_numbers=((), (), (), ()))
    body = {j: SimpleNamespace(statement_latex=s) for j, s in enumerate(('b = 0', 'a = b', 'a = 0'))}
    return model, body


def test_exclusive_zero_transfer_chain_and_protection():
    model, body = fixture()
    assert project_zero_transfer_chains(model, range(4), body) == (frozenset({1}), {2: '$a = b = 0$.'})
    assert project_zero_transfer_chains(replace(model, root_indices=(1, 3)), range(4), body) == (frozenset(), {})
    assert project_zero_transfer_chains(replace(model, root_indices=(2, 3)), range(4), body) == (frozenset(), {})
    assert project_zero_transfer_chains(replace(model, step_citation_numbers=((), (1,), (), ())), range(4), body) == (frozenset(), {})
    consumer = replace(model.steps[3], premises=(model.steps[2], model.steps[1]))
    assert project_zero_transfer_chains(replace(model, steps=model.steps[:3] + (consumer,)), range(4), body) == (frozenset(), {})
    misleading = dict(body)
    misleading[1] = SimpleNamespace(statement_latex='a = c')
    assert project_zero_transfer_chains(model, range(4), misleading) == (frozenset(), {})
    # Same displayed text does not justify a different typed middle term.
    a = model.steps[1].conclusion.lhs
    c = HomotopyElement('c', 3, 4, 3)
    wrong_eq = replace(model.steps[1], conclusion=Relation(a, c, RelationType.EQUALITY))
    wrong_transfer = replace(model.steps[2], premises=(model.steps[0], wrong_eq))
    wrong_root = replace(model.steps[3], premises=(wrong_transfer,))
    wrong_model = replace(model, steps=(model.steps[0], wrong_eq, wrong_transfer, wrong_root))
    assert project_zero_transfer_chains(wrong_model, range(4), body) == (frozenset(), {})
    # A structurally shared equality still has a consumer even if it appears
    # through a different original object.
    eq_copy = replace(model.steps[1])
    other = ProofStep('other root', (eq_copy,), ProofRule.INFERENCE, inference_rule=InferenceRule('other root'))
    shared = replace(model, steps=model.steps + (eq_copy, other),
                     step_citation_numbers=model.step_citation_numbers + ((), ()), root_indices=(3, 5))
    assert project_zero_transfer_chains(shared, (0, 1, 2, 3, 5), body) == (frozenset(), {})
    assert project_zero_reason(model.steps[2]) is None


def test_live_chain_and_reasons():
    from phase168_r3_4_link_bridge import build_linked_proof_narrative_model
    from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
    from phase168_r3_12_body_binding import build_narrative_body_lines
    from phase168_r3_29_order_projection import project_narrative_order, project_scoped_step_representatives
    from phase182_lemma52_closure import build_lemma52_closure_bridge, lemma52_closure_scope, reconstruct_lemma52_closure
    from statement_proof_scope import verify_statement_proof
    from tests.test_phase183_r5b3b_compound_zero_chains import BEFORE, AFTER
    bridge = build_lemma52_closure_bridge()
    scope = lemma52_closure_scope()
    result = reconstruct_lemma52_closure(bridge, scope=scope)
    assert verify_statement_proof(result, bridge, scope=scope) == (204, 16)
    model = build_linked_proof_narrative_model(result, bridge)
    reps = project_scoped_step_representatives(model)
    order = tuple(dict.fromkeys(reps[e.step_index] for e in project_narrative_order(model)))
    lines = {line.step_index: line for line in build_narrative_body_lines(result, model)}
    hidden, chains = project_zero_transfer_chains(model, order, lines)
    assert hidden and len(hidden) == len(chains)
    assert not hidden.intersection(model.root_indices + model.hypothesis_indices)
    assert all(not model.step_citation_numbers[i] for i in hidden)
    body = render_model_backed_narrative_markdown(result, model).split('\n証明\n', 1)[1]
    # The legacy projector still generates the two original chains. The final
    # presentation now includes their typed equations in one longer chain.
    from tests.test_phase183_r6b2_direct_consequence_narrative import EXPECTED, LEMMA
    plain_before, plain_after, keys, _ = EXPECTED[LEMMA][0]
    assert keys == (15, 16)
    assert plain_before[0].endswith(chains[15])
    from tests.test_phase183_r6b6_hopf_narrative import EXPECTED as R6B6, expected_r6b6_previous_body
    from tests.test_phase183_r6b7_bracket_narrative import EXPECTED as R6B7, expected_r6b7_previous_body
    from tests.test_phase183_r6b10a_bracket_alias import expected_r6b10a_previous_body
    from tests.test_phase183_r6b10b_representative_alias import expected_r6b10b_previous_body, expected_r6b10b_sentence
    from tests.test_phase183_r6b11a_representative_conclusion_reason import expected_r6b11a_previous_body
    from tests.test_phase183_r6b11b_hopf_conclusion_reason import expected_r6b11b_previous_body
    from tests.test_phase183_r6b11c_projected_coset_reason import expected_r6b11c_previous_body
    from tests.test_phase183_r6b11d_exactness_conclusion_narrative import expected_r6b11d_previous_body
    from tests.test_phase183_r6b12a_low_dimensional_case_narrative import expected_r6b12a_previous_body
    r6b7_body = expected_r6b10a_previous_body(expected_r6b10b_previous_body(expected_r6b11a_previous_body(expected_r6b11b_previous_body(expected_r6b11c_previous_body(expected_r6b11d_previous_body(expected_r6b12a_previous_body(body)))))))
    previous_body = expected_r6b6_previous_body(expected_r6b7_previous_body(r6b7_body))
    assert {i for i, sentence in chains.items() if sentence not in previous_body} == {15, 142, 144}
    assert previous_body.splitlines().count(plain_after) == 1
    assert R6B6[1][0][-1] == plain_after and R6B6[1][2][-2:] == keys
    assert body.splitlines().count(R6B6[1][1]) == 1
    assert plain_after not in body.splitlines()
    assert set(plain_after.split("$")[1::2]) <= set(R6B6[1][1].split("$")[1::2])
    for index, sentence in chains.items():
        if index not in {15, 142, 144} and sentence not in r6b7_body:
            matched = [edit for edit in (*R6B6, *R6B7) if index in edit[2]]
            assert len(matched) == 1
            assert any(sentence in row for row in matched[0][0])
            assert sentence.split("$")[1] in matched[0][1]
    assert chains[142] == BEFORE[1] and chains[144] == BEFORE[2]
    from tests.test_phase183_r6b5_primary_membership_narrative import EXPECTED as R6B5
    assert R6B5[0][0][1] == AFTER and R6B5[0][2] == (120, 139, 140, 142, 144)
    assert body.splitlines().count(expected_r6b10b_sentence(R6B5[0][1])) == 1
    assert AFTER not in body.splitlines()
    assert R6B5[0][1].split("$")[-2] == AFTER.split("$")[-2]
    assert any(r'E2\eta_{3} = 2\eta_{4} = 0' in sentence for sentence in chains.values())
    assert '単射性より, ' in body and '完全性より, ' in body
    from tests.test_phase183_r5b3c_root_equality_chains import assert_root_display
    for i in model.root_indices:
        assert_root_display(body, i, lines[i].statement_latex)
    assert '$i>3$ のとき' in body and r'$1\le i\le3$ のとき' in body
    assert 'いずれの場合も' in body
    assert r'任意の $γ\in \pi_{i + 2}(S^{4})$ に対し' in body
    assert r'任意の $δ\in \pi_{i + 1}(S^{3})$ に対し' in body
    assert '二つの不定性部分群はいずれも零' in body
