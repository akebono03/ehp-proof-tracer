"""Citation identity regressions through the two active screens."""
import pytest

from homotopy_groups import TodaPrimaryGroup, TodaPrimaryGroupZeroStatement
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r12_r15_toda51 import Toda51BelowDiagonalZeroStatement
from phase165_r52_r16_web_citation_gate import screen_shared_proof_context
from phase169_r10e2_unpositioned_citation.source_first import (
    screen_independent_sources_for_derived_goal,
)
from phase180_source_link_integrity import source_link_integrity_allows
from proof import InferenceRule, LiteratureReference, ProofRule, ProofStep
from unified_statement_registry import (
    AssertionEntry, AssertionKind, LiteratureEntry, ProofStepLink,
    ReferenceKind, UnifiedStatementRegistry,
)


def fixture():
    registry = UnifiedStatementRegistry()
    goal = TodaPrimaryGroupZeroStatement(TodaPrimaryGroup(9, 3))
    source = TodaPrimaryGroupZeroStatement(TodaPrimaryGroup(7, 4))
    registry.add_reference(LiteratureEntry('target-ref', ReferenceKind.EQUATION,
        'fixture:target', 'fixture-doc', 20, publication_order_domain="fixture-order"))
    registry.add_assertion(AssertionEntry('target', 'target-ref', AssertionKind.STATEMENT,
        goal, component_position=1))
    registry.add_reference(LiteratureEntry('source-ref', ReferenceKind.EQUATION,
        'fixture:source', 'fixture-doc', 10, publication_order_domain="fixture-order"))
    registry.add_assertion(AssertionEntry('source', 'source-ref', AssertionKind.STATEMENT,
        source, component_position=1))
    return registry, goal, source


def screen(bridge, goal, mode):
    if mode == 'positioned':
        return screen_shared_proof_context(bridge, goal=goal, citing_assertion_id='target',
            explicit_publication_target=True)
    return screen_independent_sources_for_derived_goal(bridge, goal=goal)


@pytest.mark.parametrize('mode', ('positioned', 'derived'))
@pytest.mark.parametrize('case, expected', (
    ('no_link', True), ('no_rule', True), ('no_citation', True),
    ('exact', True), ('different_label', True),
    ('different_locator', False), ('locator_none', False), ('empty', False),
    ('blank', False), ('whitespace_difference', False), ('non_string', False),
    ('invalid_citation_object', False), ('invalid_rule_object', False),
))
def test_citation_identity_in_both_screens(mode, case, expected):
    registry, goal, source = fixture()
    locators = dict(exact='fixture:source', different_label='fixture:source',
        different_locator='wrong:locator', locator_none=None, empty='', blank='  ',
        whitespace_difference=' fixture:source ', non_string=123)
    rule = None
    if case == 'no_citation':
        rule = InferenceRule(name='fixture')
    elif case in locators:
        citation = LiteratureReference(label='another label' if case == 'different_label' else 'fixture',
                                      locator=locators[case])
        rule = InferenceRule(name='fixture', literature_reference=citation)
    elif case == 'invalid_citation_object':
        rule = InferenceRule(name='fixture', literature_reference='fixture:source')
    elif case == 'invalid_rule_object':
        rule = 'not an inference rule'
    step = ProofStep(source, (), ProofRule.GIVEN, inference_rule=rule)
    links = () if case == 'no_link' else (ProofStepLink('source', step=step),)
    bridge = RegistryBridgeResult(registry, (), links)
    assert source_link_integrity_allows(bridge, registry.assertion('source')) is expected
    selected = screen(bridge, goal, mode)
    assert selected.registry is registry and bridge.proof_links == links
    assert tuple(link.assertion_id for link in selected.proof_links) == (('source',) if expected else ())
    if expected:
        result = selected.proof_links[0].step
        assert result.inference_rule.literature_reference.locator == 'fixture:source'
        if case in ('exact', 'different_label'):
            assert result is step


def test_wrong_citation_schema_cannot_suppress_valid_concrete(monkeypatch):
    import phase165_r57_r20_general_specialization as specialization

    registry, goal, source = fixture()
    schema = Toda51BelowDiagonalZeroStatement()
    registry.add_assertion(AssertionEntry('schema', 'source-ref', AssertionKind.STATEMENT,
        schema, component_position=1))
    wrong = ProofStep(schema, (), ProofRule.GIVEN, inference_rule=InferenceRule(
        name='fixture', literature_reference=LiteratureReference(label='fixture', locator='wrong')))
    bridge = RegistryBridgeResult(registry, (), (ProofStepLink('schema', step=wrong),))
    monkeypatch.setattr(specialization, 'specialize_typed_statement',
        lambda a, b: () if a is schema and b is source else None)
    assert tuple(link.assertion_id for link in screen(bridge, goal, 'positioned').proof_links) == ('source',)
