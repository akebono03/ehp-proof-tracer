"""Native group search retains observed roots, prior order and incomplete state."""
from dataclasses import replace

import pytest

from homotopy_groups import FreeCyclicGroup, TodaPrimaryGroup
import phase165_r52_partial_proof as results
import phase165_r55_nk_only_goal as selector
from phase165_r52_r9_shared_math import build_shared_typed_bridge
from phase165_r57_r13_proof_order_catalog import ProofOrderCatalog, ProofOrderRecord
from phase165_r57_r14_recursive_search import search_recursively_in_proof_order
from proof import InferenceRule, PremisePattern, ProofRule, ProofStep, Relation


def _goal(n):
    return Relation(TodaPrimaryGroup(n + 1, n), FreeCyclicGroup('formal-' + str(n)))


def _catalog():
    catalog = ProofOrderCatalog()
    for n in (2, 3, 4):
        catalog.register(ProofOrderRecord(_goal(n), n - 1))
    return catalog


def _native(goal, *, complete=True):
    if not complete:
        return results.ProofResult(
            status=results.ProofSearchStatus.SEARCH_FAILED,
            search_request=goal.lhs, declared_goals=(goal,),
            open_goals=(goal,), diagnostics=('unresolved',),
            structure_status=results.GroupStructureStatus.UNKNOWN,
        )
    given = ProofStep('source', (), ProofRule.GIVEN)
    rule = InferenceRule(name='synthetic', premise_patterns=(PremisePattern(statement_type=str),),
                         conclusion_builder=lambda steps: goal)
    root = ProofStep(conclusion=goal, premises=(given,), rule=ProofRule.INFERENCE,
                     inference_rule=rule)
    return results.ProofResult(
        status=results.ProofSearchStatus.COMPLETE,
        search_request=goal.lhs, declared_goals=(goal,), conclusions=(goal,),
        roots=(root,), recorded_steps=(given, root),
        structure_status=results.GroupStructureStatus.UNKNOWN,
    )


def test_native_recursive_search_passes_exact_predecessor_roots():
    catalog = _catalog()
    seen = {}
    calls = []

    def search(goal, prior, position):
        calls.append(position)
        expected = () if position == 1 else (1,)
        assert tuple(item.order for item in prior) == expected
        if prior:
            assert prior[0].proof.root is seen[1].roots[0]
        result = _native(goal, complete=position != 2)
        seen[position] = result
        return result

    actual = search_recursively_in_proof_order(catalog, _goal(4), search, return_common=True)
    assert actual is seen[3]
    assert calls == [1, 2, 3]
    assert all(record.completed is None for record in catalog._records)


def test_native_recursion_rejects_legacy_or_duplicate_or_wrong_root():
    def legacy(goal, prior, position):
        return results.make_partial_proof_result(
            n=goal.lhs.sphere_dimension, k=1, status=results.ProofSearchStatus.SEARCH_FAILED,
            open_goals=(goal,), diagnostics=('failed',),
        )

    with pytest.raises(TypeError, match='ProofResult'):
        search_recursively_in_proof_order(_catalog(), _goal(4), legacy, return_common=True)

    def duplicate(goal, prior, position):
        result = _native(goal)
        return replace(result, recorded_steps=result.recorded_steps + (replace(result.roots[0]),))

    with pytest.raises(ValueError, match='inferred root'):
        search_recursively_in_proof_order(_catalog(), _goal(4), duplicate, return_common=True)

    def wrong(goal, prior, position):
        return _native(_goal(8))

    with pytest.raises(ValueError, match='registered group target'):
        search_recursively_in_proof_order(_catalog(), _goal(4), wrong, return_common=True)


def test_native_pending_without_goal_never_constructs_legacy(monkeypatch):
    from types import SimpleNamespace
    import phase166_r3af_goal_adapter as goal_adapter

    def forbidden(*args, **kwargs):
        pytest.fail('native path must not construct legacy result')

    monkeypatch.setattr(results.PartialProofResult, '__init__', forbidden)
    monkeypatch.setattr(goal_adapter, 'database_zero_group_goal_candidates', lambda **kwargs: ())
    monkeypatch.setattr(selector, 'registered_group_goal_candidates', lambda *args, **kwargs: ())
    bridge = SimpleNamespace(registry=SimpleNamespace(_assertions={}))
    result = selector.search_group_from_registered_goal(n=3, k=1, bridge=bridge, return_common=True)
    assert isinstance(result, results.ProofResult)
    assert result.status is results.ProofSearchStatus.SEARCH_FAILED
    assert result.search_request == TodaPrimaryGroup(4, 3)
    assert not result.declared_goals and not result.conclusions and not result.roots
    assert result.open_goals == (result.search_request,)


@pytest.fixture(scope='module')
def bridge():
    return build_shared_typed_bridge()


@pytest.mark.parametrize('n,k', [(3, 1), (5, 3), (2, 7), (9, 7)])
def test_real_native_group_search_no_legacy_projection(n, k, bridge, monkeypatch):
    from phase169_r10e4_ordered_db_prior.db_prior import exact_prior_database_result
    import phase165_r52_r2_search_adapter as adapter

    native_results = []
    original = results.ProofResult.__post_init__

    def track(result):
        original(result)
        native_results.append(result)

    def forbidden(*args, **kwargs):
        pytest.fail('native search constructed PartialProofResult')

    monkeypatch.setattr(results.ProofResult, '__post_init__', track)
    monkeypatch.setattr(results.PartialProofResult, '__init__', forbidden)
    monkeypatch.setattr(adapter, 'make_partial_proof_result', forbidden)
    contexts = []
    result = selector.search_group_from_registered_goal(
        n=n, k=k, bridge=bridge, context_sink=contexts.append, return_common=True,
    )
    expected = exact_prior_database_result(n, k)
    assert isinstance(result, results.ProofResult)
    assert result.status is results.ProofSearchStatus.COMPLETE
    assert result.search_request == TodaPrimaryGroup(n + k, n)
    assert len(result.declared_goals) == len(result.conclusions) == len(result.roots) == 1
    assert type(result.conclusions[0]) is type(expected) and result.conclusions[0] == expected
    assert result.declared_goals == result.conclusions
    assert result.roots[0].conclusion is result.conclusions[0]
    assert not result.open_goals and not result.hypothesis_steps and result.source_scope is None
    assert len(contexts) == 1
    assert any(old.recorded_steps is result.recorded_steps and old.roots is result.roots
               and old.declared_goals is result.declared_goals for old in native_results)


def test_native_abstract_sidecar_does_not_promote_named_group(bridge):
    from phase169_r10e4_ordered_db_prior.db_prior import exact_prior_database_result
    from phase173_r4_r15r8_public_abstract_sidecar.attach import attach_certified_abstract_structure

    goal = exact_prior_database_result(4, 31)
    base = _native(goal, complete=False)
    result = attach_certified_abstract_structure(base, n=4, k=31, goal=goal, bridge=bridge)
    assert isinstance(result, results.ProofResult)
    assert result.abstract_structure is not None
    assert result.abstract_structure.invariant_summands == (('finite', 2),) * 8
    assert result.status is base.status and result.structure_status is base.structure_status
    assert result.search_request is base.search_request
    assert result.declared_goals is base.declared_goals and result.open_goals is base.open_goals
    assert result.recorded_steps is base.recorded_steps and result.diagnostics is base.diagnostics
    assert not result.roots and not result.conclusions
