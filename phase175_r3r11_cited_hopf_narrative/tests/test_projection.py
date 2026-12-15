"""End-to-end cited Proof Tree narration; no database-given group conclusions."""
from __future__ import annotations

from dataclasses import replace

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase165_r52_r9_shared_math import build_shared_typed_bridge
from phase165_r55_nk_only_goal import search_group_from_registered_goal
from phase166_r3t_goal_source_binding.goal_source import resolve_specialized_goal_citing_id
from phase168_r3_4_link_bridge import build_linked_proof_narrative_model
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase168_r3_41p13_trust_boundary import verify_proof_tree_for_narrative
from phase175_r3r11_cited_hopf_narrative.projection import (
    project_verified_source_and_hopf_summary,
)


@pytest.fixture(scope="module")
def pi73_verified():
    bridge = build_shared_typed_bridge()
    contexts = []
    result = search_group_from_registered_goal(
        n=3, k=4, bridge=bridge, context_sink=contexts.append,
    )
    assert result.status is ProofSearchStatus.COMPLETE
    assert not result.open_goals
    assert len(contexts) == 1
    cited = resolve_specialized_goal_citing_id(bridge, result.conclusion)
    verify_proof_tree_for_narrative(result, contexts[0], citing_assertion_id=cited)
    model = build_linked_proof_narrative_model(result, contexts[0])
    return result, model


def test_references_and_zero_composition_are_explicit(pi73_verified) -> None:
    result, model = pi73_verified
    content = render_model_backed_narrative_markdown(result, model)
    reference, body = content.split("\n証明\n", 1)
    assert "**[R2] Lemma 5.7.**" in reference
    assert r"$E(\eta_2\circ\nu')=0$." in reference
    assert "特に, " not in reference
    assert "**[R6] Proposition 2.2.**" in reference
    assert r"$H(\alpha\circ E\beta)=H(\alpha)\circ E\beta$." in reference
    assert "右合成公式: " not in reference
    assert r"[R2]より, $E(\eta_{2} \circ \nu')=0$." in body
    assert r"$E(\eta_{2}\nu')=0$." not in body
    assert len(model.citations) == 7


def test_hopf_chain_is_source_bound_and_compact(pi73_verified) -> None:
    result, model = pi73_verified
    before = tuple(id(step) for step in model.steps)
    content = render_model_backed_narrative_markdown(result, model)
    _, body = content.split("\n証明\n", 1)
    chain = (
        r"[R5], [R6], [R7]より, "
        r"$H(\nu' \circ \eta_{6})=H(\nu' \circ E\eta_{5})"
        r"=H(\nu') \circ E\eta_{5}=\eta_{5} \circ E\eta_{5}=\eta_{5}^{2}$."
    )
    assert body.count(chain) == 1, body
    assert r"[R5]より, $E(\eta_{5})=\eta_{6}$." not in body
    assert r"[R6]より, $H\left(\nu' \circ E\eta_{5}\right)" not in body
    assert r"[R7]より, $H(\nu')=\eta_{5}$." not in body
    assert "□" in body
    assert before == tuple(id(step) for step in model.steps)


def test_unscreened_or_incomplete_model_remains_unchanged(pi73_verified) -> None:
    _, model = pi73_verified
    lines = ["使用する結果", "", "証明", "", "元の数学的表示", "", "□"]
    assert project_verified_source_and_hopf_summary(
        lines, replace(model, status=ProofSearchStatus.PARTIAL),
    ) == lines
    assert project_verified_source_and_hopf_summary(
        lines, replace(model, citations=()),
    ) == lines
    assert project_verified_source_and_hopf_summary(
        lines, replace(model, root_index=None),
    ) == lines


def test_citation_identity_not_locator_text_controls_reference(pi73_verified) -> None:
    _, model = pi73_verified
    refs = tuple(replace(c, assertion_ids=()) if c.reference.locator == "Lemma 5.7"
                 else c for c in model.citations)
    lines = ["使用する結果", "", "**[R2] Lemma 5.7.**", "", "証明", "", "□"]
    changed = project_verified_source_and_hopf_summary(
        lines, replace(model, citations=refs),
    )
    assert r"$E(\eta_2\circ\nu')=0$." not in changed


