"""Publication order, not source identity, supplies comparable coordinates."""
import pytest

from homotopy_groups import TodaPrimaryGroup, TodaPrimaryGroupZeroStatement
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r52_r16_web_citation_gate import screen_shared_proof_context
from phase166_r3c_publication_order import precedes_citing_assertion
from phase180_publication_order_domain import same_publication_order_domain
from unified_statement_registry import (
    AssertionEntry, AssertionKind, AssertionOrigin, LiteratureEntry,
    ReferenceKind, UnifiedStatementRegistry,
)


def fixture(sd, td, *, ss='source-a', ts='source-b', sp=10, tp=20,
            sc=1, tc=2, same=False, origin=AssertionOrigin.FIXED_STATEMENT):
    registry = UnifiedStatementRegistry()
    target = TodaPrimaryGroupZeroStatement(TodaPrimaryGroup(9, 3))
    source = TodaPrimaryGroupZeroStatement(TodaPrimaryGroup(7, 4))
    registry.add_reference(LiteratureEntry('target-ref', ReferenceKind.EQUATION,
        'fixture:target', ts, tp, publication_order_domain=td))
    if not same:
        registry.add_reference(LiteratureEntry('source-ref', ReferenceKind.EQUATION,
            'fixture:source', ss, sp, publication_order_domain=sd))
    registry.add_assertion(AssertionEntry('target', 'target-ref', AssertionKind.STATEMENT,
        target, component_position=tc))
    registry.add_assertion(AssertionEntry('source', 'target-ref' if same else 'source-ref',
        AssertionKind.STATEMENT, source, origin=origin, component_position=sc))
    return RegistryBridgeResult(registry, (), ()), target


@pytest.mark.parametrize('sd,td,options,expected', [
    ('domain-a', 'domain-a', {}, True),
    ('domain-a', 'domain-a', dict(ss='same', ts='same'), True),
    ('domain-a', 'domain-b', {}, False),
    ('domain-a', 'domain-b', dict(ss='same', ts='same'), False),
    (None, None, dict(ss='same', ts='same'), False),
    (None, 'domain-a', {}, False),
    ('domain-a', None, {}, False),
    ('domain-a', 'domain-b', dict(sp=10, tp=10), False),
    ('domain-a', 'domain-a', dict(sp=10, tp=10), True),
    ('domain-a', 'domain-a', dict(sp=10, tp=10, sc=2, tc=2), False),
    ('domain-a', 'domain-a', dict(sp=10, tp=10, sc=None), False),
    ('domain-a', 'domain-a', dict(sp=20, tp=10), False),
    ('domain-a', 'domain-a', dict(sp=None), False),
    ('domain-a', 'domain-a', dict(tp=None), False),
    ('domain-a', 'domain-a', dict(sc=None, tc=None), True),
    (None, None, dict(same=True, tp=None), True),
    (None, None, dict(same=True, tp=None, sc=None), False),
    (None, None, dict(same=True, tp=None, sc=2, tc=1), False),
    ('domain-a', 'domain-a', dict(origin=AssertionOrigin.SOURCE_ARCHIVE), False),
])
def test_order_and_positioned_screen(sd, td, options, expected):
    bridge, goal = fixture(sd, td, **options)
    assert precedes_citing_assertion(bridge, 'source', 'target') is expected
    result = screen_shared_proof_context(bridge, goal=goal,
        citing_assertion_id='target', explicit_publication_target=True)
    assert tuple(link.assertion_id for link in result.proof_links) == (('source',) if expected else ())
    assert result.registry is bridge.registry
    assert not precedes_citing_assertion(bridge, 'target', 'target')


def test_order_does_not_replace_source_link_identity_guard():
    bridge, goal = fixture('domain-a', 'domain-a', ss=None)
    assert precedes_citing_assertion(bridge, 'source', 'target')
    assert not screen_shared_proof_context(bridge, goal=goal,
        citing_assertion_id='target', explicit_publication_target=True).proof_links


