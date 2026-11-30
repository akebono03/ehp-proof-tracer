"""Verify only the adopted Lemma 5.13 Hopf-image clause and source order."""
import re

REFERENCE_ID = 'toda:Lemma 5.13'
PREVIOUS = r'\begin{lemma}\label{lemma:5.12}'
LABEL = r'\begin{lemma}\label{lemma:5.13}'
END = r'\end{lemma}'
NEXT = r'\begin{equation}\label{eq:5.14}'
BRACKET = r"\todai[t]{\nu_5,8\iota_8,\nu_8},\ (0\leq t\leq3)"
NAME = r"この元を \(\sigma'''\) と書くと,"
CLAUSE = r"\(H(\sigma''')=4\nu_9=\eta_9^3\)"
MEMBERSHIP = r"\(\sigma'''\in\pi_{12}^5\)"
PROOF_IMAGE = r"\(H(\sigma''')=4\nu_9\)"


def _compact(text):
    return re.sub(r'\s+', '', re.sub(r'%[^\n]*', '', text))


def verify_clause(chapter):
    """Return the unique lemma's line and complete source block, not a proof."""
    anchors = (PREVIOUS, LABEL, NEXT)
    if any(chapter.count(a) != 1 for a in anchors):
        raise ValueError('LEMMA513_ANCHOR_NOT_UNIQUE')
    previous, start, following = (chapter.index(a) for a in anchors)
    if not previous < start < following:
        raise ValueError('LEMMA513_SOURCE_ORDER_CHANGED')
    end = chapter.find(END, start + len(LABEL), following)
    if end < 0:
        raise ValueError('LEMMA513_END_MISSING')
    block = chapter[start:end + len(END)]
    body = _compact(block)
    required = (BRACKET, 'は, ただ$1$つの元から成る.', NAME, CLAUSE)
    if any(body.count(_compact(part)) != 1 for part in required):
        raise ValueError('LEMMA513_CLAUSE_CHANGED')
    if [body.index(_compact(part)) for part in required] != sorted(body.index(_compact(part)) for part in required):
        raise ValueError('LEMMA513_CLAUSE_ORDER_CHANGED')
    proof = _compact(chapter[end + len(END):following])
    membership, image = _compact(MEMBERSHIP), _compact(PROOF_IMAGE)
    if proof.count(membership) != 1 or proof.count(image) != 1 or proof.index(membership) >= proof.index(image):
        raise ValueError('LEMMA513_PROOF_IMAGE_OR_TYPE_CHANGED')
    return chapter[:start].count('\n') + 1, block


def verify_positions(positions, rows, *, line, block):
    """Match the existing manifest identity, order, and literal adopted block."""
    keys = ('toda:(5.13)', 'toda:Lemma 5.12', REFERENCE_ID, 'toda:(5.14)', 'toda:Lemma 5.14')
    if tuple(positions.get(k) for k in keys) != (10000,10100,10200,10300,10400):
        raise ValueError('LEMMA513_MANIFEST_ORDER_CHANGED')
    selected = rows.get(REFERENCE_ID, ())
    if len(selected) != 1:
        raise ValueError('LEMMA513_MANIFEST_ROW_NOT_UNIQUE')
    row = selected[0]
    expected = {'statement_id':'toda:tex:ch5:0026','reference_id':REFERENCE_ID,
                'locator':'Lemma 5.13','kind':'lemma','chapter':5,
                'start_line':line,'source_file':'Toda_05_2.tex','publication_position':10200,
                'component_position':None}
    if any(row.get(k) != v for k,v in expected.items()):
        raise ValueError('LEMMA513_MANIFEST_IDENTITY_CHANGED')
    def normalize(value):
        return '\n'.join(s.rstrip() for s in value.splitlines())
    source = row.get('source_text')
    if not isinstance(source,str) or normalize(source) != normalize(block):
        raise ValueError('LEMMA513_MANIFEST_TEXT_CHANGED')
    return positions[REFERENCE_ID]
