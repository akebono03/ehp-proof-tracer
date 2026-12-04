"""Real scoped second-clause integration, including both index cases."""
from dataclasses import replace

import pytest

from expression import Composition, Multiple, ScalarSum, Zero
from phase165_r3_recursive_search import RegisteredGoalUnresolved
from phase168_r3_41p13_trust_boundary.verification import UnverifiedProofTree
from phase182_lemma52_hopf import (
    ANCHOR, DIAGONAL, ETA_DEFINITION, PROP51,
    build_lemma52_hopf_bridge, reconstruct_lemma52_hopf,
)
from phase182_lemma52_double import (
    DOUBLE_REVIEWED, CaseClaim, DefinedBracket, IndexCase, ProjectedBracketCoset,
    ProjectedBracketSingleton, UniversalGroupClaim, build_lemma52_double_bridge,
    build_lemma52_double_provider, lemma52_double_scope, reconstruct_lemma52_double,
)
from proof import ProofRule, Relation, RelationType
from statement_proof_scope import StatementProof, reconstruct_statement_proof, verify_statement_proof
from toda_rules import TodaBracketMembershipStatement, TodaLemma52BracketRepresentativeStatement
from unified_statement_registry import AssertionOrigin


@pytest.fixture(scope='module')
def hopf_bridge():
    return build_lemma52_hopf_bridge()


@pytest.fixture(scope='module')
def bridge(hopf_bridge):
    return build_lemma52_double_bridge(hopf_bridge)


@pytest.fixture(scope='module')
def verified(bridge):
    scope = lemma52_double_scope()
    result = reconstruct_lemma52_double(bridge, scope=scope)
    return scope, result


def walk(root):
    seen = set()
    pending = [root]
    while pending:
        step = pending.pop()
        if id(step) in seen:
            continue
        seen.add(id(step))
        yield step
        pending.extend(reversed(step.premises))


def source_ids(bridge, steps):
    return {link.assertion_id for link in bridge.proof_links
            if any(link.step is step for step in steps)}


def test_five_cited_schemas_added_without_mutating_hopf_bridge(hopf_bridge, bridge):
    keys = {'phase182:typed:' + row[0] for row in DOUBLE_REVIEWED}
    assert set(bridge.registry._assertions) - set(hopf_bridge.registry._assertions) == keys
    assert bridge.registry._references == hopf_bridge.registry._references
    assert bridge.proof_links[:len(hopf_bridge.proof_links)] == hopf_bridge.proof_links
    assert len(bridge.proof_links) == len(hopf_bridge.proof_links) + 5
    scope = lemma52_double_scope()
    for key in keys:
        assertion = bridge.registry.assertion(key)
        assert assertion.origin is AssertionOrigin.FIXED_STATEMENT
        assert scope.source_allowed(bridge, key)
        assert len(scope.given_steps(bridge, assertion.content)) == 1
    assert not scope.source_allowed(bridge, ANCHOR)
    assert reconstruct_lemma52_hopf(bridge).roots[0].rule is ProofRule.INFERENCE


def test_second_conclusion_reconstructed_and_replayed(bridge, verified):
    scope, result = verified
    root, = result.roots
    assert root.rule is ProofRule.INFERENCE
    assert root.conclusion == scope.conclusions[0]
    assert root.conclusion.lhs == Multiple(2, scope.hypotheses[2].element)
    assert isinstance(root.conclusion.rhs, Composition)
    eta = root.conclusion.rhs.right.right
    i = scope.hypotheses[0].group_dimension
    assert eta.source == ScalarSum(i, 2) and eta.target == ScalarSum(i, 1)
    assert verify_statement_proof(result, bridge, scope=scope)[0] >= 30
    steps = tuple(walk(root))
    assert all(any(step is scope.hypothesis_step(h) for step in steps) for h in scope.hypotheses)
    assert sum(step.rule is ProofRule.HYPOTHESIS for step in steps) == 3
    ids = source_ids(bridge, steps)
    assert {'phase182:typed:' + row[0] for row in DOUBLE_REVIEWED} <= ids
    locators = {bridge.registry.reference(bridge.registry.assertion(key).reference_id).locator for key in ids}
    assert 'Lemma 5.2' not in locators and 'Proposition 5.3' not in locators
    assert 'Corollary 3.7' in locators
    assert all(step.rule in (ProofRule.GIVEN, ProofRule.HYPOTHESIS, ProofRule.INFERENCE) for step in steps)


def test_cor37_is_used_only_in_positive_stem_case(verified):
    scope, result = verified
    steps = tuple(walk(result.roots[0]))
    cor37, = [s for s in steps if s.inference_rule and s.inference_rule.name ==
              'Toda Corollary 3.7: positive-stem r=2 representative']
    assert isinstance(cor37.conclusion, CaseClaim)
    assert cor37.conclusion.case is IndexCase.POSITIVE_STEM
    assert isinstance(cor37.conclusion.statement, TodaBracketMembershipStatement)
    low, = [s for s in steps if s.inference_rule and s.inference_rule.name ==
            'Toda Proposition 1.2(0): low-dimensional zero representative']
    assert low.conclusion.case is IndexCase.LOW_DIMENSION
    assert low.conclusion.statement.element == Zero()
    join, = [s for s in steps if s.inference_rule and s.inference_rule.name ==
             'exhaustive positive-integer index cases']
    assert {p.conclusion.case for p in join.premises} == set(IndexCase)
    assert all(p.conclusion.statement == join.conclusion for p in join.premises)


