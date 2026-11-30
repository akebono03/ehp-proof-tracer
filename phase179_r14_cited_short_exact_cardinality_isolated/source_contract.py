"""Authenticate both adopted short exact sequences in Toda (5.14)."""
from hashlib import sha256

REFERENCE_ID = 'toda:(5.14)'
PREVIOUS = r'\begin{lemma}\label{lemma:5.13}'
LABEL = r'\begin{equation}\label{eq:5.14}'
NEXT = r'\begin{lemma}\label{lemma:5.14}'
END = r'\end{equation}'
EXPECTED_BLOCK = r'''\begin{equation}\label{eq:5.14}
% (5.14).\
0\to \pi^{5}_{12}\xrightarrow{E}\pi^{6}_{13}\xrightarrow{H}\pi^{11}_{13}\to0,
\qquad
0\to \pi^{6}_{13}\xrightarrow{E}\pi^{7}_{14}\xrightarrow{H}\pi^{13}_{14}\to0.
\end{equation}'''
EXPECTED_SHA256 = '1b726613b63c2daa172d80e002923593aeaa822a23fa69924273d438b39c384b'


def normalize_block(value):
    return '\n'.join(line.rstrip() for line in value.splitlines())


def verify_clause(chapter):
    """Return the unique complete equation block and its physical source line."""
    anchors = (PREVIOUS, LABEL, NEXT)
    if any(chapter.count(anchor) != 1 for anchor in anchors):
        raise ValueError('EQUATION514_ANCHOR_NOT_UNIQUE')
    previous, start, following = (chapter.index(anchor) for anchor in anchors)
    if not previous < start < following:
        raise ValueError('EQUATION514_SOURCE_ORDER_CHANGED')
    end = chapter.find(END, start + len(LABEL), following)
    if end < 0:
        raise ValueError('EQUATION514_END_MISSING')
    block = chapter[start:end + len(END)]
    if normalize_block(block) != EXPECTED_BLOCK:
        raise ValueError('EQUATION514_CLAUSE_CHANGED')
    return chapter[:start].count('\n') + 1, block


def verify_positions(positions, rows, *, line, block):
    """Validate the existing manifest row and exact source block."""
    keys = ('toda:Lemma 5.13', REFERENCE_ID, 'toda:Lemma 5.14', 'toda:(5.15)')
    if tuple(positions.get(key) for key in keys) != (10200, 10300, 10400, 10500):
        raise ValueError('EQUATION514_MANIFEST_ORDER_CHANGED')
    selected = rows.get(REFERENCE_ID, ())
    if len(selected) != 1:
        raise ValueError('EQUATION514_MANIFEST_ROW_NOT_UNIQUE')
    expected = {'statement_id':'toda:tex:ch5:0027', 'reference_id':REFERENCE_ID,
                'locator':'(5.14)', 'kind':'equation', 'chapter':5,
                'start_line':1777, 'source_file':'Toda_05_2.tex',
                'publication_position':10300, 'component_position':None,
                'source_sha256':EXPECTED_SHA256}
    row = selected[0]
    if line != 1777 or any(row.get(key) != value for key, value in expected.items()):
        raise ValueError('EQUATION514_MANIFEST_IDENTITY_CHANGED')
    source = row.get('source_text')
    if (not isinstance(source, str) or normalize_block(source) != normalize_block(block)
            or normalize_block(block) != EXPECTED_BLOCK
            or sha256(source.encode('utf-8')).hexdigest() != EXPECTED_SHA256):
        raise ValueError('EQUATION514_MANIFEST_TEXT_CHANGED')
    return positions[REFERENCE_ID]
