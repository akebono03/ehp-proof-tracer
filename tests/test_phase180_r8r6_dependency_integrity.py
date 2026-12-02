"""Focused dependency guards through the two active source screens."""
from dataclasses import dataclass

import pytest

from homotopy_groups import TodaPrimaryGroup, TodaPrimaryGroupZeroStatement
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r52_r16_web_citation_gate import screen_shared_proof_context
from phase169_r10e2_unpositioned_citation.source_first import (
    screen_independent_sources_for_derived_goal,
)
from unified_statement_registry import (
    AssertionEntry, AssertionKind, LiteratureEntry, ReferenceKind,
    UnifiedStatementRegistry,
)


def make_fixture(edges, *, alias=False):
    registry = UnifiedStatementRegistry()
    goal = TodaPrimaryGroupZeroStatement(TodaPrimaryGroup(9, 3))
    for index, (identifier, dependencies) in enumerate(edges.items(), 1):
        content = (goal if identifier == 'target' or (alias and identifier == 'alias')
                   else TodaPrimaryGroupZeroStatement(TodaPrimaryGroup(20 + index, 4)))
        ref = identifier + '-ref'
        registry.add_reference(LiteratureEntry(ref, ReferenceKind.EQUATION,
            'fixture:' + identifier, 'fixture-doc', 100 if identifier == 'target' else index, publication_order_domain="fixture-order"))
        registry.add_assertion(AssertionEntry(identifier, ref, AssertionKind.STATEMENT,
            content, component_position=1, dependencies=dependencies))
    return RegistryBridgeResult(registry, (), ()), goal


def selected_ids(bridge, goal, mode):
    if mode == 'positioned':
        selected = screen_shared_proof_context(bridge, goal=goal,
            citing_assertion_id='target', explicit_publication_target=True)
    else:
        selected = screen_independent_sources_for_derived_goal(bridge, goal=goal)
    assert selected.registry is bridge.registry
    assert selected.records == bridge.records
    assert not bridge.proof_links
    return {link.assertion_id for link in selected.proof_links}


@pytest.mark.parametrize('mode', ('positioned', 'derived'))
@pytest.mark.parametrize('case, edges, expected', (
    ('no_dependencies', {'source': ()}, True),
    ('valid_chain', {'source': ('middle',), 'middle': ('leaf',), 'leaf': ()}, True),
    ('valid_diamond', {'source': ('left', 'right'), 'left': ('leaf',), 'right': ('leaf',), 'leaf': ()}, True),
    ('duplicate_dependency', {'source': ('leaf', 'leaf'), 'leaf': ()}, True),
    ('direct_target', {'source': ('target',)}, False),
    ('indirect_target', {'source': ('middle',), 'middle': ('target',)}, False),
    ('target_alias', {'source': ('alias',), 'alias': ()}, False),
    ('direct_missing', {'source': ('absent',)}, False),
    ('indirect_missing', {'source': ('middle',), 'middle': ('absent',)}, False),
    ('cycle', {'source': ('left',), 'left': ('right',), 'right': ('left',)}, False),
    ('unrelated_missing', {'source': (), 'unrelated': ('absent',)}, True),
    ('unrelated_cycle', {'source': (), 'left': ('right',), 'right': ('left',)}, True),
))
def test_dependency_closure_in_both_screens(mode, case, edges, expected):
    bridge, goal = make_fixture({'target': (), **edges}, alias=case == 'target_alias')
    before = tuple(bridge.registry._assertions.items())
    assert ('source' in selected_ids(bridge, goal, mode)) is expected
    assert tuple(bridge.registry._assertions.items()) == before


@dataclass(frozen=True)
class FixtureSchema:
    name: str


def test_dependency_rejected_schema_does_not_suppress_concrete(monkeypatch):
    import phase165_r57_r20_general_specialization as specialization

    bridge, goal = make_fixture({'target': (), 'source': ()})
    registry = bridge.registry
    source = registry.assertion('source')
    schema = FixtureSchema('synthetic schema')
    registry.add_assertion(AssertionEntry('schema', source.reference_id,
        AssertionKind.STATEMENT, schema, component_position=1, dependencies=('target',)))
    monkeypatch.setattr(specialization, 'specialize_typed_statement',
        lambda a, b: () if a == schema and b == source.content else None)
    assert selected_ids(bridge, goal, 'positioned') == {'source'}


def test_positioned_citing_id_is_checked_even_when_goal_is_specialized():
    bridge, goal = make_fixture({'target': (), 'source': ('target',)})
    specialized_goal = TodaPrimaryGroupZeroStatement(TodaPrimaryGroup(10, 3))
    assert 'source' not in selected_ids(bridge, specialized_goal, 'positioned')
