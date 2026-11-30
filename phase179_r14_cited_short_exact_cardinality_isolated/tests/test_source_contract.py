"""Pure source-text and manifest rejection tests."""
from copy import deepcopy

import pytest

from phase179_r14_cited_short_exact_cardinality_isolated.source_contract import (
    END, EXPECTED_BLOCK, EXPECTED_SHA256, LABEL, NEXT, PREVIOUS, REFERENCE_ID,
    verify_clause, verify_positions,
)


def fixture():
    chapter = PREVIOUS + '\n' * 1776 + EXPECTED_BLOCK + '\n' + NEXT
    positions = {'toda:Lemma 5.13':10200, REFERENCE_ID:10300,
                 'toda:Lemma 5.14':10400, 'toda:(5.15)':10500}
    row = {'statement_id':'toda:tex:ch5:0027', 'reference_id':REFERENCE_ID,
           'locator':'(5.14)', 'kind':'equation', 'chapter':5, 'start_line':1777,
           'source_file':'Toda_05_2.tex', 'publication_position':10300,
           'component_position':None, 'source_sha256':EXPECTED_SHA256,
           'source_text':EXPECTED_BLOCK}
    return chapter, positions, {REFERENCE_ID:(row,)}


def test_full_literal_contract():
    chapter, positions, rows = fixture()
    line, block = verify_clause(chapter)
    assert line == 1777 and block == EXPECTED_BLOCK
    assert verify_positions(positions, rows, line=line, block=block) == 10300
    assert verify_clause(chapter.replace('\n','\r\n'))[0] == 1777


@pytest.mark.parametrize('old,new', [(LABEL,LABEL+LABEL),(NEXT,''),(PREVIOUS,''),
    (END,''),(r'\pi^{5}_{12}',r'\pi^{5}_{13}'),(r'\pi^{11}_{13}',r'\pi^{10}_{13}'),
    (r'\xrightarrow{E}',r'\xrightarrow{H}'),(r'\to0.',r'\to1.')])
def test_changed_source_rejected(old,new):
    chapter, _, _ = fixture()
    with pytest.raises(ValueError):
        verify_clause(chapter.replace(old,new,1))


@pytest.mark.parametrize('key,value', [('statement_id','wrong'),('reference_id','wrong'),
    ('start_line',1778),('publication_position',10400),('component_position',100),
    ('source_sha256','wrong'),('source_text',EXPECTED_BLOCK.replace('13','12',1))])
def test_changed_manifest_row_rejected(key,value):
    chapter, positions, rows = fixture()
    line,block = verify_clause(chapter)
    changed = deepcopy(rows)
    changed[REFERENCE_ID][0][key] = value
    with pytest.raises(ValueError):
        verify_positions(positions,changed,line=line,block=block)


def test_changed_order_or_duplicate_row_rejected():
    chapter, positions, rows = fixture()
    line,block = verify_clause(chapter)
    with pytest.raises(ValueError):
        verify_positions(dict(positions,**{REFERENCE_ID:10400}),rows,line=line,block=block)
    with pytest.raises(ValueError):
        verify_positions(positions,{REFERENCE_ID:rows[REFERENCE_ID]*2},line=line,block=block)