def test_indeterminacy_domains_and_both_universal_zero_obligations(verified):
    scope, result = verified
    steps = tuple(walk(result.roots[0]))
    coset, = [s.conclusion for s in steps if isinstance(s.conclusion, ProjectedBracketCoset)]
    i = scope.hypotheses[0].group_dimension
    assert coset.first_binding.group_dimension == ScalarSum(i, 2)
    assert coset.first_binding.sphere_dimension == 4
    assert coset.second_binding.group_dimension == ScalarSum(i, 1)
    assert coset.second_binding.sphere_dimension == 3
    singleton, = [s for s in steps if isinstance(s.conclusion, ProjectedBracketSingleton)]
    first, second = (p.conclusion for p in singleton.premises[1:])
    assert first == UniversalGroupClaim(coset.first_binding, Relation(coset.first_image, Zero(), RelationType.ZERO))
    assert second == UniversalGroupClaim(coset.second_binding, Relation(coset.second_image, Zero(), RelationType.ZERO))
    assert all(p.rule is ProofRule.INFERENCE for p in singleton.premises)
    assert any(isinstance(s.conclusion, DefinedBracket) for s in steps)
    assert any(isinstance(s.conclusion, TodaLemma52BracketRepresentativeStatement) for s in steps)


@pytest.mark.parametrize('key', [
    *('phase182:typed:' + row[0] for row in DOUBLE_REVIEWED),
    'phase182:typed:toda:tex:ch2:0001', 'phase182:typed:toda:tex:ch4:0011',
    DIAGONAL, ETA_DEFINITION, PROP51 + ':component:higher_eta_group_relation',
    'shared:6:adopted:assertion:toda51:below_diagonal_zero',
])
def test_required_source_cannot_be_omitted(bridge, key):
    assert sum(link.assertion_id == key for link in bridge.proof_links) == 1
    missing = replace(bridge, proof_links=tuple(link for link in bridge.proof_links if link.assertion_id != key))
    with pytest.raises(RegisteredGoalUnresolved):
        reconstruct_lemma52_double(missing)


@pytest.mark.parametrize('index', [0, 1, 2])
def test_each_local_hypothesis_required(bridge, index):
    canonical = lemma52_double_scope()
    scope = replace(canonical, hypotheses=tuple(h for j, h in enumerate(canonical.hypotheses) if j != index))
    with pytest.raises(ValueError, match='exact Lemma'):
        reconstruct_lemma52_double(bridge, scope=scope)
    with pytest.raises(RegisteredGoalUnresolved):
        reconstruct_statement_proof(scope, bridge, build_lemma52_double_provider(bridge))


@pytest.mark.parametrize('rule_name', [
    'first indeterminacy: injective suspension kills the term',
    'second indeterminacy: zero eta3 degree-two composite',
    'Toda Corollary 3.7: positive-stem r=2 representative',
    'Toda Proposition 1.2(0): low-dimensional zero representative',
    'Toda Proposition 1.4: indexed composition at n=1',
    'Toda Proposition 1.3: signed suspension inclusion at n=0',
])
def test_no_shortcut_around_required_inference(bridge, rule_name):
    scope = lemma52_double_scope()
    original = build_lemma52_double_provider(bridge)
    def provider(goal):
        return tuple(exp for exp in original(goal) if exp.rule.name != rule_name)
    with pytest.raises(RegisteredGoalUnresolved):
        reconstruct_statement_proof(scope, bridge, provider)


def test_forged_root_and_missing_indeterminacy_premise_rejected(bridge, verified):
    scope, result = verified
    root, = result.roots
    with pytest.raises(UnverifiedProofTree, match='scope mismatch'):
        verify_statement_proof(result, bridge, scope=lemma52_double_scope())
    bad = replace(root, conclusion=replace(root.conclusion, rhs=Zero()))
    with pytest.raises(UnverifiedProofTree, match='exact conclusion'):
        verify_statement_proof(StatementProof(scope, (bad,)), bridge, scope=scope)
    def remove_second(step):
        if isinstance(step.conclusion, ProjectedBracketSingleton):
            return replace(step, premises=step.premises[:2])
        if not step.premises:
            return step
        return replace(step, premises=tuple(remove_second(p) for p in step.premises))
    with pytest.raises(UnverifiedProofTree, match='matching derivation'):
        verify_statement_proof(StatementProof(scope, (remove_second(root),)), bridge, scope=scope)


def test_unverified_new_source_files_rejected(hopf_bridge, tmp_path):
    with pytest.raises((OSError, ValueError)):
        build_lemma52_double_bridge(hopf_bridge, root=tmp_path)
