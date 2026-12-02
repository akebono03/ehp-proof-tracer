"""Exact mathematical type admission through both active source screens."""
from dataclasses import dataclass, make_dataclass

import pytest

from homotopy_groups import TodaPrimaryGroup, TodaPrimaryGroupZeroStatement
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r12_r15_toda51 import Toda51BelowDiagonalZeroStatement
from phase165_r12_r20_eta_definition import TodaEtaFamilyGeneralDefinition
from phase165_r52_r16_web_citation_gate import screen_shared_proof_context
from phase169_r10e2_unpositioned_citation.source_first import (
    screen_independent_sources_for_derived_goal,
)
from phase180_mathematical_statement_eligibility import (
    mathematical_statement_allows, mathematical_statement_types,
)
from proof import ProofRule, ProofStep, Relation
from toda_literature_statement_boundary import (
    TodaFixedStatementComponent, TodaLiteratureStatementRole,
)
from unified_statement_registry import (
    AssertionEntry, AssertionKind, LiteratureEntry, ReferenceKind,
    UnifiedStatementRegistry,
)


@dataclass(frozen=True)
class ForeignRecord:
    name: str


@dataclass(frozen=True)
class UnapprovedZeroSubclass(TodaPrimaryGroupZeroStatement):
    pass


def spoofed_zero():
    cls = make_dataclass('TodaPrimaryGroupZeroStatement', [('group', object)], frozen=True)
    cls.__module__ = TodaPrimaryGroupZeroStatement.__module__
    cls.__qualname__ = TodaPrimaryGroupZeroStatement.__qualname__
    return cls(TodaPrimaryGroup(7, 4))


def fixture(content, kind=AssertionKind.STATEMENT):
    registry = UnifiedStatementRegistry()
    goal = TodaPrimaryGroupZeroStatement(TodaPrimaryGroup(9, 3))
    registry.add_reference(LiteratureEntry('target-ref', ReferenceKind.EQUATION,
        'fixture:target', 'fixture-doc', 20, publication_order_domain="fixture-order"))
    registry.add_assertion(AssertionEntry('target', 'target-ref', AssertionKind.STATEMENT,
        goal, component_position=1))
    registry.add_reference(LiteratureEntry('source-ref', ReferenceKind.EQUATION,
        'fixture:source', 'fixture-doc', 10, publication_order_domain="fixture-order"))
    registry.add_assertion(AssertionEntry('source', 'source-ref', kind, content,
        component_position=1, defined_symbol='eta_n' if kind is AssertionKind.DEFINITION else None))
    return RegistryBridgeResult(registry, (), ()), goal


def screen(bridge, goal, mode):
    if mode == 'positioned':
        return screen_shared_proof_context(bridge, goal=goal, citing_assertion_id='target',
            explicit_publication_target=True)
    return screen_independent_sources_for_derived_goal(bridge, goal=goal)


@pytest.mark.parametrize('mode', ('positioned', 'derived'))
@pytest.mark.parametrize('case, expected', (
    ('zero', True), ('relation', True), ('definition', True),
    ('foreign', False), ('same_name_and_module', False), ('subclass', False),
    ('class_object', False), ('metadata', False), ('proof_step', False),
    ('string', False), ('literature_entry', False),
))
def test_exact_type_admission(mode, case, expected):
    group = TodaPrimaryGroup(7, 4)
    zero = TodaPrimaryGroupZeroStatement(group)
    values = {
        'zero': zero,
        'relation': Relation(group, group),
        'definition': TodaEtaFamilyGeneralDefinition(),
        'foreign': ForeignRecord('not a mathematical statement'),
        'same_name_and_module': spoofed_zero(),
        'subclass': UnapprovedZeroSubclass(group),
        'class_object': TodaPrimaryGroupZeroStatement,
        'metadata': TodaFixedStatementComponent('fixture:source', 'fixture',
            TodaLiteratureStatementRole.OTHER, 1, None, True),
        'proof_step': ProofStep(zero, (), ProofRule.GIVEN),
        'string': 'not a mathematical statement',
        'literature_entry': LiteratureEntry('meta', ReferenceKind.EQUATION,
            'fixture:meta', 'fixture-doc', 5),
    }
    value = values[case]
    kind = AssertionKind.DEFINITION if case == 'definition' else AssertionKind.STATEMENT
    bridge, goal = fixture(value, kind)
    before = tuple(bridge.registry._assertions.items())
    assert mathematical_statement_allows(value) is expected
    selected = screen(bridge, goal, mode)
    assert tuple(link.assertion_id for link in selected.proof_links) == (('source',) if expected else ())
    assert selected.registry is bridge.registry
    assert tuple(bridge.registry._assertions.items()) == before
    assert not bridge.proof_links


@pytest.mark.parametrize('case, expected', (
    ('valid_schema', {'schema'}), ('foreign_schema', {'source'}),
    ('missing_source_id', {'source'}), ('depends_on_target', {'source'}),
))
def test_schema_suppression_requires_all_active_guards(monkeypatch, case, expected):
    import phase165_r57_r20_general_specialization as specialization

    concrete = TodaPrimaryGroupZeroStatement(TodaPrimaryGroup(7, 4))
    bridge, goal = fixture(concrete)
    registry = bridge.registry
    schema = ForeignRecord('schema') if case == 'foreign_schema' else Toda51BelowDiagonalZeroStatement()
    registry.add_reference(LiteratureEntry('schema-ref', ReferenceKind.EQUATION,
        'fixture:source', None if case == 'missing_source_id' else 'fixture-doc', 10, publication_order_domain="fixture-order"))
    registry.add_assertion(AssertionEntry('schema', 'schema-ref', AssertionKind.STATEMENT,
        schema, component_position=1, dependencies=('target',) if case == 'depends_on_target' else ()))
    monkeypatch.setattr(specialization, 'specialize_typed_statement',
        lambda a, b: () if a is schema and b is concrete else None)
    # The last two cases use an admitted mathematical type, so these tests
    # still exercise the R8R5 and R8R6 guards independently of the new guard.
    assert mathematical_statement_allows(schema) is (case != 'foreign_schema')
    selected = screen(bridge, goal, 'positioned')
    assert {link.assertion_id for link in selected.proof_links} == expected


def test_catalog_contains_distinct_class_objects():
    types = mathematical_statement_types()
    assert len(types) == len({id(cls) for cls in types}) == 28
    assert all(isinstance(cls, type) for cls in types)
    assert not mathematical_statement_allows(ForeignRecord('arbitrary'))
    assert not mathematical_statement_allows(spoofed_zero())
