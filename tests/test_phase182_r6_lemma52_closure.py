"""Four-clause scoped candidate; not a public completion registration."""
from dataclasses import replace

import pytest

from expression import MapApplication, Multiple, ScalarSum, Zero
from homotopy_groups import PrimaryComponent, PrimaryComponentMembershipStatement, TodaPrimaryGroup, TodaPrimaryGroupMembershipStatement
from map_facts import EHP_H_MAP, EHP_DELTA_MAP
from phase165_r3_recursive_search import RegisteredGoalUnresolved
from phase168_r3_41p13_trust_boundary.verification import UnverifiedProofTree
from phase182_lemma52_hopf import ANCHOR, lemma52_hopf_scope
from phase182_lemma52_double import build_lemma52_double_bridge, lemma52_double_scope
from phase182_lemma52_closure import (
    PRIMARY_ID, Toda43PrimaryGroupDefinition, build_lemma52_closure_bridge,
    build_lemma52_closure_provider, lemma52_closure_scope, reconstruct_lemma52_closure,
)
from proof import ProofRule, Relation, RelationType
from statement_proof_scope import StatementProof, reconstruct_statement_proof, verify_statement_proof
from toda_rules import TodaProp42ExactnessStatement
from unified_statement_registry import AssertionOrigin


@pytest.fixture(scope='module')
def base():
    return build_lemma52_double_bridge()


@pytest.fixture(scope='module')
def bridge(base):
    return build_lemma52_closure_bridge(base)


@pytest.fixture(scope='module')
def verified(bridge):
    scope = lemma52_closure_scope()
    return scope, reconstruct_lemma52_closure(bridge, scope=scope)


def walk(roots):
    seen = set()
    pending = list(roots)
    while pending:
        step = pending.pop()
        if id(step) in seen:
            continue
        seen.add(id(step))
        yield step
        pending.extend(step.premises)


def test_only_primary_definition_added(base, bridge):
    assert set(bridge.registry._assertions) - set(base.registry._assertions) == {PRIMARY_ID}
    assert base.registry._references == bridge.registry._references
    assert bridge.proof_links[:-1] == base.proof_links
    assert bridge.proof_links[-1].assertion_id == PRIMARY_ID
    entry = bridge.registry.assertion(PRIMARY_ID)
    assert entry.origin is AssertionOrigin.FIXED_STATEMENT
    assert entry.content == Toda43PrimaryGroupDefinition()
    scope = lemma52_closure_scope()
    assert scope.source_allowed(bridge, PRIMARY_ID)
    assert not scope.source_allowed(bridge, ANCHOR)


def test_exact_four_roots_and_replay(bridge, verified):
    scope, result = verified
    assert tuple(r.conclusion for r in result.roots) == scope.conclusions
    assert scope.conclusions[:2] == (lemma52_hopf_scope().conclusions[0], lemma52_double_scope().conclusions[0])
    assert all(r.rule is ProofRule.INFERENCE for r in result.roots)
    assert verify_statement_proof(result, bridge, scope=scope)[0] > 47
    steps = tuple(walk(result.roots))
    assert sum(s.rule is ProofRule.HYPOTHESIS for s in steps) == 3
    assert all(any(s is scope.hypothesis_step(h) for s in steps) for h in scope.hypotheses)
    assert all(s.conclusion not in scope.conclusions for s in steps if s.rule is ProofRule.GIVEN)
    locators = {bridge.registry.reference(bridge.registry.assertion(link.assertion_id).reference_id).locator
                for link in bridge.proof_links if any(link.step is s for s in steps)}
    assert {'(4.3)', 'Corollary 3.7', 'Proposition 4.2 (4.4)'} <= locators
    assert 'Lemma 5.2' not in locators and 'Proposition 5.3' not in locators


def test_four_beta_and_distinct_membership_types(verified):
    scope, result = verified
    beta = scope.hypotheses[2].element
    i = scope.hypotheses[0].group_dimension
    steps = tuple(walk((result.roots[2],)))
    assert any(s.conclusion == Relation(Multiple(4, beta), Zero(), RelationType.ZERO) for s in steps)
    assert any(s.conclusion == PrimaryComponentMembershipStatement(beta, PrimaryComponent(ScalarSum(i, 2), 3, 2)) for s in steps)
    assert result.roots[2].conclusion == TodaPrimaryGroupMembershipStatement(beta, TodaPrimaryGroup(ScalarSum(i, 2), 3))
    assert any(s.conclusion == scope.conclusions[1] and s.rule is ProofRule.INFERENCE for s in steps)