def test_proposition_22_citation_fallback_uses_actual_given(pi73_verified) -> None:
    """Legacy model links can omit IDs, never the source ProofStep itself."""
    from phase171_r2h_prop22_cited_hopf.source import (
        ASSERTION_ID, REFERENCE_ID, TodaProp22RightFormula,
    )
    from phase175_r3r11_cited_hopf_narrative.projection import (
        _completed_scope, _source_citation,
    )
    _, model = pi73_verified
    scope = _completed_scope(model)
    assert scope is not None
    citation_only = replace(model, citations=tuple(
        replace(cite, assertion_ids=(), reference_ids=())
        if cite.reference.locator == "Proposition 2.2" else cite
        for cite in model.citations
    ))
    source = _source_citation(
        citation_only, scope, statement_type=TodaProp22RightFormula,
        assertion_id=ASSERTION_ID, reference_id=REFERENCE_ID,
        locator="Proposition 2.2", allow_provenance_fallback=True,
    )
    assert source is not None
    source_citation, source_index = source
    assert source_citation.reference.locator == "Proposition 2.2"
    original = model.steps[source_index]
    assert original.inference_rule is not None
    spoofed = replace(original, inference_rule=replace(
        original.inference_rule, name="not the verified Proposition 2.2 source",
    ))
    damaged_steps = list(citation_only.steps)
    damaged_steps[source_index] = spoofed
    damaged = replace(citation_only, steps=tuple(damaged_steps))
    assert _source_citation(
        damaged, scope, statement_type=TodaProp22RightFormula,
        assertion_id=ASSERTION_ID, reference_id=REFERENCE_ID,
        locator="Proposition 2.2", allow_provenance_fallback=True,
    ) is None


def test_unverified_intermediate_cannot_be_collapsed(pi73_verified) -> None:
    from phase175_r3r11_cited_hopf_narrative.projection import (
        _completed_scope, _verified_hopf_chain_lines,
    )
    _, model = pi73_verified
    scope = _completed_scope(model)
    assert scope is not None
    # The absence of the actual proof-body formulas must never create them.
    lines = ["使用する結果", "", "証明", "", "元の数学的表示", "", "□"]
    assert _verified_hopf_chain_lines(lines, model, scope) == lines


def test_pi63_phase172_hopf_display_survives_second_projector() -> None:
    """Keep the verified Phase 172 final image and its sources."""
    bridge = build_shared_typed_bridge()
    contexts = []
    result = search_group_from_registered_goal(
        n=3, k=3, bridge=bridge, context_sink=contexts.append,
    )
    assert result.status is ProofSearchStatus.COMPLETE
    assert not result.open_goals
    assert len(contexts) == 1
    citing = resolve_specialized_goal_citing_id(bridge, result.conclusion)
    assert citing is not None
    verify_proof_tree_for_narrative(
        result, contexts[0], citing_assertion_id=citing,
    )
    model = build_linked_proof_narrative_model(result, contexts[0])
    markdown = render_model_backed_narrative_markdown(result, model)
    reference, body = markdown.split("\n証明\n", 1)
    assert "[R3] Chapter V, i)." in reference
    assert "[R4] Proposition 2.2." in reference
    assert "[R5] (5.3)." in reference
    assert r"[R3], [R4], [R5]より, $H\left(\nu' \circ \eta_{6}\right) = \eta_{5}^{2}$." in body
    assert "□" in body


def test_hopf_summary_requires_actual_lemma57_zero_image(pi73_verified) -> None:
    """A mere Hopf formula cannot authorize R3R11's second compression."""
    from phase175_r3r11_cited_hopf_narrative.projection import (
        _completed_scope, _verified_hopf_chain_lines,
    )
    _, model = pi73_verified
    scope = _completed_scope(model)
    assert scope is not None
    lemma_citations = tuple(
        replace(citation, assertion_ids=(), reference_ids=())
        if citation.reference.locator == "Lemma 5.7" else citation
        for citation in model.citations
    )
    no_lemma = replace(model, citations=lemma_citations)
    lines = [
        "使用する結果", "", "証明", "",
        r"[R5]より, $E(\eta_{5})=\eta_{6}$.", "",
        r"[R6]より, $H(\nu'E\eta_{5})=H(\nu')E\eta_{5}$.", "",
        r"[R7]より, $H(\nu')=\eta_{5}$.", "",
        r"[R5], [R6], [R7]より, $H(\nu'\eta_{6})=\eta_{5}^{2}$.",
        "", "□",
    ]
    assert _verified_hopf_chain_lines(lines, no_lemma, scope) == lines


def _actual_hopf_edges(model):
    from expression import Composition, MapApplication, Suspension
    from map_facts import EHP_H_MAP
    from phase171_r2i_eta_hopf_bridge.source import _make_chain
    from proof import ProofRule, Relation

    from phase168_r3_3_proof_narrative_model import root_ancestor_step_indices

    scope = root_ancestor_step_indices(model.steps, model.root_index)
    candidates = [(s.conclusion, _make_chain(s.conclusion)) for i,s in enumerate(model.steps)
                  if i in scope and s.rule is ProofRule.GIVEN and isinstance(s.conclusion, Relation)]
    (given, chain), = [(g,c) for g,c in candidates if c is not None]
    formula = Relation(chain.cited_hopf.lhs, Composition(MapApplication(EHP_H_MAP, chain.alpha), Suspension(chain.beta)))
    claims = (chain.hopf_composition, formula, chain.cited_hopf, chain.beta_composition, chain.conclusion)
    actual = []
    for claim in claims:
        step, = [s for i,s in enumerate(model.steps) if i in scope and s.rule is ProofRule.INFERENCE and s.conclusion == claim]
        actual.append(step.conclusion)
    return (*actual, given)


