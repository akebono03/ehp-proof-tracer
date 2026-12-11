"""Shared source coverage: actual clause and checked pending header remain distinct."""
from types import SimpleNamespace

import pytest

from phase178_r12r2_zero_composition_elision import projection as duplicate
from phase179_r6r1_common_renderer_refinement import projection as reason


HEADER = '**[R1] Lemma 5.7.**'
CLAUSE = 'explicit clause.'
FORMULA = 'canonical formula.'


@pytest.mark.parametrize('reference,actual,pending', [
    ([HEADER, CLAUSE], True, True),
    ([HEADER, FORMULA], True, True),
    ([HEADER], False, True),
    (['**[R1] Other.**'], False, False),
    (['**[R1] Other.**', CLAUSE], True, True),
    ([HEADER, '**[R2] Other.**', CLAUSE], False, True),
    ([HEADER, HEADER, CLAUSE], False, False),
    (['**[R2] Other.**', CLAUSE], False, False),
])
def test_reference_coverage_preserves_actual_and_pending_contract(reference, actual, pending, monkeypatch):
    lines = [*reference, '証明', CLAUSE, '']
    boundary = lines.index('証明')
    block = duplicate._reference_block(lines, boundary, 1)
    before = list(lines)
    assert duplicate.reference_clause_covered(lines, block, (CLAUSE, FORMULA)) is actual
    assert duplicate.reference_clause_covered(lines, block, (CLAUSE, FORMULA), guaranteed_header=HEADER) is pending
    assert not duplicate.reference_clause_covered(lines, block, (None,))
    cite = SimpleNamespace(number=1, reference=SimpleNamespace(locator='Lemma 5.7'))
    monkeypatch.setattr(reason, 'zero_generator_sentence', lambda step: FORMULA)
    chain = (1, 2, 3)
    evidence = (cite, CLAUSE)
    assert reason._right_zero_hidden(chain, lines, boundary, object(), evidence) == (chain[:-1] if actual else chain[1:-1])
    assert reason._right_zero_hidden(chain, lines, boundary, object(), evidence, planned_number=1) == (chain[:-1] if pending else chain[1:-1])
    assert reason._right_zero_hidden(chain, lines, boundary, object(), evidence, planned_number=2) == chain[1:-1]
    assert reason._right_zero_hidden(chain, lines, boundary, object(), None, planned_number=1) == chain[1:-1]
    assert lines == before
