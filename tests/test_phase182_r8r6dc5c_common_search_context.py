"""Common source dispatch and existing per-search evidence capabilities."""
from dataclasses import replace

import pytest

import phase165_r3_recursive_search as search
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r52_r17_internal_dependency import CompletedInternalProof
from phase176_r3r46r1_prior_group_availability import pruning
from proof import ProofRule, ProofStep
from statement_proof_scope import reconstruct_statement_proof, verify_statement_proof
from tests.test_phase182_r3_statement_scope import A, B, H, S, Claim, add_source, catalog, provider, rule, scope
from unified_statement_registry import AssertionEntry, AssertionKind, LiteratureEntry, ProofStepLink, ReferenceKind, UnifiedStatementRegistry


def positioned_catalog():
    registry = UnifiedStatementRegistry()
    for key, position in (('prior', 1), ('target', 2), ('later', 3)):
        registry.add_reference(LiteratureEntry(
            key, ReferenceKind.LEMMA, key, source_id='fixture',
            publication_position=position, publication_order_domain='fixture',
        ))
    registry.add_assertion(AssertionEntry(
        'target', 'target', AssertionKind.STATEMENT, A,
    ))
    registry.add_assertion(AssertionEntry(
        'source', 'prior', AssertionKind.STATEMENT, S,
        available_after_position=1,
    ))
    given = ProofStep(S, (), ProofRule.GIVEN)
    return RegistryBridgeResult(registry, (), (ProofStepLink('source', step=given),))


@pytest.mark.parametrize('mode', pruning.TYPED_MODES)
def test_search_and_pruning_share_the_same_source_dispatch(monkeypatch, mode):
    bridge = positioned_catalog()
    source = bridge.proof_links[0].step
    real = search.registered_source_steps
    calls = []

    def observe(bridge_arg, goal, citing_assertion_id, **kwargs):
        calls.append((bridge_arg is bridge, goal, citing_assertion_id, kwargs))
        return real(bridge_arg, goal, citing_assertion_id, **kwargs)

    monkeypatch.setattr(search, 'registered_source_steps', observe)
    assert search.reconstruct_registered_goal(
        S, bridge, 'target', lambda _: pytest.fail('source must precede expansion'),
        lookup_mode=mode,
    ) is source
    candidates = pruning.fixed_steps(bridge, S, 'target', mode, ())
    assert len(candidates) == 1 and candidates[0] is source
    assert calls == [(True, S, 'target', {
        'lookup_mode': mode, 'verified_assertion_ids': (),
    })] * 2


def test_publication_dispatch_preserves_order_and_source_errors():
    bridge = add_source(positioned_catalog(), 'later-source', 'later', S)
    bridge = add_source(bridge, 'second-source', 'prior', S)
    source, _, second = (link.step for link in bridge.proof_links)
    candidates = pruning.fixed_steps(bridge, S, 'target', 'typed_reference_publication', ())
    assert len(candidates) == 2
    assert candidates[0] is source and candidates[1] is second
    with pytest.raises(search.RegisteredGoalUnresolved, match='ambiguous registered direct references'):
        search.reconstruct_registered_goal(S, bridge, 'target', lambda _: (),
                                           lookup_mode='typed_reference_publication')
    wrong = replace(source, conclusion=Claim('wrong'))
    broken = replace(bridge, proof_links=(ProofStepLink('source', step=wrong),) + bridge.proof_links[1:])
    with pytest.raises(ValueError, match='ordered reference has inconsistent ProofStep'):
        pruning.fixed_steps(broken, S, 'target', 'typed_reference_publication', ())


def test_pruning_does_not_enable_legacy_or_unknown_lookup(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail('non-typed pruning must not consult source dispatch')

    monkeypatch.setattr(search, 'registered_source_steps', forbidden)
    for mode in ('legacy', 'unknown'):
        assert pruning.fixed_steps(catalog(), S, 'target', mode, ()) == ()


def test_scoped_search_does_not_use_unreviewed_prior_capabilities(monkeypatch):
    from phase169_r10e4_ordered_db_prior import db_prior
    import phase169_r3n_prior_result_alias as alias
    import phase165_r52_r17_internal_dependency as internal

    def forbidden(*args, **kwargs):
        pytest.fail('unreviewed unscoped capability used in a statement scope')

    monkeypatch.setattr(search, 'registered_source_steps', forbidden)
    monkeypatch.setattr(db_prior, 'admitted_db_step', forbidden)
    monkeypatch.setattr(alias, 'resolve_prior_result_alias_step', forbidden)
    monkeypatch.setattr(internal, 'find_reusable_internal_proof', forbidden)
    monkeypatch.setattr(pruning, 'contradiction_witness', forbidden)
    bridge, task = catalog(), scope()
    result = reconstruct_statement_proof(task, bridge, provider, return_common=True)
    assert result.roots[0].premises[0] is task.hypothesis_step(H)
    assert result.roots[0].premises[1] is bridge.proof_links[0].step
    assert verify_statement_proof(result, bridge, scope=task) == (3, 1)


@pytest.mark.parametrize('mode', ('legacy', 'typed_reference_publication'))
def test_internal_reuse_keeps_original_priority(monkeypatch, mode):
    bridge = catalog()
    source = bridge.proof_links[0].step
    internal = ProofStep(S, (), ProofRule.INFERENCE, inference_rule=rule(S, ()))

    def lookup(bridge_arg, goal, citing_assertion_id, **kwargs):
        return (source,) if goal == S else ()

    monkeypatch.setattr(search, 'registered_source_steps', lookup)
    root = search.reconstruct_registered_goal(
        A, bridge, 'target',
        lambda goal: (search.GoalExpansion(rule(A, (S,)), (S,)),) if goal == A else (),
        lookup_mode=mode, completed_internal_proofs=(CompletedInternalProof(internal),),
    )
    assert root.premises[0] is (internal if mode == 'legacy' else source)


@pytest.mark.parametrize('source_goal', (S, H))
def test_source_bound_obligation_preserves_given_only_policy(source_goal):
    bridge, task = catalog(), scope()
    bound = search.SourceBoundGoal(B, source_goal)
    def expand(goal):
        if goal == A:
            return (search.GoalExpansion(rule(A, (B,)), (bound,)),)
        if goal == B:
            return (search.GoalExpansion(rule(B, (source_goal,)), (source_goal,)),)
        return ()

    if source_goal == H:
        with pytest.raises(search.RegisteredGoalUnresolved, match='found 0'):
            search.reconstruct_registered_goal(
                A, bridge, 'target', expand,
                lookup_mode='typed_reference_publication', statement_scope=task,
            )
    else:
        root = search.reconstruct_registered_goal(
            A, bridge, 'target', expand,
            lookup_mode='typed_reference_publication', statement_scope=task,
        )
        derived = root.premises[0]
        assert derived.rule is ProofRule.INFERENCE and derived.conclusion == B
        assert derived.premises[0] is bridge.proof_links[0].step