def test_hopf_chain_uses_common_expression_renderer(pi73_verified, monkeypatch):
    import toda_human_readable_renderer as renderer
    from phase175_r3r11_cited_hopf_narrative.projection import _render_verified_hopf_chain_math

    _, model = pi73_verified
    hopf, formula, substituted, tail, final, given = edges = _actual_hopf_edges(model)
    terms = (hopf.lhs, hopf.rhs, formula.rhs, substituted.rhs, tail.rhs)
    expected = '='.join(renderer.render_toda_expression_latex(t).replace(r'\left(', '(').replace(r'\right)', ')') for t in terms)
    assert expected.count(r'\circ') == 4
    assert _render_verified_hopf_chain_math(*edges) == expected
    calls = []
    def spy(term):
        calls.append(term)
        return 'term' + str(len(calls))
    monkeypatch.setattr(renderer, 'render_toda_expression_latex', spy)
    assert _render_verified_hopf_chain_math(*edges) == 'term1=term2=term3=term4=term5'
    assert tuple(calls) == terms


def test_hopf_chain_refuses_disconnected_or_unrenderable_edges(pi73_verified, monkeypatch):
    import toda_human_readable_renderer as renderer
    from phase175_r3r11_cited_hopf_narrative.projection import _render_verified_hopf_chain_math

    _, model = pi73_verified
    hopf, formula, substituted, tail, final, given = edges = _actual_hopf_edges(model)
    assert _render_verified_hopf_chain_math(hopf, formula, substituted, replace(tail, lhs=final.lhs), final, given) is None
    assert _render_verified_hopf_chain_math(hopf, formula, substituted, tail, final, replace(given, rhs=final.rhs)) is None
    def unsupported(term):
        raise TypeError('test unsupported expression')
    monkeypatch.setattr(renderer, 'render_toda_expression_latex', unsupported)
    assert _render_verified_hopf_chain_math(*edges) is None


def test_common_reference_plan_and_legacy_boundary(pi73_verified, monkeypatch):
    from phase175_r3r11_cited_hopf_narrative import projection as hopf
    from phase176_r3r56_cited_source_display_isolated import projection as cited

    result, model = pi73_verified
    prop, = [c for c in model.citations if c.reference.locator == 'Proposition 2.2']
    empty_prop = replace(prop, statement_bodies=())
    altered = replace(model, citations=tuple(empty_prop if c is prop else c for c in model.citations))
    scope = hopf._completed_scope(altered)
    assert scope is not None
    formula = r'$H(\alpha\circ E\beta)=H(\alpha)\circ E\beta$.'
    edits = hopf._reference_body_edits(altered, scope, merged_zero=True)
    assert any(owner is empty_prop and clause == formula for owner, clause in edits)
    assert cited.source_reference_clauses(empty_prop, 'Proposition 2.2', [], edits) == (formula,)
    assert cited.source_reference_clauses(prop, 'Proposition 2.2', [], edits) == ()
    assert cited.source_reference_clauses(empty_prop, 'Proposition 2.2', [formula], edits) == ()
    header = f'**[R{empty_prop.number}] Proposition 2.2.**'
    lines = ['使用する結果', '', header, '', '証明', '', '□']
    expected = ['使用する結果', '', header, '', formula, '', '証明', '', '□']
    assert hopf._reference_body_lines(lines, altered, scope) == expected
    assert hopf._reference_body_lines(expected, altered, scope) == expected
    assert hopf._reference_body_lines(lines, replace(altered, citations=()), scope) == lines
    fallback_prop = replace(empty_prop, assertion_ids=(), reference_ids=())
    fallback_model = replace(altered, citations=tuple(fallback_prop if c is empty_prop else c for c in altered.citations))
    assert any(owner is fallback_prop and clause == formula
               for owner, clause in hopf._reference_body_edits(fallback_model, scope))
    # Production may not enter the compatibility text insertion function.
    before = render_model_backed_narrative_markdown(result, model)
    def forbidden(*args, **kwargs):
        raise AssertionError('Historical reference body insertion called by production')
    monkeypatch.setattr(hopf, '_reference_body_lines', forbidden)
    assert render_model_backed_narrative_markdown(result, model) == before


