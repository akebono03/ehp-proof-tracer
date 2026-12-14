"""Synthetic renderer provenance controls; no mathematical claims certified here."""
from dataclasses import replace

import pytest

from homotopy_groups import TodaPrimaryGroup, TodaPrimaryGroupZeroStatement
from phase165_r52_partial_proof import (
    ProofSearchStatus, make_partial_proof_result, normalize_proof_result,
)
from phase168_r3_3_proof_narrative_model import (
    NarrativeCitation, build_proof_narrative_model,
)
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from proof import InferenceRule, LiteratureReference, ProofRule, ProofStep


@pytest.mark.parametrize('native', (False, True))
def test_typed_renderer_cites_direct_given_not_unique_indirect_ancestor(native, monkeypatch):
    import phase168_r3_27_typed_statement_projection as projection

    def zero(m, n):
        return TodaPrimaryGroupZeroStatement(TodaPrimaryGroup(m, n))

    given = ProofStep(zero(3, 2), (), ProofRule.GIVEN)
    direct = ProofStep(zero(4, 2), (given,), ProofRule.INFERENCE,
                       inference_rule=InferenceRule('fixture direct'))
    indirect = ProofStep(zero(5, 3), (direct,), ProofRule.INFERENCE,
                         inference_rule=InferenceRule('fixture indirect'))
    root = ProofStep(zero(4, 3), (direct, indirect), ProofRule.INFERENCE,
                     inference_rule=InferenceRule('fixture root'))
    result = make_partial_proof_result(
        n=3, k=1, status=ProofSearchStatus.COMPLETE,
        proven_steps=(given, direct, indirect, root), conclusion=root.conclusion,
    )
    if native:
        result = normalize_proof_result(result)
    model = replace(
        build_proof_narrative_model(result),
        citations=(NarrativeCitation(1, LiteratureReference('fixture source'), (0,)),),
        step_citation_numbers=((1,), (), (), ()),
    )
    original = projection.typed_sentence

    def sentence(statement, step):
        if step is direct:
            return 'fixture-direct.'
        if step is indirect:
            return 'fixture-indirect.'
        return original(statement, step)

    monkeypatch.setattr(projection, 'typed_sentence', sentence)
    prose = render_model_backed_narrative_markdown(result, model)
    assert '[R1]より, fixture-direct.' in prose
    assert 'fixture-indirect.' in prose.splitlines()
    assert '[R1]より, fixture-indirect.' not in prose
    assert model.step_citation_numbers == ((1,), (), (), ())


def test_compact_reason_keeps_direct_eligibility_without_ancestor_fallback():
    from types import SimpleNamespace
    from phase169_r3k_narrative_projection import project_compact_reason_citation_numbers

    first = ProofStep('first', (), ProofRule.GIVEN)
    second = ProofStep('second', (), ProofRule.GIVEN)
    direct = ProofStep('direct', (first,), ProofRule.INFERENCE,
                       inference_rule=InferenceRule('fixture direct'))
    indirect = ProofStep('indirect', (direct,), ProofRule.INFERENCE,
                         inference_rule=InferenceRule('fixture indirect'))
    mixed = ProofStep('mixed', (second, direct), ProofRule.INFERENCE,
                      inference_rule=InferenceRule('fixture mixed'))
    model = SimpleNamespace(steps=(first, second, direct, indirect, mixed),
                            step_citation_numbers=((1,), (2,), (), (), ()),
                            citations=(NarrativeCitation(1, LiteratureReference('first'), (0,)),
                                       NarrativeCitation(2, LiteratureReference('second'), (1,))))
    assert project_compact_reason_citation_numbers(model, direct) == (1,)
    assert project_compact_reason_citation_numbers(model, indirect) == ()
    assert project_compact_reason_citation_numbers(model, mixed) == ()
    assert project_compact_reason_citation_numbers(model, replace(direct, premises=(replace(first),))) == ()
    assert project_compact_reason_citation_numbers(model, first) == ()


