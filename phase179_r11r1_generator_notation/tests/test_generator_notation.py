"""Display fixtures only; the separate audit checks the real accepted proof."""
from dataclasses import replace

import pytest

from expression import GeneratorSymbol, HomotopyElement
from homotopy_groups import TodaPrimaryGroup, TodaSuspensionMap
from phase165_r12_r2_quotient_rules import KernelMultipleStatement
from phase165_r12_r34_r2_semantic_narrative import semantic_completed_lines
from phase168_r3_27_typed_statement_projection import typed_sentence
from phase176_r3r47_finite_cyclic_kernel_frontier.tests.test_frontier import kernel_fixture
from phase176_r3r58_finite_cyclic_lift_display_isolated.projection import project_finite_cyclic_lift
from phase176_r3r58_finite_cyclic_lift_display_isolated.tests.test_projection import verified
from phase179_r11r1_generator_notation.apply import PATCHES, ROOT, historical_source, updated_source
from proof import ProofRule, ProofStep
from toda_conclusion_latex_renderer import render_generated_subgroup_latex, render_repository_conclusion_latex
from web_group_proof_common import _group_proof_statement_latex


@pytest.mark.parametrize('q,n,m', [(6,2,4), (9,5,2), (13,6,8)])
def test_kernel_common_narrative_trace_and_reference_fallback(q, n, m):
    goal, _, _ = kernel_fixture(q, n, m)
    step = ProofStep(goal, (), ProofRule.INFERENCE)
    direct = render_repository_conclusion_latex(goal)
    assert direct == rf'\ker(\Delta:\pi_{{{q+2}}}^{{{2*n+1}}}\to \pi_{{{q}}}^{{{n}}})=\{{{m}\nu_{{{2*n+1}}}\}}'
    assert typed_sentence(goal, step) == '$' + direct + '$.'
    assert typed_sentence(goal, None) == '$' + direct + '$.'
    assert _group_proof_statement_latex(goal) == (direct, None)
    assert r'\mathbb{Z}' not in direct
    with pytest.raises(TypeError):
        render_repository_conclusion_latex(replace(goal, domain=TodaPrimaryGroup(7, 5)))
    assert goal.multiple == m


def test_generated_subgroup_formatter_does_not_rewrite_inner_symbols():
    inner = r'\{\eta,\nu,\eta\}'
    assert render_generated_subgroup_latex(r'4\nu_{9}') == r'\{4\nu_{9}\}'
    assert render_generated_subgroup_latex(inner) == r'\{' + inner + r'\}'


def test_legacy_completed_kernel_uses_shared_generator_notation():
    domain = TodaPrimaryGroup(8, 4)
    generator = HomotopyElement('a', 4, 8, 4, GeneratorSymbol('ν', 4))
    goal = KernelMultipleStatement(TodaSuspensionMap(domain, TodaPrimaryGroup(9, 5)), domain, generator, 2)
    step = ProofStep(goal, (), ProofRule.INFERENCE)
    lines = semantic_completed_lines((step,), None, domain, str, lambda s: None, lambda s: ())
    assert len(lines) == 2
    assert r'\ker E=\{2ν_{4}\}' in lines[0]
    assert r'\langle' not in lines[0]


def test_historical_kernel_classifier_preserves_original_categories():
    from phase176_r3r53_common_kernel_renderer.audit import kernel_style
    from phase179_r11r1_generator_notation.historical_compat import historical_kernel_style

    def classify(value):
        return historical_kernel_style(value, kernel_style)

    assert classify(r'\ker(H)=\langle 2a\rangle') == 'subgroup'
    assert classify(r'\ker(H)=\{2a\}') == 'subgroup'
    assert classify(r'$\ker(H)=\{2a\}$.') == 'subgroup'
    assert classify(r'\operatorname{Im} H=\ker\Delta=\{4a\}') == 'subgroup'
    assert classify(r'\ker(H)=\mathbb{Z}\{2a\}') == 'integer_braces'
    assert classify(r'\ker(H)=\{\}') == 'other'
    assert classify(r'\ker(H)=\{2a') == 'other'
    assert classify(r'\ker(H)=0') == 'other'
    assert classify(r'\pi_8^3=\mathbb{Z}/2\{a\}') == 'not_kernel'
    assert classify(None) == 'not_kernel'


def test_r59_historical_stage_accepts_restored_r58_test_file():
    from phase176_r3r59r4_public_definitional_suspension_elision import apply as r59
    from phase179_r11r1_generator_notation.recover import OBSOLETE
    from phase179_r11r1_generator_notation.apply import reviewed_sources

    path = OBSOLETE['path']
    current = (ROOT / path).read_bytes()
    before, after = reviewed_sources(path, current, spec=OBSOLETE['spec'])
    assert current == before and current != after
    with r59.previous_stage():
        assert (ROOT / path).read_bytes() == r59.previous_source(path, current)
    assert (ROOT / path).read_bytes() == current


def test_finite_cyclic_lift_image_uses_braces_on_real_historical_model(verified):
    from phase176_r3r53_common_kernel_renderer.audit import kernel_style
    _, (_, model, markdown), _ = verified
    assert kernel_style(r'\ker H=\{a\}') == 'other'
    projected, plan = project_finite_cyclic_lift(markdown, model)
    assert plan['subgroup_order'] == 2
    assert plan['kernel_multiple'] == 4
    reason = plan['added_sentences'][0]
    assert r'\operatorname{Im} H=\ker\Delta=\{4' in reason
    assert r'\}$.' in reason
    assert r'\langle' not in reason and r'\rangle' not in reason
    assert projected.count(reason) == 1
    assert project_finite_cyclic_lift(projected, model) == (projected, {})


@pytest.mark.parametrize('path', tuple(PATCHES))
def test_reviewed_patch_inverse_idempotent_and_fail_closed(path):
    raw = (ROOT / path).read_bytes()
    prior = historical_source(path, raw)
    assert prior != raw
    assert updated_source(path, raw) == raw
    assert updated_source(path, prior) == raw
    for eol in (b'\n', b'\r\n'):
        old = prior.replace(b'\r\n', b'\n').replace(b'\n', eol)
        new = raw.replace(b'\r\n', b'\n').replace(b'\n', eol)
        assert updated_source(path, old) == new
        assert historical_source(path, new) == old
    with pytest.raises(ValueError):
        updated_source(path, raw + b'\n# unreviewed\n')
