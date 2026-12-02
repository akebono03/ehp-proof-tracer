"""Regressions for complete group claims and independent auxiliary facts."""
import pytest
from expression import GeneratorSymbol, HomotopyElement, ScalarSum, ScalarSymbol, Zero
from homotopy_groups import (
    DirectSumGroup, FiniteCyclicGroup, FreeCyclicGroup, PrimaryComponent,
    TodaPrimaryGroup, TodaPrimaryGroupZeroStatement, TodaSuspensionMap,
)
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r14_r6_generic_iso import GeneratorImage
from phase165_r52_r16_web_citation_gate import screen_shared_proof_context
from phase169_r10e2_unpositioned_citation.source_first import screen_independent_sources_for_derived_goal
from phase180_same_target_group_policy import same_target_group_allows
from proof import Relation, RelationType
from unified_statement_registry import (
    AssertionEntry, AssertionKind, LiteratureEntry, ReferenceKind, UnifiedStatementRegistry,
)


def fixture(goal, sources):
    registry = UnifiedStatementRegistry()
    registry.add_reference(LiteratureEntry('target-ref', ReferenceKind.EQUATION,
        'fixture:target', 'fixture-doc', 20, publication_order_domain="fixture-order"))
    registry.add_assertion(AssertionEntry('target', 'target-ref', AssertionKind.STATEMENT,
        goal, component_position=1))
    for index, (identifier, value) in enumerate(sources.items(), 1):
        reference_id = identifier + '-ref'
        registry.add_reference(LiteratureEntry(reference_id, ReferenceKind.EQUATION,
            'fixture:source', 'fixture-doc', 10, publication_order_domain="fixture-order"))
        registry.add_assertion(AssertionEntry(identifier, reference_id, AssertionKind.STATEMENT,
            value, component_position=index))
    return RegistryBridgeResult(registry, (), ())


def selected_ids(bridge, goal, mode):
    if mode == 'positioned':
        result = screen_shared_proof_context(bridge, goal=goal,
            citing_assertion_id='target', explicit_publication_target=True)
    else:
        result = screen_independent_sources_for_derived_goal(bridge, goal=goal)
    assert result.registry is bridge.registry and result.records == bridge.records
    assert not bridge.proof_links
    return tuple(link.assertion_id for link in result.proof_links)


def claims():
    group = TodaPrimaryGroup(5, 4)
    other_group = TodaPrimaryGroup(6, 5)
    g = HomotopyElement('η_4', 4, 5, 4, GeneratorSymbol('η', 4))
    alias = HomotopyElement('η₄', 4, 5, 4, GeneratorSymbol('η', 4))
    other = HomotopyElement('x', 4, 5, 4)
    finite = FiniteCyclicGroup(2, g)
    goal = Relation(group, finite)
    n = ScalarSymbol('n')
    schema = Relation(TodaPrimaryGroup(ScalarSum(n, 1), n), FiniteCyclicGroup(2,
        HomotopyElement('η_n', n, ScalarSum(n, 1), n, GeneratorSymbol('η', n))))
    values = {
        'exact': (goal, False, False),
        'different_metadata': (Relation(group, finite, note='alternate source'), False, False),
        'zero': (TodaPrimaryGroupZeroStatement(group), False, False),
        'different_order': (Relation(group, FiniteCyclicGroup(4, g)), False, False),
        'free': (Relation(group, FreeCyclicGroup(g)), False, False),
        'alias': (Relation(group, FiniteCyclicGroup(2, alias)), False, False),
        'other_generator': (Relation(group, FiniteCyclicGroup(2, other)), False, False),
        'single_summand': (Relation(group, DirectSumGroup((finite,))), False, False),
        'direct_sum': (Relation(group, DirectSumGroup((finite, FreeCyclicGroup(other)))), False, False),
        'zero_relation': (Relation(group, 0, RelationType.ZERO), False, False),
        'zero_equality': (Relation(group, 0), False, False),
        'typed_zero': (Relation(group, Zero()), False, False),
        'reverse_zero': (Relation(0, group), False, False),
        'reverse_typed_zero': (Relation(Zero(), group), False, False),
        'reverse_structure': (Relation(finite, group), False, False),
        'partial_sum': (Relation(group, DirectSumGroup((other_group, finite))), True, False),
        'partial_primary': (Relation(group, DirectSumGroup((PrimaryComponent(5, 4, 2), finite))), True, False),
        'element_order': (Relation(g, 2, RelationType.ORDER), True, True),
        'element_relation': (Relation(g, other), True, True),
        'group_relation': (Relation(group, other_group), True, False),
        'reverse_group_relation': (Relation(other_group, group), True, True),
        'generator_image': (GeneratorImage(TodaSuspensionMap(group, other_group), g,
            HomotopyElement('η_5', 5, 6, 5, GeneratorSymbol('η', 5))), True, True),
        'general_eta': (schema, True, True),
        'different_group': (TodaPrimaryGroupZeroStatement(other_group), True, True),
    }
    return goal, values


@pytest.mark.parametrize('case', tuple(claims()[1]))
@pytest.mark.parametrize('mode', ('positioned', 'derived'))
def test_same_group_policy_in_active_screens(case, mode):
    goal, cases = claims()
    source, positioned, derived = cases[case]
    bridge = fixture(goal, {'source': source})
    assert same_target_group_allows(source, goal=goal) is positioned
    expected = positioned if mode == 'positioned' else derived
    assert selected_ids(bridge, goal, mode) == (('source',) if expected else ())


@pytest.mark.parametrize('mode', ('positioned', 'derived'))
@pytest.mark.parametrize('case', ('different_order', 'reverse_structure', 'zero_equality', 'reverse_zero'))
def test_zero_goal_rejects_complete_same_group_claims(mode, case):
    nonzero_goal, cases = claims()
    goal = TodaPrimaryGroupZeroStatement(nonzero_goal.lhs)
    source = cases[case][0]
    assert not same_target_group_allows(source, goal=goal)
    assert not selected_ids(fixture(goal, {'source': source}), goal, mode)


def test_rejected_complete_claim_cannot_suppress_an_eligible_source(monkeypatch):
    import phase165_r57_r20_general_specialization as specialization
    goal, cases = claims()
    denied = cases['different_order'][0]
    allowed = cases['different_group'][0]
    bridge = fixture(goal, {'source': allowed, 'denied': denied})
    monkeypatch.setattr(specialization, 'specialize_typed_statement',
        lambda a, b: () if a is denied and b is allowed else None)
    assert selected_ids(bridge, goal, 'positioned') == ('source',)


def test_general_schema_remains_eligible_and_specializes():
    from phase165_r57_r8_eta_specialization import specialize_eta_group_relation
    goal, cases = claims()
    schema = cases['general_eta'][0]
    assert specialize_eta_group_relation(schema, 4) == goal
    bridge = fixture(goal, {'schema': schema})
    for mode in ('positioned', 'derived'):
        assert selected_ids(bridge, goal, mode) == ('schema',)
