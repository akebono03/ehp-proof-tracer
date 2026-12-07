"""Common projection of an already-bound typed statement; no new proof facts."""
from dataclasses import replace

import pytest

from homotopy_groups import TodaPrimaryGroup, TodaSuspensionMap, TodaEHPExactnessWindow
from map_facts import EHP_H_MAP, EHP_DELTA_MAP
from phase165_r14_r6_generic_iso import MapInjective
from phase169_r3k_narrative_projection import project_bound_step_sentence
from phase171_r2j_r4_r6_middle_cardinality.source import FiniteGroupCardinality
from phase179_r18_common_finite_order_renderer.projection import finite_statement_latex
from proof import InferenceRule, ProofRule, ProofStep
from toda_rules import TodaProp42ExactnessStatement


@pytest.mark.parametrize('typed_arrow', (False, True))
@pytest.mark.parametrize('suffix', (r' \text{ is exact}', r'\quad\text{ is exact}'))
def test_exactness_uses_the_bound_formula_in_both_notation_policies(typed_arrow, suffix):
    window = TodaEHPExactnessWindow(TodaPrimaryGroup(6, 3), TodaPrimaryGroup(6, 5),
                                   TodaPrimaryGroup(4, 2), EHP_H_MAP, EHP_DELTA_MAP)
    step = ProofStep(TodaProp42ExactnessStatement(window), (), ProofRule.GIVEN)
    latex = r'\pi_{6}^{3}\xrightarrow{H}\pi_{6}^{5}\xrightarrow{\Delta}\pi_{4}^{2}'
    assert project_bound_step_sentence(step, latex + suffix, typed_arrow=typed_arrow) == '$' + latex + '$ は完全.'
    assert project_bound_step_sentence(replace(step, conclusion='not an exact window'),
                                       latex + suffix, typed_arrow=typed_arrow) is None


@pytest.mark.parametrize('typed_arrow', (False, True))
def test_finite_order_requires_the_same_bound_formula(typed_arrow):
    statement = FiniteGroupCardinality(TodaPrimaryGroup(6, 3), 4)
    step = ProofStep(statement, (), ProofRule.GIVEN)
    latex = finite_statement_latex(statement)
    assert latex is not None
    assert project_bound_step_sentence(step, latex, typed_arrow=typed_arrow) == '$' + latex + '$.'
    assert project_bound_step_sentence(step, latex.replace('=4', '=8'), typed_arrow=typed_arrow) is None
    assert project_bound_step_sentence(replace(step, conclusion='untyped'), latex,
                                       typed_arrow=typed_arrow) is None


def test_map_property_keeps_the_existing_notation_contract():
    mapping = MapInjective(TodaSuspensionMap(TodaPrimaryGroup(4, 3), TodaPrimaryGroup(5, 4)))
    premise = ProofStep('display fixture', (), ProofRule.GIVEN)
    step = ProofStep(mapping, (premise,), ProofRule.INFERENCE, inference_rule=InferenceRule('fixture'))
    ordinary = r'E:\pi_{4}(S^{3})\hookrightarrow \pi_{5}(S^{4})'
    assert project_bound_step_sentence(step, ordinary, typed_arrow=True) == (
        r'$E:\pi_{4}(S^{3})\to \pi_{5}(S^{4})$ は単射.'
    )
    assert project_bound_step_sentence(step, ordinary) is None
    assert project_bound_step_sentence(replace(step, rule=ProofRule.GIVEN), ordinary,
                                       typed_arrow=True) is None
    suffix = r'E:\pi_{4}^{3}\to\pi_{5}^{4}\text{ is injective}'
    for policy in (False, True):
        assert project_bound_step_sentence(step, suffix, typed_arrow=policy) == (
            r'$E:\pi_{4}^{3}\to\pi_{5}^{4}$ は単射.'
        )


@pytest.mark.parametrize('typed_arrow', (False, True))
def test_unknown_conditional_or_quantified_formula_is_not_rewritten(typed_arrow):
    statement = FiniteGroupCardinality(TodaPrimaryGroup(6, 3), 4)
    step = ProofStep(statement, (), ProofRule.GIVEN)
    latex = finite_statement_latex(statement)
    for formula in (None, '', r'i>3\Longrightarrow ' + latex, r'\forall i: ' + latex):
        assert project_bound_step_sentence(step, formula, typed_arrow=typed_arrow) is None


def test_renderer_routes_existing_bound_steps_to_the_common_projection(monkeypatch):
    import phase169_r3k_narrative_projection as projection
    from web_statement_proof import LEMMA52, build_standard_web_statement_proof_view
    from web_group_proof import build_standard_web_group_proof_view
    real = projection.project_bound_step_sentence
    calls = []

    def record(step, latex, *, typed_arrow=False):
        calls.append((step, latex, typed_arrow))
        return real(step, latex, typed_arrow=typed_arrow)

    monkeypatch.setattr(projection, 'project_bound_step_sentence', record)
    group = build_standard_web_group_proof_view(n=3, k=3)
    assert group.key == 'generic-complete-proof' and group.rendered_lines
    assert calls and all(not mode for _, _, mode in calls)
    calls.clear()
    statement = build_standard_web_statement_proof_view(LEMMA52)
    assert len(statement.trace) == 95 and statement.rendered_lines
    assert calls and all(mode for _, _, mode in calls)
    assert any(isinstance(step.conclusion, TodaProp42ExactnessStatement)
               for step, _, _ in calls)
