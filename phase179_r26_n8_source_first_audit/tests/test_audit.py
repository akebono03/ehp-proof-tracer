"""Audit-only contract tests independent of the production prover."""
from types import SimpleNamespace

from phase179_r26_n8_source_first_audit.audit import CASES, PINS, TESTS, normalize, options_record


def test_scope_and_focused_tests():
    assert CASES == ((4,3),(7,7),(8,7),(9,7))
    assert all('tests/' in path for path in TESTS)
    assert len(set(TESTS)) == len(TESTS)
    assert all(len(value) == 40 for value in PINS.values())


def test_normalize_windows_eol_only():
    assert normalize(b'a\r\nb\r\n') == b'a\nb\n'
    assert normalize(b'a\rb') == b'a\rb'


def test_provider_order_and_zero_candidates_are_preserved():
    a = SimpleNamespace(rule=SimpleNamespace(name='first'),subgoals=('a','b'))
    b = SimpleNamespace(rule=SimpleNamespace(name='second'),subgoals=())
    assert options_record('g',lambda g:(a,b),str) == {
        'goal':'g','candidate_count':2,'candidates':[
            {'rule':'first','subgoals':['a','b']},{'rule':'second','subgoals':[]}]}
    assert options_record('g',lambda g:(),str) == {'goal':'g','candidate_count':0,'candidates':[]}
