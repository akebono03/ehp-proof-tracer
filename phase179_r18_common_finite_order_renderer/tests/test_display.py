"""Exercise common statement display and the actual trusted public Model."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase168_r3_27_typed_statement_projection import typed_sentence
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase171_r2j_r4_r6_middle_cardinality.source import FiniteGroupCardinality
from phase171_r2j_r4_r7_nonzero_nu_order.source import FiniteElementOrder, NonZeroGroupElement
from phase179_r14_cited_short_exact_cardinality_isolated.rule import RULE_NAME as CARD_RULE
from phase179_r16_cited_short_exact_nonzero_isolated.rule import IMAGE_RULE, DOUBLE_RULE
from phase179_r16_cited_short_exact_nonzero_isolated.tests.test_rule import case, public, replay
from phase179_r17_cited_short_exact_nonzero_public.historical import without_r16_public_connection
from phase179_r17_cited_short_exact_nonzero_public.tests.test_public import (
    capture_public_result, verify_completed_ancestry, ORDER_RULE,
)
from phase179_r18_common_finite_order_renderer.projection import (
    finite_statement_latex, finite_statement_sentence, finite_element_tex,
    legacy_summary_covered_ids, replayable_inference, short_exact_latex,
)
from proof import ProofRule, ProofStep
from web_group_proof_common import _group_proof_statement_latex


def capture_model(n, k):
    """Capture the exact result/Model/View used by the canonical public path."""
    import phase165_r52_r3_web_adapter as adapter

    captures = []
    real = adapter.build_partial_web_group_proof_view

    def record(result, **kwargs):
        view = real(result, **kwargs)
        captures.append((result, kwargs.get('narrative_model'), view))
        return view

    with patch.object(adapter, 'build_partial_web_group_proof_view', record):
        row, context, result = capture_public_result(n, k)
    assert len(captures) == 1
    view_result, model, view = captures[0]
    assert model is not None
    # The public entry can replace the result to mark its structure known.
    # Its accepted ProofSteps must still be precisely the search's objects.
    assert (view_result.target, view_result.conclusion, view_result.status, view_result.open_goals) == (
        result.target, result.conclusion, result.status, result.open_goals)
    assert len(view_result.proven_steps) == len(result.proven_steps)
    assert all(a is b for a,b in zip(view_result.proven_steps, result.proven_steps))
    return row, context, view_result, model, view


def citation_identity(model):
    return tuple((citation.number, citation.reference.locator, citation.reference.label,
                  citation.step_indices, citation.assertion_ids, citation.reference_ids)
                 for citation in model.citations)


def math_values(lines):
    return tuple(segment.value for line in lines for segment in line.segments
                 if segment.kind in ('inline_math', 'display_math'))


def proof_regions(view):
    index = next(i for i, line in enumerate(view.rendered_lines) if line.kind == 'separator')
    return view.rendered_lines[:index], view.rendered_lines[index+1:]


@pytest.fixture(scope='module')
def completed():
    return capture_model(6, 7)


def test_common_types_and_exact_reason_guards(case):
    active, target, prior, seq, eq, double, image, injection = case
    options, steps = replay(case)
    card = FiniteGroupCardinality(target.lhs, target.rhs.order)
    order = FiniteElementOrder(target.lhs, target.rhs.generator, target.rhs.order)
    for statement in (seq.conclusion, card, order, double, image):
        latex = finite_statement_latex(statement)
        assert latex and _group_proof_statement_latex(statement) == (latex, None)
        assert latex in typed_sentence(statement, None)
    assert short_exact_latex(replace(seq.conclusion, injection=seq.conclusion.projection)) is None
    assert finite_statement_latex(replace(card, order=True)) is None
    assert finite_statement_latex(replace(order, order=0)) is None
    assert finite_statement_latex(replace(double, element=object())) is None
    assert finite_statement_latex(object()) is None
    for step in steps[1:]:
        statement = step.conclusion
        plain = '$'+finite_statement_latex(statement)+'$.'
        assert replayable_inference(statement, step)
        assert finite_statement_sentence(statement, step) != plain
        for forged in (ProofStep(statement, (), ProofRule.INFERENCE),
                       replace(step, rule=ProofRule.GIVEN),
                       replace(step, premises=step.premises[:-1]),
                       replace(step, premises=(replace(step.premises[0], note='forged'),)+step.premises[1:])):
            assert finite_statement_sentence(statement, forged) == plain
    assert legacy_summary_covered_ids(None, None) == frozenset()


def test_actual_complete_web_math_and_citations(completed):
    row, context, result, model, view = completed
    counts = verify_completed_ancestry(row, context, result)
    assert counts['root_ancestry_count'] == 11
    assert counts['given_count'] == 4 and counts['inference_count'] == 7
    assert len(model.steps) == 11 and len(model.citations) == 4
    steps, citations, numbers = model.steps, model.citations, model.step_citation_numbers
    reference, body = proof_regions(view)
    ref_math, body_math = math_values(reference), math_values(body)

    def actual(name):
        step, = [s for s in steps if s.rule is ProofRule.INFERENCE and s.inference_rule.name == name]
        return step

    card, image, double, order = (actual(name) for name in (CARD_RULE, IMAGE_RULE, DOUBLE_RULE, ORDER_RULE))
    seq = card.premises[1]
    seq_tex = short_exact_latex(seq.conclusion)
    assert seq_tex in ref_math and seq_tex in body_math
    seq_index, = [i for i,s in enumerate(steps) if s is seq]
    number, = numbers[seq_index]
    cited = model.citations[number-1]
    assert cited.reference.locator == '(5.14)' and seq_index in cited.step_indices
    assert any(seq_tex in body for body in cited.statement_bodies)
    assert any(f'[R{number}]' in line.prefix for line in reference)
    expected = []
    for step in (card, image, double, order):
        sentence = finite_statement_sentence(step.conclusion, step)
        assert sentence is not None and sentence.count('$') == 2
        latex = sentence.split('$')[1]
        assert latex in body_math
        assert body_math.count(latex) == 1
        expected.append(latex)
    assert expected[0] == r'|\pi_{13}^{6}|=2\cdot2=4'
    assert expected[1] == r"E\sigma'''\neq0"
    assert expected[2] == r"2\sigma''=E\sigma'''\neq0"
    assert expected[3] == r"\operatorname{ord}(\sigma'')=4"
    positions = [body_math.index(latex) for latex in expected]
    assert positions == sorted(positions)
    root_latex, _ = _group_proof_statement_latex(result.conclusion)
    assert body_math[-1] == root_latex and positions[-1] < len(body_math)-1
    output = render_model_backed_narrative_markdown(result, model)
    assert output.rstrip().endswith('□')
    assert '数式表示未対応' not in output
    assert '短完全列より' in output
    assert f'よって, ${expected[3]}$.' in output
    assert any(' は単射なので, $'+expected[1]+'$.' in line for line in output.splitlines())
    assert '生成元は非零であり' not in output and '二倍元が非零なので' not in output
    assert (model.steps, model.citations, model.step_citation_numbers) == (steps, citations, numbers)
    assert all(a is b for a,b in zip(model.steps, steps))
    print('PHASE179_R18_SHORT_EXACT_REFERENCE_AND_BODY=VERIFIED')
    print('PHASE179_R18_CARDINALITY_NONZERO_ORDER_DISPLAY=VERIFIED')
    print(output)


def test_historical_partial_shows_math_without_claiming_pending_goals():
    from phase179_r24_finite_cyclic_full_order_public.historical import without_r24_public_connection

    with without_r24_public_connection(), without_r16_public_connection():
        row, context, result, model, view = capture_model(6, 7)
    assert row['status'] == 'partial' and row['open_goal_count'] == 5
    assert row['proven_step_count'] == 4 and not row['trust_verified']
    output = render_model_backed_narrative_markdown(result, model)
    observed, pending = output.split('## 未解決 Goal', 1)
    assert '部分証明・未完成' in observed
    assert r'|\pi_{13}^{6}|=2\cdot2=4' in observed
    card, = [step for step in model.steps if isinstance(step.conclusion, FiniteGroupCardinality)]
    assert card.rule is ProofRule.INFERENCE and replayable_inference(card.conclusion, card)
    sentence = finite_statement_sentence(card.conclusion, card)
    assert sentence is not None and sentence.startswith('短完全列より, ')
    assert '- 推論: '+sentence in observed
    assert r'|\pi_{13}^{6}|=2\cdot2=4' not in pending
    assert r"2\sigma''\neq0" not in observed
    for goal in result.open_goals:
        if isinstance(goal, (NonZeroGroupElement, FiniteElementOrder)):
            assert finite_statement_latex(goal) in pending
    assert '数式表示未対応' not in pending
    assert '未解決 Goal は証明済みの結論ではありません' in pending
    print('PHASE179_R18_PARTIAL_GOAL_MATH=VERIFIED')


def test_legacy_summary_covers_only_its_actual_ancestors():
    from types import SimpleNamespace
    from phase171_r2j_r4_r8_cyclic_structure.audit import build_cyclic_pi63_proof
    from phase171_r20r12_verified_cyclic_narrative.projection import verified_order_four_summary
    from phase171_r2j_r4_r5_short_exact_sequence.source import EHPShortExactSequence

    root, ancestors, report = build_cyclic_pi63_proof()
    assert report['pi63_cyclic_group_proven'] is True
    model = SimpleNamespace(steps=ancestors, root_index=next(i for i,s in enumerate(ancestors) if s is root))
    summary = verified_order_four_summary(model)
    assert summary is not None
    covered = legacy_summary_covered_ids(model, summary)
    assert len(covered) == 5 and id(root) not in covered
    nodes = [step for step in ancestors if id(step) in covered]
    assert len(nodes) == 5
    types = [type(step.conclusion) for step in nodes]
    assert types.count(EHPShortExactSequence) == types.count(FiniteGroupCardinality) == types.count(FiniteElementOrder) == 1
    assert types.count(NonZeroGroupElement) == 2
    extra = replace(nodes[0], note='other node')
    extended = SimpleNamespace(steps=ancestors+(extra,), root_index=model.root_index)
    assert legacy_summary_covered_ids(extended, summary) == covered
    assert id(extra) not in covered
