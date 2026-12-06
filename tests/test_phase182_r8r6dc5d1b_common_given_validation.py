"""Shared GIVEN authentication, using synthetic typed rules only in fixtures."""
from dataclasses import replace

import pytest

from homotopy_groups import TodaPrimaryGroup, TodaPrimaryGroupZeroStatement
from phase165_r52_partial_proof import (
    GroupStructureStatus, ProofResult, ProofSearchStatus, make_partial_proof_result,
)
import phase168_r3_41p13_trust_boundary.verification as verification
from proof import ProofRule, ProofStep
from statement_proof_scope import reconstruct_statement_proof, verify_statement_proof
from tests.test_phase182_r3_statement_scope import (
    S, add_source, catalog, provider, rule, scope,
)


def group_fixture(bridge, leaf, *, native):
    # Synthetic typed inference; this is not an admitted mathematical theorem.
    goal = TodaPrimaryGroupZeroStatement(TodaPrimaryGroup(10, 5))
    root = ProofStep(goal, (leaf,), ProofRule.INFERENCE,
                     inference_rule=rule(goal, (leaf.conclusion,)))
    if native:
        return ProofResult(status=ProofSearchStatus.COMPLETE,
                           search_request=goal.group, declared_goals=(goal,),
                           conclusions=(goal,), roots=(root,), recorded_steps=(leaf, root),
                           structure_status=GroupStructureStatus.KNOWN)
    return make_partial_proof_result(n=5, k=5, status=ProofSearchStatus.COMPLETE,
                                     proven_steps=(leaf, root), conclusion=goal)


def test_common_fixed_candidate_requires_exact_unique_leaf():
    leaf = ProofStep(S, (), ProofRule.GIVEN)
    copy = replace(leaf)
    assert copy == leaf and copy is not leaf
    assert verification.authenticate_given(leaf, lambda g: (leaf,))
    assert not verification.authenticate_given(copy, lambda g: (leaf,))
    assert not verification.authenticate_given(leaf, lambda g: ())
    assert not verification.authenticate_given(leaf, lambda g: (leaf, leaf))
    assert not verification.authenticate_given(leaf, lambda g: (leaf, copy))


@pytest.mark.parametrize('invalid', ('hypothesis', 'inference', 'premises', 'not_step'))
def test_non_given_or_non_leaf_is_never_authenticated(invalid):
    leaf = ProofStep(S, (), ProofRule.GIVEN)
    bad = {'hypothesis': replace(leaf, rule=ProofRule.HYPOTHESIS),
           'inference': replace(leaf, rule=ProofRule.INFERENCE),
           'premises': replace(leaf, premises=(leaf,)), 'not_step': S}[invalid]
    def forbidden(*args):
        pytest.fail('invalid leaf reached an evidence policy')
    assert not verification.authenticate_given(bad, forbidden, db_auth=forbidden)


def test_optional_db_policy_is_independent_and_never_implicit():
    leaf = ProofStep(S, (), ProofRule.GIVEN)
    calls = []
    def db(candidate):
        calls.append(candidate)
        return candidate == leaf
    def forbidden(goal):
        pytest.fail('independently authenticated DB evidence does not need a fixed link')
    assert verification.authenticate_given(replace(leaf), forbidden, db_auth=db)
    assert len(calls) == 1
    assert not verification.authenticate_given(leaf, lambda g: ())
    assert verification.authenticate_given(leaf, lambda g: (leaf,), db_auth=lambda s: False)
    assert not verification.authenticate_given(replace(leaf), lambda g: (leaf,), db_auth=lambda s: False)


@pytest.mark.parametrize('native', (False, True))
@pytest.mark.parametrize('derived', (False, True))
def test_group_verifier_rejects_equal_copies_and_ambiguous_sources(native, derived):
    bridge = catalog()
    leaf = bridge.proof_links[0].step
    policy = dict(citing_assertion_id=None, derived_target_without_citing_id=True) if derived else dict(citing_assertion_id='target')
    assert verification.verify_proof_tree_for_narrative(group_fixture(bridge, leaf, native=native), bridge, **policy) == (1, 1)
    copy = replace(leaf)
    with pytest.raises(verification.UnverifiedProofTree, match='GIVEN'):
        verification.verify_proof_tree_for_narrative(group_fixture(bridge, copy, native=native), bridge, **policy)
    result = group_fixture(bridge, leaf, native=native)
    duplicated = replace(bridge, proof_links=bridge.proof_links * 2)
    with pytest.raises(verification.UnverifiedProofTree, match='GIVEN'):
        verification.verify_proof_tree_for_narrative(result, duplicated, **policy)
    ambiguous = add_source(bridge, 'second-source', 'prior', S)
    with pytest.raises(verification.UnverifiedProofTree, match='GIVEN'):
        verification.verify_proof_tree_for_narrative(result, ambiguous, **policy)


def test_existing_group_publication_order_is_not_relaxed():
    bridge = catalog()
    later = add_source(bridge, 'later-source', 'later', S)
    leaf = later.proof_links[-1].step
    with pytest.raises(verification.UnverifiedProofTree, match='GIVEN'):
        verification.verify_proof_tree_for_narrative(group_fixture(later, leaf, native=True), later, citing_assertion_id='target')


def test_both_verifiers_call_common_authentication(monkeypatch):
    original = verification.authenticate_given
    calls = []
    def observe(step, fixed_candidates, **kwargs):
        calls.append((step, kwargs.get('db_auth')))
        return original(step, fixed_candidates, **kwargs)
    monkeypatch.setattr(verification, 'authenticate_given', observe)
    bridge, task = catalog(), scope()
    leaf = bridge.proof_links[0].step
    group = group_fixture(bridge, leaf, native=True)
    assert verification.verify_proof_tree_for_narrative(group, bridge, citing_assertion_id='target') == (1, 1)
    assert len(calls) == 1 and calls[0][0] is leaf and callable(calls[0][1])
    calls.clear()
    result = reconstruct_statement_proof(task, bridge, provider, return_common=True)
    assert verify_statement_proof(result, bridge, scope=task) == (3, 1)
    assert len(calls) == 2 and all(s is leaf and db is None for s, db in calls)


def test_scoped_ambiguity_still_fails_and_db_never_enabled(monkeypatch):
    from phase169_r10e4_ordered_db_prior import db_prior
    bridge, task = catalog(), scope()
    result = reconstruct_statement_proof(task, bridge, provider, return_common=True)
    def forbidden(*args, **kwargs):
        pytest.fail('scoped verification must not call DB authentication')
    monkeypatch.setattr(db_prior, 'verified_db_step', forbidden)
    assert verify_statement_proof(result, bridge, scope=task) == (3, 1)
    ambiguous = add_source(bridge, 'second-source', 'prior', S)
    with pytest.raises(verification.UnverifiedProofTree, match='GIVEN'):
        verify_statement_proof(result, ambiguous, scope=task)
