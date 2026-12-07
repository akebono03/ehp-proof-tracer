"""Bound and unbound prose use the same canonical finite and exactness projectors."""
from dataclasses import replace

import pytest

from homotopy_groups import TodaEHPExactnessWindow, TodaPrimaryGroup
from map_facts import EHP_H_MAP, EHP_DELTA_MAP
from phase169_r3k_narrative_projection import project_bound_step_sentence
from phase171_r2j_r4_r6_middle_cardinality.source import FiniteGroupCardinality
from phase179_r18_common_finite_order_renderer import projection as finite
from proof import ProofRule, ProofStep
from toda_rules import TodaProp42ExactnessStatement
from web_group_proof_common import _group_proof_statement_latex


@pytest.mark.parametrize('scoped', (False, True))
def test_actual_exactness_formatter_needs_no_renderer_fallback(scoped):
    window = TodaEHPExactnessWindow(TodaPrimaryGroup(6, 3), TodaPrimaryGroup(6, 5),
                                   TodaPrimaryGroup(4, 2), EHP_H_MAP, EHP_DELTA_MAP)
    claim = TodaProp42ExactnessStatement(window)
    step = ProofStep(claim, (), ProofRule.GIVEN)
    latex, fallback = _group_proof_statement_latex(claim, scoped=scoped)
    assert latex and fallback is None
    sentence = project_bound_step_sentence(step, latex, typed_arrow=scoped)
    assert sentence and sentence.endswith(' は完全.')
    assert project_bound_step_sentence(replace(step, conclusion='not exactness'), latex,
                                       typed_arrow=scoped) is None
    assert project_bound_step_sentence(step, r'\forall i: ' + latex, typed_arrow=scoped) is None
    assert project_bound_step_sentence(step, r'i>3\Longrightarrow ' + latex, typed_arrow=scoped) is None


def test_finite_bound_projection_formats_once_and_rejects_mismatched_math(monkeypatch):
    claim = FiniteGroupCardinality(TodaPrimaryGroup(6, 3), 4)
    step = ProofStep(claim, (), ProofRule.GIVEN)
    latex = finite.finite_statement_latex(claim)
    real = finite.finite_statement_latex
    calls = []

    def record(statement):
        calls.append(statement)
        return real(statement)

    monkeypatch.setattr(finite, 'finite_statement_latex', record)
    for arrow in (False, True):
        calls.clear()
        assert project_bound_step_sentence(step, latex, typed_arrow=arrow) == '$' + latex + '$.'
        assert calls == [claim]
    assert finite.finite_statement_sentence(claim, step) == '$' + latex + '$.'
    assert finite.finite_statement_sentence(claim, step, bound_latex=latex) == '$' + latex + '$.'
    assert finite.finite_statement_sentence(claim, step, bound_latex=latex.replace('=4', '=8')) is None
    assert finite.finite_statement_sentence(claim, step, bound_latex='') is None
    assert project_bound_step_sentence(step, latex.replace('=4', '=8')) is None
