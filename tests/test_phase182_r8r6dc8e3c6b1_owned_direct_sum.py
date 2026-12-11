"""Exercise the shared layout contract without manufacturing proof facts."""
from types import SimpleNamespace

import pytest

from phase179_r29_common_direct_sum_renderer import projection


@pytest.fixture
def case(monkeypatch):
    number = 2
    root_line = '[R2]を用いて, $root$.'
    heading = '**[R2] Proposition 4.4.**'
    block = ['fixture introduction.', '', '$root$.']
    plan = (number, root_line, heading, block)
    model = SimpleNamespace(root_index=7)
    monkeypatch.setattr(projection, '_direct_sum_display_plan', lambda m: plan)
    lines = ['使用する結果', '', heading, '', 'intro\n' + projection.GENERAL_LINE,
             '', '**[R3] other.**', '', 'other reference', '', '証明', '',
             'earlier body', '', root_line, '', '□']
    owners = {7: (14, root_line)}
    references = {2: (2, 6)}
    return lines, model, owners, references, block


def test_owned_projection_equals_legacy_and_preserves_input(case):
    lines, model, owners, references, block = case
    before = list(lines)
    output = projection.project_owned_cited_direct_sum(lines, model, owners, references)
    assert output == projection.project_cited_direct_sum(lines, model)
    assert output != before
    assert lines == before
    assert output[-5:-2] == block
    assert projection.GENERAL_LINE not in output
    assert projection.GENERAL_DOMAIN + '$,' in output
    assert '$' + projection.GENERAL_MAP + '$.' in output


@pytest.mark.parametrize('kind', ['missing_root', 'wrong_owner', 'wrong_text', 'missing_ref',
                                 'wrong_ref', 'short_ref', 'long_ref', 'duplicate_root',
                                 'duplicate_heading', 'trailing_body', 'wrong_clause', 'duplicate_clause'])
def test_owned_projection_rejects_invalid_owners_and_layout(case, kind):
    lines, model, owners, references, _ = case
    if kind == 'missing_root':
        owners.clear()
    elif kind == 'wrong_owner':
        owners[7] = (12, owners[7][1])
    elif kind == 'wrong_text':
        owners[7] = (14, 'different')
    elif kind == 'missing_ref':
        references.clear()
    elif kind == 'wrong_ref':
        references[2] = (6, 10)
    elif kind == 'short_ref':
        references[2] = (2, 4)
    elif kind == 'long_ref':
        references[2] = (2, 10)
    elif kind == 'duplicate_root':
        lines[12] = lines[14]
    elif kind == 'duplicate_heading':
        lines[8] = lines[2]
    elif kind == 'trailing_body':
        lines[15] = 'unrelated.'
    elif kind == 'wrong_clause':
        lines[4] = 'different'
    elif kind == 'duplicate_clause':
        lines[4] += '\n' + projection.GENERAL_LINE
    before = list(lines)
    assert projection.project_owned_cited_direct_sum(lines, model, owners, references) == before
    assert lines == before


def test_owned_projection_requires_checked_plan(case, monkeypatch):
    lines, model, owners, references, _ = case
    monkeypatch.setattr(projection, '_direct_sum_display_plan', lambda m: None)
    assert projection.project_owned_cited_direct_sum(lines, model, owners, references) == lines
