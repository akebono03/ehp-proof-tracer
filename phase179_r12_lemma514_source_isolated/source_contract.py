"""Verify the full adopted lemma and its recorded publication order."""
REFERENCE_ID = 'toda:Lemma 5.14'
PREVIOUS = r'\begin{equation}\label{eq:5.14}'
LABEL = r'\begin{lemma}\label{lemma:5.14}'
NEXT = r'\begin{equation}\label{eq:5.15}'
END = r'\end{lemma}'
EXPECTED_BLOCK = r"""\begin{lemma}\label{lemma:5.14}
% Lem5.14.\
\(\sigma_{8}\in\pi^{8}_{15}\ , \ \sigma'\in\pi^{7}_{14}\ , \ \sigma''\in\pi^{6}_{13}\)
が存在して, 次を満たす. \\
\(H(\sigma_{8})=\iota_{15} \ ,\qquad 2E\sigma_{8}=E^{2}\sigma',\)\\
\(H(\sigma')=\eta_{13} \ ,\qquad 2\sigma'=E\sigma'',\)\\
\(H(\sigma'')=\eta_{11}^2 \ ,\qquad 2\sigma''=E\sigma''' .\)
\end{lemma}"""


def normalize_block(value):
    return '\n'.join(line.rstrip() for line in value.splitlines())


def verify_clause(chapter):
    """Return the full uniquely positioned lemma, with all six equalities."""
    anchors = (PREVIOUS, LABEL, NEXT)
    if any(chapter.count(anchor) != 1 for anchor in anchors):
        raise ValueError('LEMMA514_ANCHOR_NOT_UNIQUE')
    previous, start, following = (chapter.index(anchor) for anchor in anchors)
    if not previous < start < following:
        raise ValueError('LEMMA514_SOURCE_ORDER_CHANGED')
    end = chapter.find(END, start + len(LABEL), following)
    if end < 0:
        raise ValueError('LEMMA514_END_MISSING')
    block = chapter[start:end + len(END)]
    if normalize_block(block) != EXPECTED_BLOCK:
        raise ValueError('LEMMA514_CLAUSE_CHANGED')
    return chapter[:start].count('\n') + 1, block


def verify_positions(positions, rows, *, line, block):
    """Authenticate the existing manifest row; never invent a source rank."""
    keys = ('toda:Lemma 5.13', 'toda:(5.14)', REFERENCE_ID, 'toda:(5.15)')
    if tuple(positions.get(key) for key in keys) != (10200, 10300, 10400, 10500):
        raise ValueError('LEMMA514_MANIFEST_ORDER_CHANGED')
    selected = rows.get(REFERENCE_ID, ())
    if len(selected) != 1:
        raise ValueError('LEMMA514_MANIFEST_ROW_NOT_UNIQUE')
    expected = {'statement_id': 'toda:tex:ch5:0028', 'reference_id': REFERENCE_ID,
                'locator': 'Lemma 5.14', 'kind': 'lemma', 'chapter': 5,
                'start_line': line, 'source_file': 'Toda_05_2.tex',
                'publication_position': 10400, 'component_position': None}
    row = selected[0]
    if any(row.get(key) != value for key, value in expected.items()):
        raise ValueError('LEMMA514_MANIFEST_IDENTITY_CHANGED')
    source = row.get('source_text')
    if not isinstance(source, str) or normalize_block(source) != normalize_block(block):
        raise ValueError('LEMMA514_MANIFEST_TEXT_CHANGED')
    return positions[REFERENCE_ID]
