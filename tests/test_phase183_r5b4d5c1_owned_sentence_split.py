from phase171_r20r13_eta_sentence_layout.projection import (
    split_completed_proof_sentences, split_owned_proof_sentences,
)
from phase178_r17r3_common_renderer.projection import ExpandedEmissionOwner, MergedEmissionOwner


def test_duplicate_occurrences_and_unowned_separators():
    lines = ['証明', 'A. B.', 'A. B.', 'A. B.', '□']
    owners = {3: (1, lines[1]), 8: (3, lines[3])}
    rows, updated = split_owned_proof_sentences(lines, owners)
    assert rows == ['証明'] + ['A.', '', 'B.'] * 3 + ['□']
    assert updated == {3: ExpandedEmissionOwner(3, 'B.', ((1, 'A.'), (3, 'B.'))),
                       8: ExpandedEmissionOwner(9, 'B.', ((7, 'A.'), (9, 'B.')))}
    assert owners == {3: (1, 'A. B.'), 8: (3, 'A. B.')}
    assert lines == ['証明'] + ['A. B.'] * 3 + ['□']


def test_body_boundaries_and_math():
    lines = ['Ref. X.', '証明', '$x. y$ 2.5. B. C.', '□']
    rows, updated = split_owned_proof_sentences(lines, {1: (2, lines[2])})
    assert rows == split_completed_proof_sentences(lines)
    assert rows == ['Ref. X.', '証明', '$x. y$ 2.5.', '', 'B.', '', 'C.', '□']
    assert updated[1].rows == ((2, rows[2]), (4, 'B.'), (6, 'C.'))


def test_merged_members_shift_together():
    merged = MergedEmissionOwner(2, 'C.', (9, 4))
    rows, updated = split_owned_proof_sentences(
        ['証明', 'A. B.', 'C.'], {9: merged, 4: merged, 1: (1, 'A. B.')})
    assert rows[4] == 'C.'
    assert updated[4] == updated[9] == MergedEmissionOwner(4, 'C.', (9, 4))


def test_existing_expansion_moves_as_a_block():
    old = ExpandedEmissionOwner(4, 'D.', ((2, 'C.'), (4, 'D.')))
    _, updated = split_owned_proof_sentences(['証明', 'A. B.', 'C.', '', 'D.'], {1: old})
    assert updated[1] == ExpandedEmissionOwner(6, 'D.', ((4, 'C.'), (6, 'D.')))


def test_invalid_or_ambiguous_inputs_are_atomic():
    lines = ['証明', 'A. B.', 'C.']
    merged = MergedEmissionOwner(1, lines[1], (2, 3))
    expanded = ExpandedEmissionOwner(2, 'C.', ((1, lines[1]), (2, 'C.')))
    for owners in ({2: merged, 3: merged}, {2: expanded}, {1: (1, 'wrong')}):
        before = owners.copy()
        try:
            split_owned_proof_sentences(lines, owners)
        except ValueError:
            assert owners == before and lines == ['証明', 'A. B.', 'C.']
        else:
            raise AssertionError('Unsupported ownership was accepted')