def test_completed_routes_share_reason_and_direct_evidence_sites(monkeypatch):
    import sys
    import phase169_r3k_narrative_projection as citation_projection
    import phase176_r3r55_equality_display_isolated.projection as reason_projection
    from web_group_proof import build_standard_web_group_proof_view
    from web_statement_proof import LEMMA52, build_standard_web_statement_proof_view

    calls = []
    original_direct = citation_projection.direct_premise_citation_numbers
    specialization_steps = set()
    original_specialization = citation_projection.project_specialization_citation_evidence
    original_reason = reason_projection.project_zero_reason

    def direct(*args, **kwargs):
        frame = sys._getframe(1)
        if frame.f_code is render_model_backed_narrative_markdown.__code__ and not kwargs.get('given_type'):
            calls.append(('direct', frame.f_lineno))
        return original_direct(*args, **kwargs)

    def specialization(*args, **kwargs):
        frame = sys._getframe(1)
        if frame.f_code is render_model_backed_narrative_markdown.__code__:
            step_id = id(args[1])
            assert step_id not in specialization_steps
            specialization_steps.add(step_id)
            calls.append(('specialization', frame.f_lineno))
        return original_specialization(*args, **kwargs)

    def reason(step):
        frame = sys._getframe(1)
        if frame.f_code is render_model_backed_narrative_markdown.__code__:
            calls.append(('reason', frame.f_lineno))
        return original_reason(step)

    monkeypatch.setattr(citation_projection, 'direct_premise_citation_numbers', direct)
    monkeypatch.setattr(citation_projection, 'project_specialization_citation_evidence', specialization)
    monkeypatch.setattr(reason_projection, 'project_zero_reason', reason)
    group = build_standard_web_group_proof_view(n=3, k=3)
    assert group.key == 'generic-complete-proof' and group.rendered_lines
    group_sites = set(calls)
    calls.clear()
    specialization_steps.clear()
    statement = build_standard_web_statement_proof_view(LEMMA52)
    assert statement.rendered_lines and len(statement.trace) == 95
    assert {kind for kind, _ in group_sites} == {'direct', 'specialization', 'reason'}
    assert len(group_sites) == 3
    assert set(calls) == group_sites


def test_completed_routes_share_guarded_postprocessing_sites(monkeypatch):
    import sys
    from importlib import import_module
    from web_group_proof import build_standard_web_group_proof_view
    from web_statement_proof import LEMMA52, build_standard_web_statement_proof_view

    entries = (
        ('phase179_r29_common_direct_sum_renderer.projection', 'project_owned_cited_direct_sum'),
        ('phase179_r18_common_finite_order_renderer.projection', 'project_owned_finite_order_chains'),
        ('phase176_r3r56_cited_source_display_isolated.projection', 'project_owned_cited_bindings'),
        ('phase171_r20r13_eta_sentence_layout.projection', 'format_complete_proof_sentences'),
    )
    calls = []

    def record(name, original):
        def run(*args, **kwargs):
            frame = sys._getframe(1)
            if frame.f_code is render_model_backed_narrative_markdown.__code__:
                calls.append((name, frame.f_lineno))
            return original(*args, **kwargs)
        return run

    for module_name, name in entries:
        module = import_module(module_name)
        monkeypatch.setattr(module, name, record(name, getattr(module, name)))
    zero_elision = import_module('phase178_r12r2_zero_composition_elision.projection')

    def forbidden(*args, **kwargs):
        raise AssertionError('historical zero elision is still called by production')

    monkeypatch.setattr(zero_elision, 'project_zero_composition_elision', forbidden)
    composite = import_module('phase178_r17r3_common_renderer.projection')
    monkeypatch.setattr(composite, 'project_composite_suspension_lines', forbidden)
    old_composition = import_module('phase177_r17r6r1_suspension_composition_display.projection')
    monkeypatch.setattr(old_composition, 'project_suspension_composition_display', forbidden)
    monkeypatch.setattr(composite, 'project_typed_suspension_iso_lines', forbidden)
    monkeypatch.setattr(composite, 'project_finite_quotient_order', forbidden)
    zero_formula = import_module('phase178_r12r1_suspension_composition_display.projection')
    monkeypatch.setattr(zero_formula, 'project_zero_suspension_composition', forbidden)
    zero_reason = import_module('phase179_r6r1_common_renderer_refinement.projection')
    monkeypatch.setattr(zero_reason, 'project_zero_reason_lines', forbidden)
    direct_sum = import_module('phase179_r29_common_direct_sum_renderer.projection')
    nonzero = import_module('phase179_r18r2_concise_nonzero_renderer.projection')
    monkeypatch.setattr(nonzero, 'project_concise_nonzero_chain', forbidden)
    full_order = import_module('phase179_r25_concise_full_order_renderer.projection')
    monkeypatch.setattr(full_order, 'project_concise_full_order_chain', forbidden)
    monkeypatch.setattr(direct_sum, 'project_cited_direct_sum', forbidden)
    cited = import_module('phase176_r3r56_cited_source_display_isolated.projection')
    monkeypatch.setattr(cited, 'project_cited_index_two_locator', forbidden)
    monkeypatch.setattr(cited, 'project_cited_premise_bindings', forbidden)
    monkeypatch.setattr(cited, 'project_owned_cited_index_two_locator', forbidden)
    monkeypatch.setattr(cited, 'project_cited_sources', forbidden)
    group = build_standard_web_group_proof_view(n=3, k=3)
    assert group.key == 'generic-complete-proof' and group.rendered_lines
    group_calls = tuple(calls)
    assert tuple(name for name, _ in group_calls) == tuple(name for _, name in entries)
    calls.clear()
    statement = build_standard_web_statement_proof_view(LEMMA52)
    assert statement.rendered_lines and len(statement.trace) == 95
    assert tuple(calls) == group_calls


