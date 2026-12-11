"""Shared zero display evidence; preserve the different legacy and typed contracts."""
from itertools import product
from types import SimpleNamespace

import pytest

from phase179_r6r1_common_renderer_refinement import projection


def test_unique_zero_forms_matches_existing_ownership_contracts():
    spellings = ('ordinary.', 'canonical.', '[R4]より, ordinary.')
    possible = [{s for s, included in zip(spellings, flags) if included}
                for flags in product((False, True), repeat=len(spellings))]
    for forms in product(possible, repeat=3):
        for index, own in enumerate(forms):
            for text in (*spellings, None, ''):
                expected = text in own and not any(j != index and text in other
                                                   for j, other in enumerate(forms))
                assert projection._unique_zero_forms(forms, index, {text}) == expected
            expected = not any(j != index and own.intersection(other)
                               for j, other in enumerate(forms))
            assert projection._unique_zero_forms(forms, index, own) == expected


@pytest.mark.parametrize('chain', [(10, 11, 12), [20, 24, 28]])
@pytest.mark.parametrize('header,body,planned,absorb', [
    ('**[R4] Lemma 5.7.**', [], None, False),
    ('**[R4] Lemma 5.7.**', [], 4, True),
    ('**[R4] Other.**', [], 4, False),
    ('**[R4] Lemma 5.7.**', ['explicit clause.'], None, True),
    ('**[R4] Other.**', ['canonical equation.'], None, True),
    ('**[R4] Other.**', ['explicit clause.'], 4, True),
    ('**[R4] Lemma 5.7.**', ['explicit clause.'], 5, False),
    ('**[R5] Lemma 5.7.**', ['explicit clause.'], 4, False),
    ('**[R4] Lemma 5.7.**', ['**[R4] Duplicate.**', 'explicit clause.'], 4, False),
    ('**[R4] Other.**', ['**[R5] Other.**', 'explicit clause.'], None, False),
])
def test_right_zero_hidden_preserves_actual_and_planned_clause_contracts(
        chain, header, body, planned, absorb, monkeypatch):
    step = object()
    cite = SimpleNamespace(number=4, reference=SimpleNamespace(locator='Lemma 5.7'))
    evidence = (cite, 'explicit clause.')
    monkeypatch.setattr(projection, 'zero_generator_sentence', lambda node: 'canonical equation.')
    lines = [header, *body, '証明', 'explicit clause.', 'canonical equation.']
    boundary = lines.index('証明')
    before = list(lines)
    actual = projection._right_zero_hidden(chain, lines, boundary, step, evidence,
                                          planned_number=planned)
    assert actual == (chain[:-1] if absorb else chain[1:-1])
    assert type(actual) is type(chain)
    assert lines == before
    assert projection._right_zero_hidden(chain, lines, boundary, step, None,
                                         planned_number=planned) == chain[1:-1]
