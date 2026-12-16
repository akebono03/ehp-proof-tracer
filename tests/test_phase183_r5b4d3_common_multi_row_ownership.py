"""Explicit one-to-many ownership on actual checked direct-sum display."""
import pytest

from phase178_r17r3_common_renderer.projection import (
    ExpandedEmissionOwner, MergedEmissionOwner, ProjectionRows,
    apply_owned_projection, group_emission_owners,
)


def expanded():
    lines = ['reference', '', 'earlier', '', 'root', '', 'tail']
    owners = {1: (2, 'earlier'), 2: (4, 'root'), 3: (6, 'tail')}
    refs = {1: (0, 2)}
    projection = ProjectionRows(lines)
    projection.expand_owned_row(4, ['intro', '', 'map', '', 'conclusion'])
    out = projection.synchronize(lines, owners, refs)
    return out, owners, refs


def test_explicit_expansion_preserves_key_and_all_rows():
    lines, owners, refs = expanded()
    assert lines == ['reference', '', 'earlier', '', 'intro', '', 'map', '', 'conclusion', '', 'tail']
    assert owners == {1: (2, 'earlier'), 2: ExpandedEmissionOwner(8, 'conclusion',
                        ((4, 'intro'), (6, 'map'), (8, 'conclusion'))), 3: (10, 'tail')}
    assert group_emission_owners(owners, lines) == {
        2: ('earlier', (1,)), 4: ('intro', (2,)), 6: ('map', (2,)),
        8: ('conclusion', (2,)), 10: ('tail', (3,)),
    }
    assert refs == {1: (0, 2)}
    rows = ProjectionRows(lines)
    rows.replace(4, 4, ['', ''], [None, None])
    out = rows.synchronize(lines, owners, refs)
    assert owners[2].rows == ((6, 'intro'), (8, 'map'), (10, 'conclusion'))
    assert out[10] == 'conclusion' and refs == {1: (0, 2)}


@pytest.mark.parametrize('kind', ['drop', 'duplicate', 'reorder', 'rewrite', 'interleave', 'merge'])
def test_expanded_block_rejects_partial_legacy_edits(kind):
    lines, owners, refs = expanded()
    before = (list(lines), dict(owners), dict(refs))
    rows = ProjectionRows(lines)
    if kind == 'drop':
        rows.replace(6, 7, [], [])
    elif kind == 'duplicate':
        rows.replace(6, 6, ['map'], [6])
    elif kind == 'reorder':
        rows.replace(4, 7, ['map', '', 'intro'], [6, 5, 4])
    elif kind == 'rewrite':
        rows.replace(6, 7, ['changed'], [6])
    elif kind == 'interleave':
        rows.replace(6, 6, ['unrelated'], [None])
    else:
        rows.replace(4, 7, ['merged'], [(4, 6)])
    with pytest.raises(ValueError):
        rows.synchronize(lines, owners, refs)
    assert (lines, owners, refs) == before


@pytest.mark.parametrize('kind', ['unowned', 'merged', 'reference', 'lost_other'])
def test_explicit_expansion_rejects_invalid_sources(kind):
    lines = ['ref', '', 'root', '', 'other']
    owners = {2: (2, 'root'), 3: (4, 'other')}
    refs = {1: (0, 2)}
    if kind == 'unowned':
        del owners[2]
    elif kind == 'merged':
        owners[2] = owners[5] = MergedEmissionOwner(2, 'root', (2, 5))
    elif kind == 'reference':
        refs[1] = (0, 3)
    before = (dict(owners), dict(refs))
    rows = ProjectionRows(lines)
    rows.expand_owned_row(2, ['intro', '', 'conclusion'])
    if kind == 'lost_other':
        rows.replace(6, 7, [], [])
    with pytest.raises(ValueError):
        rows.synchronize(lines, owners, refs)
    assert (owners, refs) == before


