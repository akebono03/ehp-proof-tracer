"""Shared dependency closure; preserve each existing evidence policy."""
from dataclasses import replace

import pytest

import phase180_dependency_integrity as dependency
import statement_proof_scope as scoped
from phase163_r4_registry_bridge import RegistryBridgeResult
from tests.test_phase182_r3_statement_scope import A, B, S, Claim, catalog, scope
from unified_statement_registry import (
    AssertionEntry, AssertionKind, AssertionOrigin, LiteratureEntry, ReferenceKind,
)


def graph(edges, *, changed=None):
    bridge = catalog()
    registry = bridge.registry
    registry.add_reference(LiteratureEntry('alias-ref', ReferenceKind.LEMMA, 'target',
        publication_position=1, publication_order_domain='fixture'))
    registry.add_reference(LiteratureEntry('other-domain', ReferenceKind.LEMMA, 'other',
        publication_position=1, publication_order_domain='foreign'))
    for key, deps in edges.items():
        entry = AssertionEntry(key, 'prior', AssertionKind.STATEMENT,
                               Claim(key), dependencies=deps)
        if changed and key in changed:
            entry = replace(entry, **changed[key])
        registry.add_assertion(entry)
    return bridge


@pytest.mark.parametrize('edges,expected', [
    ({'start': ()}, True),
    ({'start': ('leaf',), 'leaf': ()}, True),
    ({'start': ('left', 'right'), 'left': ('leaf',), 'right': ('leaf',), 'leaf': ()}, True),
    ({'start': ('leaf', 'leaf'), 'leaf': ()}, True),
    ({'start': ('absent',)}, False),
    ({'start': ('leaf',), 'leaf': ('absent',)}, False),
    ({'start': ('leaf',), 'leaf': ('start',)}, False),
    ({'start': ('target',)}, False),
    ({'start': (), 'unrelated': ('absent',)}, True),
    ({'start': (), 'left': ('right',), 'right': ('left',)}, True),
])
def test_common_graph_rules(edges, expected):
    bridge = graph(edges)
    entry = bridge.registry.assertion('start')
    before = tuple(bridge.registry._assertions.items())
    assert dependency.dependency_integrity_allows(bridge, entry, goal=A,
        citing_assertion_id='target') is expected
    assert scope().source_allowed(bridge, 'start') is expected
    assert tuple(bridge.registry._assertions.items()) == before


@pytest.mark.parametrize('changes,group_expected', [
    ({'content': A}, False),
    ({'content': B}, True),
    ({'reference_id': 'target'}, True),
    ({'reference_id': 'later'}, True),
    ({'reference_id': 'alias-ref'}, True),
    ({'reference_id': 'other-domain'}, True),
    ({'origin': AssertionOrigin.SOURCE_ARCHIVE}, True),
    ({'origin': AssertionOrigin.PROOF_INTERNAL}, True),
])
def test_scope_keeps_stricter_policy_at_every_dependency(changes, group_expected):
    bridge = graph({'start': ('leaf',), 'leaf': ()}, changed={'leaf': changes})
    assert dependency.dependency_integrity_allows(bridge, bridge.registry.assertion('start'),
        goal=A, citing_assertion_id='target') is group_expected
    assert not scope().source_allowed(bridge, 'start')
    assert not scope().source_allowed(bridge, 'leaf')


def test_shared_graph_called_by_both_entry_points(monkeypatch):
    bridge = graph({'start': ('leaf',), 'leaf': ()})
    real = dependency.dependency_closure_allows
    calls = []
    def observe(bridge, assertion_id, **kwargs):
        calls.append((assertion_id, kwargs))
        return real(bridge, assertion_id, **kwargs)
    monkeypatch.setattr(dependency, 'dependency_closure_allows', observe)
    monkeypatch.setattr(scoped, 'dependency_closure_allows', observe)
    assert dependency.dependency_integrity_allows(bridge, bridge.registry.assertion('start'),
        goal=A, citing_assertion_id='target')
    assert scope().source_allowed(bridge, 'start')
    assert [key for key, _ in calls] == ['start', 'start']
    assert calls[0][1]['forbidden_goals'] == (A,)
    assert calls[1][1]['forbidden_goals'] == (A, B)
    assert 'entry_allowed' not in calls[0][1]
    assert callable(calls[1][1]['entry_allowed'])


def test_diamond_policy_checks_each_entry_once_and_no_cross_call_cache():
    bridge = graph({'start': ('left', 'right'), 'left': ('leaf',),
                    'right': ('leaf',), 'leaf': ()})
    calls = []
    def allow(entry):
        calls.append(entry.assertion_id)
        return True
    assert dependency.dependency_closure_allows(bridge, 'start', forbidden_goals=(), entry_allowed=allow)
    assert calls == ['start', 'left', 'leaf', 'right']
    assert not dependency.dependency_closure_allows(bridge, 'start', forbidden_goals=(),
        entry_allowed=lambda entry: entry.assertion_id != 'leaf')


def test_missing_root_and_missing_reference_are_denied():
    bridge = graph({'start': ('leaf',), 'leaf': ()})
    assert not scope().source_allowed(bridge, 'missing')
    # The group graph guard intentionally does not inspect reference metadata.
    registry = bridge.registry
    registry._assertions['leaf'] = replace(registry.assertion('leaf'), reference_id='missing')
    assert dependency.dependency_integrity_allows(bridge, registry.assertion('start'), goal=A)
    assert not scope().source_allowed(bridge, 'start')


def test_deep_dependency_chain_uses_iterative_shared_traversal():
    size = 1500
    edges = {f'node-{i}': (f'node-{i+1}',) if i+1 < size else () for i in range(size)}
    bridge = graph(edges)
    assert dependency.dependency_integrity_allows(bridge, bridge.registry.assertion('node-0'), goal=A)
    assert scope().source_allowed(bridge, 'node-0')


def test_forbidden_goals_require_exact_type():
    bridge = graph({'start': ()}, changed={'start': {'content': True}})
    assert dependency.dependency_closure_allows(bridge, 'start', forbidden_goals=(1,))
    assert not dependency.dependency_closure_allows(bridge, 'start', forbidden_goals=(1, True))