def test_cross_domain_schema_cannot_suppress_allowed_concrete(monkeypatch):
    import phase165_r57_r20_general_specialization as specialization
    bridge, goal = fixture('domain-a', 'domain-a')
    registry = bridge.registry
    concrete = registry.assertion('source').content
    schema = TodaPrimaryGroupZeroStatement(TodaPrimaryGroup(8, 5))
    registry.add_reference(LiteratureEntry('schema-ref', ReferenceKind.EQUATION,
        'fixture:source', 'source-a', 10, publication_order_domain='other-domain'))
    registry.add_assertion(AssertionEntry('schema', 'schema-ref', AssertionKind.STATEMENT,
        schema, component_position=1))
    monkeypatch.setattr(specialization, 'specialize_typed_statement',
        lambda a, b: () if a is schema and b is concrete else None)
    selected = screen_shared_proof_context(bridge, goal=goal,
        citing_assertion_id='target', explicit_publication_target=True)
    assert tuple(link.assertion_id for link in selected.proof_links) == ('source',)


@pytest.mark.parametrize('sd,td,expected', [
    ('domain-a', 'domain-a', True), ('domain-a', 'domain-b', False),
    (None, None, False), ('domain-a', None, False), (None, 'domain-a', False),
])
def test_dynamic_archive_precheck(monkeypatch, sd, td, expected):
    import phase174_r3_r6_r2_prop44_lemma54.source as source
    registry = UnifiedStatementRegistry()
    a = LiteratureEntry('archive-ref', ReferenceKind.LEMMA, 'Lemma 5.4',
        'archive-source', 10, publication_order_domain=sd)
    b = LiteratureEntry('target-ref', ReferenceKind.PROPOSITION, 'target',
        'target-source', 20, publication_order_domain=td)
    registry.add_reference(a)
    registry.add_reference(b)
    registry.add_assertion(AssertionEntry('archive', 'archive-ref', AssertionKind.STATEMENT,
        {'source_statement_id': source.SOURCE_ID}, origin=AssertionOrigin.SOURCE_ARCHIVE))
    registry.add_assertion(AssertionEntry('target', 'target-ref', AssertionKind.STATEMENT, 'target'))
    bridge = RegistryBridgeResult(registry, (), ())
    calls = []
    def adopt(*args, **kwargs):
        calls.append((args, kwargs))
        return bridge
    monkeypatch.setattr(source, 'add_verified_lemma54_source', adopt)
    assert same_publication_order_domain(a, b) is expected
    assert source.attach_earlier_verified_lemma54(bridge, 'target') is bridge
    assert len(calls) == int(expected)
    assert not precedes_citing_assertion(bridge, 'archive', 'target')


@pytest.mark.parametrize('sd,td,expected', [
    ('domain-a', 'domain-a', True), ('domain-a', 'domain-b', False),
    (None, None, False),
])
def test_recursive_publication_lookup_has_same_guard(sd, td, expected):
    from phase165_r3_recursive_search import RegisteredGoalUnresolved, reconstruct_registered_goal
    from proof import ProofRule, ProofStep
    from unified_statement_registry import ProofStepLink
    registry = UnifiedStatementRegistry()
    registry.add_reference(LiteratureEntry('target-ref', ReferenceKind.EQUATION,
        'fixture:target', 'target-source', 20, publication_order_domain=td))
    registry.add_reference(LiteratureEntry('source-ref', ReferenceKind.EQUATION,
        'fixture:source', 'source-source', 10, publication_order_domain=sd))
    registry.add_assertion(AssertionEntry('target', 'target-ref', AssertionKind.STATEMENT, 'target'))
    registry.add_assertion(AssertionEntry('source', 'source-ref', AssertionKind.STATEMENT, 'premise'))
    step = ProofStep('premise', (), ProofRule.GIVEN)
    bridge = RegistryBridgeResult(registry, (), (ProofStepLink('source', step=step),))
    def search():
        return reconstruct_registered_goal('premise', bridge, 'target', lambda goal: (),
            lookup_mode='typed_reference_publication')
    if expected:
        assert search() == step
    else:
        with pytest.raises(RegisteredGoalUnresolved):
            search()
