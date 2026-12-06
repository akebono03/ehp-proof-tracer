"""Shared linked-GIVEN lookup: same record identity, distinct evidence policies."""
from dataclasses import replace

import pytest

from phase165_r2_registry_lookup import linked_fixed_given_steps
from phase165_r3_recursive_search import (
    RegisteredGoalUnresolved, _typed_reference_steps, reconstruct_registered_goal,
)
from proof import ProofRule, ProofStep
from tests.test_phase182_r3_statement_scope import A, S, Claim, add_source, catalog, scope
from unified_statement_registry import ProofStepLink


def test_shared_lookup_preserves_original_given_identity(monkeypatch):
    import phase165_r2_registry_lookup as lookup
    import phase165_r3_recursive_search as engine

    bridge, task = catalog(), scope()
    source = bridge.proof_links[0].step
    calls = []
    real = lookup.linked_fixed_given_steps

    def observe(bridge_arg, goal, **kwargs):
        assert bridge_arg is bridge and goal == S
        calls.append(kwargs)
        return real(bridge_arg, goal, **kwargs)

    monkeypatch.setattr(lookup, 'linked_fixed_given_steps', observe)
    monkeypatch.setattr(engine, 'linked_fixed_given_steps', observe)

    def unexpected_provider(goal):
        pytest.fail('direct eligible source must precede expansion')

    assert engine._typed_reference_steps(bridge, S)[0] is source
    assert engine.reconstruct_registered_goal(
        S, bridge, 'target', unexpected_provider,
        lookup_mode='typed_reference_publication',
    ) is source
    assert task.given_steps(bridge, S)[0] is source
    assert len(calls) == 3
    assert calls[0] == {}
    assert callable(calls[1]['source_allowed'])
    assert callable(calls[2]['source_allowed'])
    assert callable(calls[2]['step_allowed'])


def test_registry_order_and_direct_citation_ambiguity_preserved():
    bridge = add_source(catalog(), 'second-source', 'prior', S)
    first, second = (link.step for link in bridge.proof_links)
    candidates = linked_fixed_given_steps(bridge, S)
    assert len(candidates) == 2
    assert candidates[0] is first and candidates[1] is second
    scoped = scope().given_steps(bridge, S)
    assert len(scoped) == 2
    assert scoped[0] is first and scoped[1] is second
    with pytest.raises(RegisteredGoalUnresolved, match='ambiguous registered direct references'):
        reconstruct_registered_goal(S, bridge, 'target', lambda _: (),
                                    lookup_mode='typed_reference_publication')


@pytest.mark.parametrize('kind', ('missing', 'repository_only', 'multiple'))
def test_missing_or_multiply_linked_assertions_remain_unavailable(kind):
    bridge = catalog()
    if kind == 'missing':
        links = ()
    elif kind == 'repository_only':
        links = (ProofStepLink('source', repository_key='not-a-proof-step'),)
    else:
        links = bridge.proof_links * 2
    bridge = replace(bridge, proof_links=links)
    assert linked_fixed_given_steps(bridge, S) == ()
    assert _typed_reference_steps(bridge, S) == ()
    assert scope().given_steps(bridge, S) == ()
    with pytest.raises(RegisteredGoalUnresolved):
        reconstruct_registered_goal(S, bridge, 'target', lambda _: (),
                                    lookup_mode='typed_reference_publication')


def test_publication_and_scope_keep_their_original_eligibility():
    later = Claim('later source')
    dependent = Claim('explicit dependency on target')
    bridge = add_source(catalog(), 'later-source', 'later', later)
    bridge = add_source(bridge, 'dependent-source', 'prior', dependent, ('target',))
    # This fixture is intentionally unscreened. Direct typed lookup assumes a
    # pre-screened registry; the positioned mode still enforces chronology.
    assert _typed_reference_steps(bridge, later)[0] is bridge.proof_links[1].step
    with pytest.raises(RegisteredGoalUnresolved):
        reconstruct_registered_goal(later, bridge, 'target', lambda _: (),
                                    lookup_mode='typed_reference_publication')
    task = scope()
    assert task.given_steps(bridge, later) == ()
    assert task.given_steps(bridge, dependent) == ()
    bridge = add_source(bridge, 'direct-conclusion', 'prior', A)
    assert task.given_steps(bridge, A) == ()


def test_inconsistent_proof_links_keep_original_error_contract():
    bridge = catalog()
    wrong = ProofStep(Claim('not the registered conclusion'), (), ProofRule.GIVEN)
    bridge = replace(bridge, proof_links=(ProofStepLink('source', step=wrong),))
    with pytest.raises(ValueError, match='typed Reference proof link is inconsistent'):
        _typed_reference_steps(bridge, S)
    with pytest.raises(ValueError, match='ordered reference has inconsistent ProofStep'):
        reconstruct_registered_goal(S, bridge, 'target', lambda _: (),
                                    lookup_mode='typed_reference_publication')
    with pytest.raises(ValueError, match='invalid scoped source proof link'):
        scope().given_steps(bridge, S)
