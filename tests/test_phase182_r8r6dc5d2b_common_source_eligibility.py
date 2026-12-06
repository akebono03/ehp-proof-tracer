"""Common fixed-source eligibility; no new mathematical facts are admitted."""
from dataclasses import replace

import pytest

import phase180_source_link_integrity as eligibility
import statement_proof_scope as scoped
import phase168_r3_41p13_trust_boundary.verification as verification
from phase165_r52_r16_web_citation_gate import screen_shared_proof_context
from phase169_r10e2_unpositioned_citation.source_first import (
    _target_group, screen_independent_sources_for_derived_goal,
)
from tests.test_phase180_r8r6_dependency_integrity import make_fixture
from tests.test_phase180_r8r9b2b2_domain_guard import fixture
from tests.test_phase182_r3_statement_scope import S, catalog, scope
from tests.test_phase182_r8r6dc5d1b_common_given_validation import group_fixture
from unified_statement_registry import AssertionOrigin


@pytest.mark.parametrize('mode', ('positioned', 'derived'))
@pytest.mark.parametrize('edges,expected', [
    ({'source': ()}, True),
    ({'source': ('leaf',), 'leaf': ()}, True),
    ({'source': ('missing',)}, False),
    ({'source': ('leaf',), 'leaf': ('source',)}, False),
    ({'source': ('target',)}, False),
])
def test_both_screens_use_common_admission(monkeypatch, mode, edges, expected):
    bridge, goal = make_fixture({'target': (), **edges})
    real = eligibility.screenable_fixed_source
    calls = []

    def observe(bridge, assertion, **kwargs):
        result = real(bridge, assertion, **kwargs)
        calls.append((assertion.assertion_id, result, kwargs))
        return result

    monkeypatch.setattr(eligibility, 'screenable_fixed_source', observe)
    if mode == 'positioned':
        selected = screen_shared_proof_context(bridge, goal=goal, citing_assertion_id='target',
                                               explicit_publication_target=True)
    else:
        selected = screen_independent_sources_for_derived_goal(bridge, goal=goal)
    assert any(key == 'source' and allowed is expected for key, allowed, _ in calls)
    assert ('source' in {link.assertion_id for link in selected.proof_links}) is expected
    assert selected.registry is bridge.registry and not bridge.proof_links


@pytest.mark.parametrize('sd,td,expected', [('x', 'x', True), ('x', 'y', False), (None, None, False)])
def test_position_requires_common_order_domain(sd, td, expected):
    bridge, _ = fixture(sd, td)
    assert eligibility.fixed_source_reference_allows(bridge, 'source', citing_assertion_id='target') is expected
    assert eligibility.fixed_source_reference_allows(bridge, 'source', citing_assertion_id='target',
                                                      exclude_citing_reference=True) is expected
    assert eligibility.fixed_source_reference_allows(bridge, 'source', citing_assertion_id=None)


def test_component_prior_and_whole_reference_exclusion_remain_distinct():
    bridge, goal = fixture('x', 'x', same=True)
    assert eligibility.fixed_source_reference_allows(bridge, 'source', citing_assertion_id='target')
    assert not eligibility.fixed_source_reference_allows(bridge, 'source', citing_assertion_id='target',
                                                          exclude_citing_reference=True)
    task = scoped.StatementProofScope('target', (), (goal,))
    assert not task.source_allowed(bridge, 'source')


def test_independent_position_and_fixed_origin_required():
    bridge, _ = fixture('x', 'x', sp=None)
    assert not eligibility.fixed_source_reference_allows(bridge, 'source', citing_assertion_id=None)
    bridge, _ = fixture('x', 'x', origin=AssertionOrigin.SOURCE_ARCHIVE)
    assert not eligibility.fixed_source_reference_allows(bridge, 'source', citing_assertion_id=None)


def test_derived_goal_independence_is_shared_and_exact():
    from proof import Relation
    from homotopy_groups import TodaPrimaryGroup, TodaPrimaryGroupZeroStatement
    group = TodaPrimaryGroup(9, 3)
    goal = TodaPrimaryGroupZeroStatement(group)
    assert _target_group is eligibility.source_group_subject
    assert not eligibility.derived_source_target_allows(goal, goal=goal)
    assert not eligibility.derived_source_target_allows(Relation(group, group), goal=goal)
    assert eligibility.derived_source_target_allows(S, goal=goal)


def test_schema_candidate_calls_same_admission(monkeypatch):
    import phase165_r57_r20_general_specialization as specialization
    bridge, goal = make_fixture({'target': (), 'source': (), 'schema': ()})
    source, schema = (bridge.registry.assertion(key) for key in ('source', 'schema'))
    # Same printed locator, but a rejected dependency must not suppress a source.
    bridge.registry._assertions['schema'] = replace(schema, reference_id=source.reference_id,
                                                     dependencies=('target',))
    real = eligibility.screenable_fixed_source
    calls = []
    def observe(bridge, assertion, **kwargs):
        allowed = real(bridge, assertion, **kwargs)
        calls.append((assertion.assertion_id, kwargs.get('required_locator'), allowed))
        return allowed
    monkeypatch.setattr(eligibility, 'screenable_fixed_source', observe)
    monkeypatch.setattr(specialization, 'specialize_typed_statement',
                        lambda a, b: () if a == schema.content and b == source.content else None)
    selected = screen_shared_proof_context(bridge, goal=goal, citing_assertion_id='target',
                                           explicit_publication_target=True)
    assert ('schema', bridge.registry.reference(source.reference_id).locator, False) in calls
    assert {link.assertion_id for link in selected.proof_links} == {'source'}


@pytest.mark.parametrize('derived', (False, True))
def test_group_verification_and_scope_use_common_reference_policy(monkeypatch, derived):
    bridge, task = catalog(), scope()
    leaf = bridge.proof_links[0].step
    calls = []
    real = eligibility.fixed_source_reference_allows
    def observe(bridge, assertion_id, **kwargs):
        calls.append((assertion_id, kwargs))
        return real(bridge, assertion_id, **kwargs)
    monkeypatch.setattr(verification, 'fixed_source_reference_allows', observe)
    monkeypatch.setattr(scoped, 'fixed_source_reference_allows', observe)
    result = group_fixture(bridge, leaf, native=True)
    kwargs = dict(citing_assertion_id=None, derived_target_without_citing_id=True) if derived else dict(citing_assertion_id='target')
    assert verification.verify_proof_tree_for_narrative(result, bridge, **kwargs) == (1, 1)
    assert task.source_allowed(bridge, 'source')
    assert ('source', {'citing_assertion_id': kwargs['citing_assertion_id']}) in calls
    assert ('source', {'citing_assertion_id': 'target', 'exclude_citing_reference': True}) in calls