def test_cited_completed_scope_reuses_common_graph(pi73_verified, monkeypatch):
    from phase168_r3_3_proof_narrative_model import narrative_graph_context
    from phase175_r3r11_cited_hopf_narrative import projection as hopf

    _, model = pi73_verified
    context = narrative_graph_context(model)
    assert context is not None
    calls = []

    def observe(value):
        calls.append(value)
        return narrative_graph_context(value)

    monkeypatch.setattr(hopf, 'narrative_graph_context', observe)
    assert hopf._completed_scope(model) == context[0]
    assert len(calls) == 1 and calls[0] is model
    assert hopf._completed_scope(replace(model, root_index=None)) is None
    assert len(calls) == 1
    monkeypatch.setattr(hopf, 'narrative_graph_context', lambda value: None)
    assert hopf._completed_scope(model) is None


def test_typed_hopf_citation_keeps_given_type_scope_and_uniqueness(pi73_verified):
    from phase165_r12_r20_eta_definition import TodaEtaFamilyGeneralDefinition
    from phase175_r3r11_cited_hopf_narrative import projection as hopf
    from proof import ProofRule

    _, model = pi73_verified
    scope = hopf._completed_scope(model)
    assert scope is not None
    root = model.steps[model.root_index]
    eta_indices = tuple(i for i in scope
                        if model.steps[i].rule is ProofRule.GIVEN
                        and type(model.steps[i].conclusion) is TodaEtaFamilyGeneralDefinition)
    assert eta_indices
    numbers = {n for i in eta_indices for n in model.step_citation_numbers[i]}
    assert numbers == {5}
    other_numbers = {n for i in scope if i not in eta_indices
                     and model.steps[i].rule is ProofRule.GIVEN
                     for n in model.step_citation_numbers[i]}
    assert other_numbers - numbers
    assert hopf._ancestor_citation(model, scope, root, TodaEtaFamilyGeneralDefinition) == 5
    assert hopf._ancestor_citation(model, scope, root, object) is None
    assert hopf._ancestor_citation(model, scope - {eta_indices[0]}, root,
                                   TodaEtaFamilyGeneralDefinition) is None
    assert hopf._ancestor_citation(model, scope, replace(root),
                                   TodaEtaFamilyGeneralDefinition) is None
    altered = list(model.step_citation_numbers)
    altered[eta_indices[0]] = (5, 6)
    ambiguous = replace(model, step_citation_numbers=tuple(altered))
    assert hopf._ancestor_citation(ambiguous, scope, root,
                                   TodaEtaFamilyGeneralDefinition) is None


def test_cited_hopf_rejects_equal_unrecorded_given(pi73_verified):
    from phase165_r12_r20_eta_definition import TodaEtaFamilyGeneralDefinition
    from phase168_r3_3_proof_narrative_model import root_ancestor_step_indices
    from phase175_r3r11_cited_hopf_narrative import projection as hopf
    from proof import ProofRule

    _, model = pi73_verified
    scope = hopf._completed_scope(model)
    assert scope is not None
    i = next(i for i in sorted(scope) if model.steps[i].rule is ProofRule.GIVEN
             and type(model.steps[i].conclusion) is TodaEtaFamilyGeneralDefinition)
    source = model.steps[i]
    clone = replace(source)
    assert clone == source and clone is not source
    steps = list(model.steps)
    steps[i] = clone
    damaged = replace(model, steps=tuple(steps))
    assert root_ancestor_step_indices(damaged.steps, damaged.root_index) == scope
    assert hopf._completed_scope(damaged) is None
    assert hopf._ancestor_citation(damaged, scope, damaged.steps[damaged.root_index],
                                   TodaEtaFamilyGeneralDefinition) is None
    lines = ['使用する結果', '', '証明', '', '元の数学的表示', '', '□']
    assert hopf.project_verified_source_and_hopf_summary(lines, damaged) == lines
    assert model.steps[i] is source


def test_cited_hopf_projection_uses_exact_ancestry(pi73_verified, monkeypatch):
    from phase168_r3_3_proof_narrative_model import root_ancestor_step_indices
    from phase175_r3r11_cited_hopf_narrative import projection as hopf

    result, model = pi73_verified
    expected = render_model_backed_narrative_markdown(result, model)
    calls = []

    def observe(steps, index, *, allow_equal=True):
        calls.append((steps, index, allow_equal))
        return root_ancestor_step_indices(steps, index, allow_equal=allow_equal)

    monkeypatch.setattr(hopf, 'root_ancestor_step_indices', observe)
    actual = render_model_backed_narrative_markdown(result, model)
    assert actual == expected
    assert len(calls) >= 3
    assert all(steps is model.steps and not allow_equal for steps, _, allow_equal in calls)