def test_zero_composition_projections_fail_closed_on_invalid_graphs():
    from phase165_r52_partial_proof import ProofSearchStatus
    from phase168_r3_3_proof_narrative_model import ProofNarrativeModel
    from phase178_r12r1_suspension_composition_display.projection import project_zero_suspension_composition
    from phase178_r12r2_zero_composition_elision.projection import project_zero_composition_elision

    leaf = ProofStep('leaf', (), ProofRule.GIVEN)
    root = ProofStep('root', (leaf,), ProofRule.INFERENCE)
    model = ProofNarrativeModel((leaf, root), (), ((), ()), 1, ProofSearchStatus.COMPLETE)
    invalid = (
        replace(model, status=ProofSearchStatus.PARTIAL),
        replace(model, root_index=None, root_indices=(0, 1)),
        replace(model, root_index=99),
        replace(model, steps=(leaf, replace(root, premises=(replace(leaf),)))),
        replace(model, steps=(root, leaf), root_index=0),
        replace(model, steps=(leaf, leaf), root_index=1),
        replace(model, step_citation_numbers=((),)),
    )
    before = ['reference', '証明', 'old.', '', '□']
    normalized = ['reference', '証明', 'new.', '', '□']
    for candidate in invalid:
        assert project_zero_suspension_composition(before, candidate) == before
        assert project_zero_composition_elision(before, normalized, candidate) == (normalized, {})


def test_compound_formatter_layout_and_graph_guards():
    from phase165_r52_partial_proof import ProofSearchStatus
    from phase168_r3_3_proof_narrative_model import ProofNarrativeModel
    from phase171_r20r13_eta_sentence_layout.projection import (
        format_complete_proof_sentences, project_cited_double_image,
    )
    from phase176_r3r59r3_definitional_suspension_elision_isolated.projection import (
        project_definitional_suspension_elision,
    )

    leaf = ProofStep('leaf', (), ProofRule.GIVEN)
    root = ProofStep('root', (leaf,), ProofRule.INFERENCE)
    model = ProofNarrativeModel((leaf, root), (), ((), ()), 1, ProofSearchStatus.COMPLETE)
    forest = replace(model, root_index=None, root_indices=(0, 1))
    lines = ['reference. unchanged.', '証明', 'first. second.', '', '□']
    expected = ['reference. unchanged.', '証明', 'first.', '', 'second.', '', '□']
    assert format_complete_proof_sentences(lines, forest) == expected
    for incomplete in (replace(forest, status=ProofSearchStatus.PARTIAL),
                       replace(forest, open_goals=('pending',))):
        assert format_complete_proof_sentences(lines, incomplete) == lines
    markdown = '\n'.join(lines)
    for invalid in (forest, replace(model, status=ProofSearchStatus.PARTIAL),
                    replace(model, root_index=99),
                    replace(model, steps=(leaf, replace(root, premises=(replace(leaf),)))),
                    replace(model, steps=(root, leaf), root_index=0),
                    replace(model, steps=(leaf, leaf)),
                    replace(model, step_citation_numbers=((),))):
        assert project_cited_double_image(lines, invalid) == lines
        assert project_definitional_suspension_elision(markdown, invalid) == (markdown, {})
