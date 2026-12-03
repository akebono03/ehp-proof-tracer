"""Current canonical proof and isolated legacy suppression safety contracts."""
from __future__ import annotations

from dataclasses import replace

import pytest

from homotopy_groups import (
    TodaEHPExactnessWindow, TodaHopfInvariantMap, TodaPrimaryGroup,
    TodaSuspensionMap,
)
from map_facts import EHP_DELTA_MAP, EHP_E_MAP, EHP_H_MAP
from phase165_r14_r6_generic_iso import MapInjective, MapSurjective
from phase165_r14_r9_ehp_exactness import hopf_surjective_from_exactness_rule
from phase165_r52_partial_proof import ProofSearchStatus
from phase165_r52_r9_shared_math import build_shared_typed_bridge
from phase165_r55_nk_only_goal import search_group_from_registered_goal
from phase166_r3t_goal_source_binding.goal_source import resolve_specialized_goal_citing_id
from phase168_r3_26_exactness_projection import project_exactness_chains
from phase168_r3_29_order_projection import project_narrative_order
from phase168_r3_3_proof_narrative_model import (
    NarrativeCitation, ProofNarrativeModel, root_ancestor_step_indices,
)
from phase168_r3_4_link_bridge import build_linked_proof_narrative_model
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase168_r3_41p13_trust_boundary import verify_proof_tree_for_narrative
from phase171_r2j_r4_r5_short_exact_sequence.source import (
    EHPShortExactSequence, ehp_short_exact_rule, short_exact_from_ehp,
)
from phase172_r2_suspension_relation_display.projection import redundant_suspension_relation_indices
from phase172_r3_hopf_chain_display.projection import project_verified_hopf_chain
from phase172_r4_hopf_surjectivity_display.projection import redundant_hopf_surjectivity_indices
from proof import (
    InferenceRule, LiteratureReference, PremisePattern, ProofRule, ProofStep,
    apply_inference_match, find_inference_matches_for_rule,
)
from toda_rules import (
    TodaDeltaZeroStatement, TodaHopfInvariantSurjectiveStatement,
    TodaProp42ExactnessStatement,
    toda_53_n3_hopf_surjective_delta_zero_inference_rule,
)


@pytest.fixture(scope="module")
def verified_pi63():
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
    verify_proof_tree_for_narrative(result, contexts[0], citing_assertion_id=citing)
    model = build_linked_proof_narrative_model(result, contexts[0])
    scope = root_ancestor_step_indices(model.steps, model.root_index)
    chains = project_exactness_chains(model)
    suppressed = {index for chain in chains for index in chain.step_indices}
    order = tuple(
        item.step_index
        for item in project_narrative_order(model, suppressed)
        if item.step_index in scope
    )
    suppressed.update(redundant_suspension_relation_indices(model, order, suppressed))
    hopf = project_verified_hopf_chain(model, order, suppressed)
    assert hopf is not None
    suppressed.update(hopf.hidden_indices)
    return result, model, order, suppressed


def _derive(rule, parents):
    """Use a real matching rule with precisely these parent objects."""
    matches = tuple(
        match for match in find_inference_matches_for_rule(rule, parents)
        if len(match.premises) == len(parents)
        and all(a is b for a, b in zip(match.premises, parents))
    )
    assert len(matches) == 1
    return apply_inference_match(matches[0])


def _fixture_assumption(statement):
    """Test-only cited assumption and identity inference; never registered."""
    given = ProofStep(conclusion=statement, premises=(), rule=ProofRule.GIVEN)
    identity = InferenceRule(
        name="test-only typed assumption identity",
        premise_patterns=(PremisePattern(proof_rule=ProofRule.GIVEN,
                                         statement_type=type(statement)),),
        conclusion_builder=lambda parents: parents[0].conclusion,
    )
    return given, _derive(identity, (given,))