def test_symbolic_exact_window_and_delta_substitution(verified):
    scope, result = verified
    i = scope.hypotheses[0].group_dimension
    q = ScalarSum(i, 2)
    steps = tuple(walk((result.roots[3],)))
    windows = [s.conclusion.window for s in steps if isinstance(s.conclusion, TodaProp42ExactnessStatement)
               and s.conclusion.window.first_map == EHP_H_MAP and s.conclusion.window.second_map == EHP_DELTA_MAP]
    assert len(windows) == 1
    w = windows[0]
    assert (w.source_term, w.middle_term, w.target_term) == (TodaPrimaryGroup(q, 3), TodaPrimaryGroup(q, 5), TodaPrimaryGroup(i, 2))
    hopf = scope.conclusions[0]
    assert any(s.conclusion == Relation(MapApplication(EHP_DELTA_MAP, hopf.lhs), Zero(), RelationType.ZERO) for s in steps)
    assert any(s.conclusion == scope.conclusions[0] and s.rule is ProofRule.INFERENCE for s in steps)
    assert any(s.conclusion == scope.conclusions[2] and s.rule is ProofRule.INFERENCE for s in steps)


@pytest.mark.parametrize('key', [PRIMARY_ID, 'phase182:typed:toda:tex:ch1:0004',
    'phase182:typed:toda:tex:ch3:0008', 'phase182:typed:toda:tex:ch2:0017',
    'shared:5:adopted:assertion:prop42:general'])
def test_required_source_missing(bridge, key):
    assert sum(link.assertion_id == key for link in bridge.proof_links) == 1
    missing = replace(bridge, proof_links=tuple(link for link in bridge.proof_links if link.assertion_id != key))
    with pytest.raises(RegisteredGoalUnresolved):
        reconstruct_lemma52_closure(missing)


@pytest.mark.parametrize('index', [0, 1, 2])
def test_all_hypotheses_required(bridge, index):
    canonical = lemma52_closure_scope()
    reduced = replace(canonical, hypotheses=tuple(h for j, h in enumerate(canonical.hypotheses) if j != index))
    with pytest.raises(ValueError, match='exact four-clause'):
        reconstruct_lemma52_closure(bridge, scope=reduced)
    with pytest.raises(RegisteredGoalUnresolved):
        reconstruct_statement_proof(reduced, bridge, build_lemma52_closure_provider(bridge))


@pytest.mark.parametrize('name', ['double the proved equality', 'postcompose the proved zero multiple',
    'annihilation by four implies two-primary membership',
    'Toda (4.3): two-primary subgroup is contained in Toda group',
    'Toda Proposition 4.2: symbolic H-Delta exact window',
    'exactness kills the Hopf image', 'substitute Hopf equality under Delta'])
def test_no_shortcut_around_closure_rule(bridge, name):
    scope = lemma52_closure_scope()
    original = build_lemma52_closure_provider(bridge)
    def filtered(goal):
        return tuple(exp for exp in original(goal) if exp.rule.name != name)
    with pytest.raises(RegisteredGoalUnresolved):
        reconstruct_statement_proof(scope, bridge, filtered)


def test_tampered_or_incomplete_forest_rejected(bridge, verified):
    scope, result = verified
    with pytest.raises(UnverifiedProofTree, match='missing or extra'):
        verify_statement_proof(StatementProof(scope, result.roots[:3]), bridge, scope=scope)
    with pytest.raises(UnverifiedProofTree, match='scope mismatch'):
        verify_statement_proof(result, bridge, scope=lemma52_closure_scope())
    root = result.roots[2]
    bad = replace(root, premises=root.premises[:1])
    with pytest.raises(UnverifiedProofTree, match='matching derivation'):
        verify_statement_proof(StatementProof(scope, result.roots[:2] + (bad, result.roots[3])), bridge, scope=scope)


def test_unverified_source_files_rejected(base, tmp_path):
    with pytest.raises((OSError, ValueError)):
        build_lemma52_closure_bridge(base, root=tmp_path)
