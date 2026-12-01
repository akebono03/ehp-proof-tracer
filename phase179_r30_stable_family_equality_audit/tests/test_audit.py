"""Audit contract and real screened proof replays, never a new public route."""
from types import SimpleNamespace

from phase179_r30_stable_family_equality_audit.audit import HEAD, PINS, TESTS, normalize
from phase179_r30_stable_family_equality_audit.measurement import (
    CASES, exact_candidate, inspect_n9, replay, signature,
)
from expression import HomotopyElement, Multiple
from proof import ProofRule, ProofStep, Relation, RelationType
from relation_rules import equality_preserved_under_multiple_inference_rule


def test_scope():
    assert CASES==((8,7),(9,7)) and len(HEAD)==40
    assert all(len(pin)==40 for pin in PINS.values())
    assert len(set(TESTS))==len(TESTS) and all('/tests/' in path for path in TESTS)
    assert normalize(b'a\r\nb\r\n')==b'a\nb\n'
    assert normalize(b'a\rb')==b'a\rb'


def test_exact_candidate_and_order():
    a=SimpleNamespace(rule=SimpleNamespace(name='first'),subgoals=('a','b'))
    b=SimpleNamespace(rule=SimpleNamespace(name='second'),subgoals=('b','a'))
    assert signature((a,b))==(('first',('a','b')),('second',('b','a')))
    assert exact_candidate((a,b),'first',('a','b'))
    assert not exact_candidate((a,b),'first',('b','a'))
    assert not exact_candidate((),'first',('a','b'))


def test_replay_uses_exact_conclusion_and_real_parents():
    # Synthetic algebra fixture only, not a source or proof of a sphere group.
    a,b=HomotopyElement('a',3,6,3),HomotopyElement('b',3,6,3)
    parent=ProofStep(Relation(a,b,RelationType.EQUALITY),(),ProofRule.GIVEN)
    rule=equality_preserved_under_multiple_inference_rule(2)
    wanted=Relation(Multiple(2,a),Multiple(2,b),RelationType.EQUALITY)
    step=replay(rule,(parent,),wanted)
    assert step is not None and step.premises[0] is parent
    assert replay(rule,(None,),wanted) is None
    assert replay(rule,(parent,),Relation(Multiple(3,a),Multiple(3,b),RelationType.EQUALITY)) is None


def test_actual_source_first_measurement():
    from unittest.mock import patch
    from phase177_r6_general_suspension_public import provider

    # R30 measured the route before R31 exposed integer-multiple congruence.
    # Disable only that connection, and restore it when the measurement exits.
    with patch.object(provider, 'expand_public_multiple_equality', return_value=()):
        report=inspect_n9()
    assert report['public']['target_given_count']==0
    assert report['public']['status'] in ('partial','search_failed')
    assert report['family_source_position']==10450
    assert set(report['stages'])=={'MEMBER8','MEMBER9','IMAGE','EQUALITY','REVERSE','DOUBLE_ALIAS','DOUBLE_NAMED','CYCLIC','ROOT'}
    for stage in report['stages'].values():
        assert type(stage['public_exact_candidate']) is bool
        assert type(stage['verified_replay']) is bool
        assert (stage['tree'] is not None)==stage['verified_replay']
    assert report['double_equality_replay_verified']==report['stages']['DOUBLE_NAMED']['verified_replay']
    assert report['cyclic_replay_verified']==report['stages']['CYCLIC']['verified_replay']
    assert report['root_replay_verified']==report['stages']['ROOT']['verified_replay']
    assert report['first_missing_public_connection']=='DOUBLE_ALIAS'
    assert not report['stages']['DOUBLE_ALIAS']['public_exact_candidate']
    assert report['stages']['DOUBLE_ALIAS']['verified_replay']
    assert report['root_replay_verified']