@pytest.fixture(scope="module")
def legacy_repetition():
    """Isolated typed DAG, not a screened or published proof of pi_6^3.

    Assumed initial facts are local test inputs, with disjoint mock citations.
    The two Hopf conclusions are connected by the actual old Delta-zero rule
    and the actual generic H-surjectivity rule. The short exact sequence
    supplies a genuine typed consumer so the later step is not the root.
    """
    left = TodaPrimaryGroup(5, 2)
    middle = TodaPrimaryGroup(6, 3)
    target = TodaPrimaryGroup(6, 5)
    right = TodaPrimaryGroup(4, 2)
    h = TodaHopfInvariantMap(middle, target)
    h_given, earlier = _fixture_assumption(TodaHopfInvariantSurjectiveStatement(h))
    hd_given, exact = _fixture_assumption(TodaProp42ExactnessStatement(
        TodaEHPExactnessWindow(source_term=middle, middle_term=target,
                               target_term=right, first_map=EHP_H_MAP,
                               second_map=EHP_DELTA_MAP)))
    delta = _derive(toda_53_n3_hopf_surjective_delta_zero_inference_rule(),
                    (earlier, exact))
    later = _derive(hopf_surjective_from_exactness_rule(), (delta, exact))
    e_given, injection = _fixture_assumption(MapInjective(TodaSuspensionMap(left, middle)))
    eh_given, eh_exact = _fixture_assumption(TodaProp42ExactnessStatement(
        TodaEHPExactnessWindow(source_term=left, middle_term=middle,
                               target_term=target, first_map=EHP_E_MAP,
                               second_map=EHP_H_MAP)))
    goal = short_exact_from_ehp(injection.conclusion, eh_exact.conclusion, later.conclusion)
    assert isinstance(goal, EHPShortExactSequence)
    root = _derive(ehp_short_exact_rule(goal), (injection, eh_exact, later))
    steps = (h_given, earlier, hd_given, exact, delta, later,
             e_given, injection, eh_given, eh_exact, root)
    numbers = ((1,), (), (2,), (), (), (), (3,), (), (4,), (), ())
    citations = tuple(
        NarrativeCitation(number, LiteratureReference(label=f"test-only source {number}"), (index,))
        for index, (number,) in ((0, numbers[0]), (2, numbers[2]),
                                 (6, numbers[6]), (8, numbers[8]))
    )
    model = ProofNarrativeModel(steps=steps, citations=citations,
                                step_citation_numbers=numbers, root_index=10,
                                status=ProofSearchStatus.COMPLETE, target=middle)
    order = tuple(range(len(steps)))
    assert root_ancestor_step_indices(steps, model.root_index) == frozenset(order)
    return model, order, frozenset(), 1, 5


def test_real_completed_proof_has_no_repeated_h_surjectivity(verified_pi63):
    result, model, order, suppressed = verified_pi63
    scope = root_ancestor_step_indices(model.steps, model.root_index)
    rows = [(i, model.steps[i]) for i in scope
            if isinstance(model.steps[i].conclusion, (MapSurjective, TodaHopfInvariantSurjectiveStatement))
            and isinstance(model.steps[i].conclusion.map, TodaHopfInvariantMap)]
    expected_maps = {
        TodaHopfInvariantMap(TodaPrimaryGroup(7, 3), TodaPrimaryGroup(7, 5)),
        TodaHopfInvariantMap(TodaPrimaryGroup(6, 3), TodaPrimaryGroup(6, 5)),
    }
    assert len(rows) == 2
    assert {step.conclusion.map for _, step in rows} == expected_maps
    assert all(type(step.conclusion) is MapSurjective and step.rule is ProofRule.INFERENCE
               for _, step in rows)
    target = TodaHopfInvariantMap(TodaPrimaryGroup(6, 3), TodaPrimaryGroup(6, 5))
    index, later = next((i, step) for i, step in rows if step.conclusion.map == target)
    assert index in order and index not in suppressed
    assert not model.step_citation_numbers[index]
    assert {type(parent.conclusion) for parent in later.premises} == {
        TodaDeltaZeroStatement, TodaProp42ExactnessStatement,
    }
    assert redundant_hopf_surjectivity_indices(model, order, suppressed) == frozenset()
    assert result.proven_steps == model.steps


def test_real_web_prose_retains_single_h_and_short_exact_sequence(verified_pi63):
    result, model, _, _ = verified_pi63
    steps, citations, numbers = model.steps, model.citations, model.step_citation_numbers
    markdown = render_model_backed_narrative_markdown(result, model)
    references, body = markdown.split("\n証明\n", 1)
    assert "[R6] Proposition 4.2 (4.4)." in references
    sentence = r"$H: \pi_{6}^{3}\to \pi_{6}^{5}$ は全射."
    assert body.count(sentence) == 1
    assert body.splitlines().count("完全性より, " + sentence) == 1
    assert r"0\longrightarrow \pi_{5}^{2}" in body
    assert r"\pi_{6}^{3} = \mathbb{Z}/4\{\nu'\}" in body
    assert r"H\left(\nu' \circ \eta_{6}\right) = \eta_{5}^{2}" in body
    scope = root_ancestor_step_indices(steps, model.root_index)
    assert any(isinstance(steps[i].conclusion, EHPShortExactSequence) for i in scope)
    source = [c for c in citations if c.number == 6]
    assert len(source) == 1 and set(source[0].step_indices) & scope
    assert any(6 in numbers[i] for i in scope)
    assert model.steps is steps and model.citations is citations
    assert model.step_citation_numbers is numbers


