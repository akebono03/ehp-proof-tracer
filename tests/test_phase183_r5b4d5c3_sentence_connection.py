from unittest.mock import patch

from phase171_r20r13_eta_sentence_layout import projection as layout
from phase178_r17r3_common_renderer.projection import ExpandedEmissionOwner, MergedEmissionOwner


def test_connection_preserves_occurrence_identity_and_inputs():
    lines = ['証明', 'A. B.', 'A. B.', '□']
    owners = {7: (2, lines[2])}
    with patch.object(layout, 'split_owned_proof_sentences',
                      wraps=layout.split_owned_proof_sentences) as owned:
        result = layout._split_tracked_or_legacy(lines, owners, tuple(lines), tuple(lines))
    owned.assert_called_once_with(lines, owners)
    assert result == ['証明', 'A.', '', 'B.', 'A.', '', 'B.', '□']
    assert owners == {7: (2, 'A. B.')} and lines == ['証明', 'A. B.', 'A. B.', '□']


def test_equal_text_cannot_restore_lost_identity():
    lines = ['証明', 'A. B.', '□']
    other = ('証明', ''.join(['A.', ' B.']), '□')
    assert other[1] == lines[1] and other[1] is not lines[1]
    with patch.object(layout, 'split_owned_proof_sentences') as owned:
        for grouped, combined in [(tuple(lines), other), (other, other)]:
            assert layout._split_tracked_or_legacy(
                lines, {2: (1, lines[1])}, grouped, combined
            ) == layout.split_completed_proof_sentences(lines)
    owned.assert_not_called()


def test_unsupported_splits_keep_legacy_layout():
    lines = ['証明', 'A. B.', '', 'C.', '□']
    merged = MergedEmissionOwner(1, lines[1], (3, 4))
    expanded = ExpandedEmissionOwner(3, lines[3], ((1, lines[1]), (3, lines[3])))
    with patch.object(layout, 'split_owned_proof_sentences') as owned:
        for owners in (None, {}, {3: merged, 4: merged}, {3: expanded}):
            assert layout._split_tracked_or_legacy(
                lines, owners, tuple(lines), tuple(lines)
            ) == layout.split_completed_proof_sentences(lines)
    owned.assert_not_called()
