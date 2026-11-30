"""Source-only checks: all six clauses, membership, and manifest identity."""
from copy import deepcopy

import pytest

from phase179_r12_lemma514_source_isolated.source_contract import (
    EXPECTED_BLOCK, LABEL, NEXT, PREVIOUS, REFERENCE_ID,
    verify_clause, verify_positions,
)


def fixture():
    chapter = '\n'.join((PREVIOUS, EXPECTED_BLOCK, NEXT))
    line, block = verify_clause(chapter)
    positions = {'toda:Lemma 5.13': 10200, 'toda:(5.14)': 10300,
                 REFERENCE_ID: 10400, 'toda:(5.15)': 10500}
    rows = {REFERENCE_ID: ({'statement_id': 'toda:tex:ch5:0028',
        'reference_id': REFERENCE_ID, 'locator': 'Lemma 5.14', 'kind': 'lemma',
        'chapter': 5, 'start_line': line, 'source_file': 'Toda_05_2.tex',
        'publication_position': 10400, 'component_position': None,
        'source_text': block},)}
    return chapter, positions, rows, line, block


def test_literal_block_and_manifest():
    chapter, positions, rows, line, block = fixture()
    assert line == 2
    assert verify_positions(positions, rows, line=line, block=block) == 10400
    assert verify_clause(chapter.replace('\n', '\r\n'))[0] == line


@pytest.mark.parametrize('old,new', [
    (LABEL, LABEL + LABEL), (PREVIOUS, ''), (NEXT, ''),
    (r'\pi^{6}_{13}', r'\pi^{6}_{14}'), ('が存在して', '任意の'),
    (r'H(\sigma_{8})=\iota_{15}', r'H(\sigma_{8})=\iota_{16}'),
    (r'2E\sigma_{8}=E^{2}\sigma', r'4E\sigma_{8}=E^{2}\sigma'),
    (r"H(\sigma')=\eta_{13}", r"H(\sigma')=\eta_{12}"),
    (r"2\sigma'=E\sigma''", r"4\sigma'=E\sigma''"),
    (r"H(\sigma'')=\eta_{11}^2", r"H(\sigma'')=\eta_{11}"),
    (r"2\sigma''=E\sigma'''", r"2\sigma''=\sigma'''"),
])
def test_changed_clause_rejected(old, new):
    chapter, _, _, _, _ = fixture()
    assert old in chapter
    with pytest.raises(ValueError):
        verify_clause(chapter.replace(old, new, 1))


@pytest.mark.parametrize('field,value', [
    ('statement_id', 'wrong'), ('start_line', 999), ('kind', 'equation'),
    ('source_file', 'wrong.tex'), ('publication_position', 10300),
    ('component_position', 1), ('source_text', 'altered'),
])
def test_changed_manifest_row_rejected(field, value):
    _, positions, rows, line, block = fixture()
    changed = deepcopy(rows)
    changed[REFERENCE_ID][0][field] = value
    with pytest.raises(ValueError):
        verify_positions(positions, changed, line=line, block=block)


def test_changed_order_and_duplicate_row_rejected():
    _, positions, rows, line, block = fixture()
    with pytest.raises(ValueError):
        verify_positions(dict(positions, **{REFERENCE_ID: 10300}), rows, line=line, block=block)
    with pytest.raises(ValueError):
        verify_positions(positions, dict(rows, **{REFERENCE_ID: rows[REFERENCE_ID] * 2}),
                         line=line, block=block)
