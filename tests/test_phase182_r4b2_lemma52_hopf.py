"""Integration and negative checks for the first clause only."""
from dataclasses import replace

import pytest

from expression import IteratedSuspension, Multiple, ScalarSymbol, Zero
from phase165_r3_recursive_search import RegisteredGoalUnresolved
from phase165_r52_r9_shared_math import build_shared_typed_bridge
from phase168_r3_41p13_trust_boundary.verification import UnverifiedProofTree
from phase182_lemma52_hopf import (
    ANCHOR, DIAGONAL, ETA_DEFINITION, PROP51, REVIEWED,
    HopfValueUpToSign, build_lemma52_hopf_bridge, build_lemma52_hopf_provider,
    lemma52_hopf_scope, reconstruct_lemma52_hopf,
)
from proof import ProofRule, Relation, RelationType
from statement_proof_scope import StatementProof, reconstruct_statement_proof, verify_statement_proof
from toda_rules import TodaDeltaPreimageUpToSignStatement, TodaProp26HopfBracketConsequenceStatement
from unified_statement_registry import AssertionOrigin


@pytest.fixture(scope='module')
def base():
    return build_shared_typed_bridge()


@pytest.fixture(scope='module')
def bridge(base):
    return build_lemma52_hopf_bridge(base)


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


def test_three_typed_sources_only_and_existing_bridge_unchanged(base, bridge):
    keys = {'phase182:typed:' + row[0] for row in REVIEWED}
    assert set(bridge.registry._assertions) - set(base.registry._assertions) == keys
    assert bridge.registry._references == base.registry._references
    assert bridge.proof_links[:len(base.proof_links)] == base.proof_links
    assert len(bridge.proof_links) == len(base.proof_links) + 3
    scope = lemma52_hopf_scope()
    for key in keys:
        assertion = bridge.registry.assertion(key)
        assert assertion.origin is AssertionOrigin.FIXED_STATEMENT
        assert scope.source_allowed(bridge, key)
        assert len(scope.given_steps(bridge, assertion.content)) == 1
    assert not scope.source_allowed(bridge, ANCHOR)


def test_exact_symbolic_hopf_proof_and_replay(bridge):
    scope = lemma52_hopf_scope()
    proof = reconstruct_lemma52_hopf(bridge, scope=scope)
    root, = proof.roots
    assert root.rule is ProofRule.INFERENCE
    assert root.conclusion == scope.conclusions[0]
    assert root.conclusion.rhs == IteratedSuspension(scope.hypotheses[0].element, 2)
    assert scope.hypotheses[0].group_dimension == ScalarSymbol('i')
    counts = verify_statement_proof(proof, bridge, scope=scope)
    assert counts[0] >= 19 and counts[1] >= 8
    steps = tuple(walk(root))
    assert all(any(step is scope.hypothesis_step(h) for step in steps) for h in scope.hypotheses)
    locators = {bridge.registry.reference(bridge.registry.assertion(link.assertion_id).reference_id).locator
                for link in bridge.proof_links if any(link.step is step for step in steps)}
    assert {'(2.1)', 'Proposition 2.6', 'Lemma 4.5', '(5.1)', 'Proposition 5.1', 'Chapter V, i)', 'Proposition 4.2 (4.4)'} <= locators
    assert 'Lemma 5.2' not in locators and 'Corollary 3.7' not in locators
    assert all(step.rule in (ProofRule.GIVEN, ProofRule.HYPOTHESIS, ProofRule.INFERENCE) for step in steps)
    assert any(isinstance(step.conclusion, TodaDeltaPreimageUpToSignStatement) for step in steps)
    assert any(isinstance(step.conclusion, TodaProp26HopfBracketConsequenceStatement)
               and step.conclusion.sign == -1 for step in steps)
    assert any(isinstance(step.conclusion, HopfValueUpToSign) for step in steps)
    assert any(step.conclusion == Relation(Multiple(2, root.conclusion.rhs), Zero(), RelationType.ZERO) for step in steps)


@pytest.mark.parametrize('key', [DIAGONAL, ETA_DEFINITION,
    PROP51 + ':component:pi3_2_group_relation',
    PROP51 + ':component:delta_iota5_relation',
    PROP51 + ':component:higher_eta_group_relation',
    'shared:5:adopted:assertion:prop42:general',
    *('phase182:typed:' + row[0] for row in REVIEWED)])
def test_required_source_link_cannot_be_omitted(bridge, key):
    assert sum(link.assertion_id == key for link in bridge.proof_links) == 1
    missing = replace(bridge, proof_links=tuple(link for link in bridge.proof_links if link.assertion_id != key))
    with pytest.raises(RegisteredGoalUnresolved):
        reconstruct_lemma52_hopf(missing)


@pytest.mark.parametrize('index', [0, 1, 2])
def test_each_local_hypothesis_is_required(bridge, index):
    canonical = lemma52_hopf_scope()
    scope = replace(canonical, hypotheses=tuple(h for i, h in enumerate(canonical.hypotheses) if i != index))
    with pytest.raises(ValueError, match='exact Lemma'):
        reconstruct_lemma52_hopf(bridge, scope=scope)
    with pytest.raises(RegisteredGoalUnresolved):
        reconstruct_statement_proof(scope, bridge, build_lemma52_hopf_provider(bridge))


def test_changed_target_and_foreign_scope_rejected(bridge):
    scope = lemma52_hopf_scope()
    proof = reconstruct_lemma52_hopf(bridge, scope=scope)
    foreign = lemma52_hopf_scope()
    with pytest.raises(UnverifiedProofTree, match='scope mismatch'):
        verify_statement_proof(proof, bridge, scope=foreign)
    root, = proof.roots
    bad = replace(root, conclusion=replace(root.conclusion, rhs=Zero()))
    with pytest.raises(UnverifiedProofTree, match='exact conclusion'):
        verify_statement_proof(StatementProof(scope, (bad,)), bridge, scope=scope)
    with pytest.raises(UnverifiedProofTree, match='matching derivation'):
        verify_statement_proof(StatementProof(scope, (replace(root, premises=root.premises[:1]),)), bridge, scope=scope)


def test_unverified_source_root_rejected(base, tmp_path):
    with pytest.raises((OSError, ValueError)):
        build_lemma52_hopf_bridge(base, root=tmp_path)