def test_legacy_repetition_hides_only_later_h_surjectivity(legacy_repetition):
    model, order, suppressed, earlier, later = legacy_repetition
    before = model.steps, model.citations, model.step_citation_numbers
    assert model.steps[earlier].conclusion.map == model.steps[later].conclusion.map
    assert model.steps[earlier].rule is ProofRule.INFERENCE
    assert model.steps[later].rule is ProofRule.INFERENCE
    assert not model.step_citation_numbers[later]
    assert redundant_hopf_surjectivity_indices(model, order, suppressed) == frozenset({later})
    assert before == (model.steps, model.citations, model.step_citation_numbers)


def test_direct_citation_on_later_statement_preserves_later_line(legacy_repetition):
    model, order, suppressed, _, later = legacy_repetition
    updated = list(model.step_citation_numbers)
    updated[later] = (2,)
    changed = replace(model, step_citation_numbers=tuple(updated))
    assert redundant_hopf_surjectivity_indices(changed, order, suppressed) == frozenset()


def test_hidden_earlier_source_prevents_suppression(legacy_repetition):
    model, order, suppressed, earlier, later = legacy_repetition
    assert redundant_hopf_surjectivity_indices(
        model, order, set(suppressed).union({earlier}),
    ) == frozenset()
    assert redundant_hopf_surjectivity_indices(
        model, tuple(i for i in order if i != earlier), suppressed,
    ) == frozenset()
    reordered = tuple(i for i in order if i != earlier)
    pos = reordered.index(later) + 1
    reordered = reordered[:pos] + (earlier,) + reordered[pos:]
    assert redundant_hopf_surjectivity_indices(model, reordered, suppressed) == frozenset()
    assert later not in suppressed


def test_incomplete_or_invalid_root_never_suppresses(legacy_repetition):
    model, order, suppressed, _, _ = legacy_repetition
    for changed in (
        replace(model, status=ProofSearchStatus.PARTIAL),
        replace(model, open_goals=("unresolved",)),
        replace(model, root_index=None),
    ):
        assert redundant_hopf_surjectivity_indices(changed, order, suppressed) == frozenset()
    assert redundant_hopf_surjectivity_indices(model, order + (order[0],), suppressed) == frozenset()


def test_missing_source_citation_or_different_map_preserves_both(legacy_repetition):
    model, order, suppressed, earlier, later = legacy_repetition
    for step_index in (earlier, 3):
        cited = list(model.step_citation_numbers)
        for i in root_ancestor_step_indices(model.steps, step_index):
            if model.steps[i].rule is ProofRule.GIVEN:
                cited[i] = ()
        changed = replace(model, step_citation_numbers=tuple(cited))
        assert redundant_hopf_surjectivity_indices(changed, order, suppressed) == frozenset()
    # Deliberately malformed typed premise with a different H map. Rewire all
    # consumers, so a missing ancestor cannot mask the map-identity guard.
    steps = list(model.steps)
    old = steps[earlier]
    alternate = TodaHopfInvariantMap(TodaPrimaryGroup(7, 3), TodaPrimaryGroup(7, 5))
    steps[earlier] = replace(old, conclusion=replace(old.conclusion, map=alternate))
    for i in range(earlier + 1, len(steps)):
        parents = tuple(next(steps[j] for j, node in enumerate(model.steps) if node is p)
                        for p in model.steps[i].premises)
        if any(a is not b for a, b in zip(parents, model.steps[i].premises)):
            steps[i] = replace(model.steps[i], premises=parents)
    changed = replace(model, steps=tuple(steps))
    assert root_ancestor_step_indices(changed.steps, changed.root_index) == frozenset(order)
    assert changed.steps[earlier].conclusion.map != changed.steps[later].conclusion.map
    assert redundant_hopf_surjectivity_indices(changed, order, suppressed) == frozenset()