def test_ordinary_duplicate_origin_is_not_expansion():
    lines = ['root']
    owners = {1: (0, 'root')}
    rows = ProjectionRows(lines)
    rows.replace(0, 1, ['first', 'second'], [0, 0])
    assert rows.synchronize(lines, owners) == ['first', 'second']
    assert owners == {}


def test_merge_elsewhere_preserves_expanded_block():
    lines, owners, refs = expanded()
    lines = ['a', '', 'b', ''] + lines
    owners = {i: (p+4, t) if type(entry) is tuple else ExpandedEmissionOwner(
                  entry.position+4, entry.text, tuple((q+4, v) for q, v in entry.rows))
              for i, entry in owners.items() for p, t in [(entry[0], entry[1])]}
    owners.update({4: (0, 'a'), 5: (2, 'b')})
    out, mapped = ProjectionRows.merge_owned_interval(lines, owners, 0, 3, 'a=b')
    assert mapped[4] == mapped[5] == MergedEmissionOwner(0, 'a=b', (4, 5))
    assert mapped[2].rows == ((6, 'intro'), (8, 'map'), (10, 'conclusion'))
    assert set(mapped) == set(owners)
    assert group_emission_owners(mapped, out)[10] == ('conclusion', (2,))


@pytest.mark.parametrize('kind', ['anchor', 'order', 'gap', 'collision', 'stale'])
def test_invalid_expanded_record_rejected(kind):
    lines, owners, _ = expanded()
    entry = owners[2]
    if kind == 'anchor':
        owners[2] = entry._replace(position=6)
    elif kind == 'order':
        owners[2] = entry._replace(rows=(entry.rows[1], entry.rows[0], entry.rows[2]))
    elif kind == 'gap':
        owners[2] = entry._replace(rows=(entry.rows[0], entry.rows[2]))
    elif kind == 'collision':
        owners[9] = (4, 'intro')
    else:
        lines[6] = 'forged'
    with pytest.raises(ValueError):
        group_emission_owners(owners, lines)


def test_actual_direct_sum_rows_belong_to_checked_root(monkeypatch):
    from phase176_r3r55_equality_display_isolated import projection as equality
    from phase179_r29_common_direct_sum_renderer import projection as direct
    from web_app import create_app

    original = equality.project_owned_equality_chains
    original_direct = direct.project_owned_cited_direct_sum
    sources, observations = [], []

    def record_direct(lines, model, owners, references):
        before = (list(lines), dict(owners), dict(references), model.steps, model.citations)
        result = original_direct(lines, model, owners, references)
        assert (lines, owners, references, model.steps, model.citations) == before
        assert result != lines
        sources.append((model, set(owners)))
        return result

    def record_common(lines, model, owners, *, protected=()):
        before, = [keys for passed, keys in sources if passed is model]
        evidence = direct.projection_inputs(model)
        assert evidence is not None and evidence[0] is model.steps[model.root_index]
        block = direct.direct_sum_lines(evidence[0], evidence[1][0])
        root = model.root_index
        entry = owners[root]
        assert isinstance(entry, ExpandedEmissionOwner)
        assert len(entry.rows) == 7 and tuple(t for _, t in entry.rows) == tuple(t for t in block if t.strip())
        groups = group_emission_owners(owners, lines)
        assert all(groups[p] == (t, (root,)) for p, t in entry.rows)
        assert (entry.position, entry.text) == entry.rows[-1] and set(owners) == before
        context = equality.build_owned_equality_projection_context(lines, model, owners, protected=protected)
        assert context is not None and root in context.blocked
        saved = (list(lines), dict(owners), model.steps, model.citations)
        result, mapped = original(lines, model, owners, protected=protected)
        assert result == lines and mapped == owners
        assert (lines, owners, model.steps, model.citations) == saved
        observations.append(True)
        return result, mapped

    monkeypatch.setattr(direct, 'project_owned_cited_direct_sum', record_direct)
    monkeypatch.setattr(equality, 'project_owned_equality_chains', record_common)
    app = create_app()
    app.config.update(TESTING=True)
    assert app.test_client().get('/?n=8&k=7').status_code == 200
    assert observations == [True]
