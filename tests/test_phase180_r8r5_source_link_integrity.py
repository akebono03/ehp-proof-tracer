"""Focused regressions for the common structural source-link guard."""
from dataclasses import dataclass

import pytest

from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r52_r16_web_citation_gate import screen_shared_proof_context
from phase169_r10e2_unpositioned_citation.source_first import (
    screen_independent_sources_for_derived_goal,
)
from homotopy_groups import TodaPrimaryGroup, TodaPrimaryGroupZeroStatement
from proof import ProofRule, ProofStep
from unified_statement_registry import (
    AssertionEntry, AssertionKind, LiteratureEntry, ProofStepLink,
    ReferenceKind, UnifiedStatementRegistry,
)


@pytest.mark.parametrize('mode', ('positioned', 'derived'))
@pytest.mark.parametrize('case, expected', (
    ('valid_no_link', True),
    ('valid_existing_link', True),
    ('missing_source_id', False),
    ('blank_source_id', False),
    ('malformed_given', False),
    ('mismatched_given', False),
    ('duplicate_existing_links', False),
    ('repository_key_only', False),
    ('inference_link', False),
))
def test_source_link_integrity_in_both_screens(mode, case, expected):
    goal = TodaPrimaryGroupZeroStatement(TodaPrimaryGroup(9, 3))
    source = TodaPrimaryGroupZeroStatement(TodaPrimaryGroup(7, 4))
    registry = UnifiedStatementRegistry()
    registry.add_reference(LiteratureEntry('target-ref', ReferenceKind.EQUATION,
                                           'fixture:target', 'fixture-doc', 20, publication_order_domain="fixture-order"))
    registry.add_assertion(AssertionEntry('target', 'target-ref', AssertionKind.STATEMENT,
                                          goal, component_position=1))
    source_id = None if case == 'missing_source_id' else '  ' if case == 'blank_source_id' else 'fixture-doc'
    registry.add_reference(LiteratureEntry('source-ref', ReferenceKind.EQUATION,
                                           'fixture:source', source_id, 10, publication_order_domain="fixture-order"))
    registry.add_assertion(AssertionEntry('source', 'source-ref', AssertionKind.STATEMENT,
                                          source, component_position=1))
    step = ProofStep(source, (), ProofRule.GIVEN)
    links = ()
    if case == 'valid_existing_link':
        links = (ProofStepLink('source', step=step),)
    elif case == 'malformed_given':
        links = (ProofStepLink('source', step=ProofStep(source, (step,), ProofRule.GIVEN)),)
    elif case == 'mismatched_given':
        links = (ProofStepLink('source', step=ProofStep(goal, (), ProofRule.GIVEN)),)
    elif case == 'duplicate_existing_links':
        link = ProofStepLink('source', step=step)
        links = (link, link)
    elif case == 'repository_key_only':
        links = (ProofStepLink('source', repository_key='fixture:key'),)
    elif case == 'inference_link':
        links = (ProofStepLink('source', step=ProofStep(source, (), ProofRule.INFERENCE)),)
    bridge = RegistryBridgeResult(registry, (), links)
    if mode == 'positioned':
        selected = screen_shared_proof_context(bridge, goal=goal, citing_assertion_id='target',
                                               explicit_publication_target=True)
    else:
        selected = screen_independent_sources_for_derived_goal(bridge, goal=goal)
    assert selected.registry is registry
    assert selected.records == bridge.records
    assert bridge.proof_links == links
    assert tuple(link.assertion_id for link in selected.proof_links) == (('source',) if expected else ())
    if expected:
        assert selected.proof_links[0].step.conclusion == source
        assert selected.proof_links[0].step.rule is ProofRule.GIVEN
        assert not selected.proof_links[0].step.premises


@dataclass(frozen=True)
class FixtureSchema:
    name: str


def test_rejected_schema_does_not_suppress_valid_concrete_source(monkeypatch):
    """An ineligible schema cannot remove an otherwise eligible assertion."""
    import phase165_r57_r20_general_specialization as specialization

    goal = TodaPrimaryGroupZeroStatement(TodaPrimaryGroup(9, 3))
    concrete = TodaPrimaryGroupZeroStatement(TodaPrimaryGroup(7, 4))
    schema = FixtureSchema('synthetic schema')
    registry = UnifiedStatementRegistry()
    registry.add_reference(LiteratureEntry('target-ref', ReferenceKind.EQUATION,
                                           'fixture:target', 'fixture-doc', 20, publication_order_domain="fixture-order"))
    registry.add_reference(LiteratureEntry('concrete-ref', ReferenceKind.EQUATION,
                                           'fixture:source', 'fixture-doc', 10, publication_order_domain="fixture-order"))
    registry.add_reference(LiteratureEntry('schema-ref', ReferenceKind.EQUATION,
                                           'fixture:source', None, 10, publication_order_domain="fixture-order"))
    registry.add_assertion(AssertionEntry('target', 'target-ref', AssertionKind.STATEMENT,
                                          goal, component_position=1))
    registry.add_assertion(AssertionEntry('concrete', 'concrete-ref', AssertionKind.STATEMENT,
                                          concrete, component_position=1))
    registry.add_assertion(AssertionEntry('schema', 'schema-ref', AssertionKind.STATEMENT,
                                          schema, component_position=1))
    monkeypatch.setattr(specialization, 'specialize_typed_statement',
                        lambda a, b: () if a == schema and b == concrete else None)
    bridge = RegistryBridgeResult(registry, (), ())
    result = screen_shared_proof_context(bridge, goal=goal, citing_assertion_id='target',
                                         explicit_publication_target=True)
    assert tuple(link.assertion_id for link in result.proof_links) == ('concrete',)
