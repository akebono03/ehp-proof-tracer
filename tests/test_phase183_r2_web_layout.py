"""R2: move only the shared HTML reference block; keep typed anchor ownership."""
from html.parser import HTMLParser
from pathlib import Path
from types import SimpleNamespace

import pytest
from flask import render_template

from web_app import create_app
from web_group_navigation import prior_group_link_rows
from web_group_proof_common import _build_group_proof_rendered_lines
from web_prior_group_proof_links import PriorGroupProofLink


class ProofDOM(HTMLParser):
    """Collect complete direct child rows, including their text, math and links."""

    def __init__(self, html, container_id):
        super().__init__(convert_charrefs=True)
        self.container_id = container_id
        self.depth = 0
        self.rows = []
        self.current = None
        self.ids = []
        self.hrefs = []
        self.math = []
        self.feed(html)
        self.close()
        assert self.depth == 0 and self.current is None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if 'href' in attrs:
            self.hrefs.append(attrs['href'])
        if 'data-latex' in attrs:
            self.math.append(attrs['data-latex'])
        if not self.depth:
            if tag == 'div' and attrs.get('id') == self.container_id:
                self.depth = 1
            return
        if self.depth == 1 and self.current is None:
            assert tag in ('div', 'h4', 'hr'), tag
            self.current = []
        assert self.current is not None
        self.current.append(('start', tag, tuple(sorted(attrs.items()))))
        if tag == 'hr':
            self.rows.append(tuple(self.current))
            self.current = None
        elif tag == 'div':
            self.depth += 1

    def handle_endtag(self, tag):
        if not self.depth:
            return
        if self.current is not None:
            self.current.append(('end', tag))
        if tag == 'div':
            self.depth -= 1
        if self.current is not None and self.depth == 1 and tag in ('div', 'h4'):
            self.rows.append(tuple(self.current))
            self.current = None

    def handle_data(self, data):
        if self.current is not None and data.strip():
            self.current.append(('data', data.strip()))


def _row_text(row):
    return ' '.join(event[1] for event in row if event[0] == 'data')


def _reference_boundary(rows):
    separator, = [i for i, row in enumerate(rows) if row[0][:2] == ('start', 'hr')]
    heading, = [i for i, row in enumerate(rows)
                if row[0][:2] == ('start', 'h4') and _row_text(row) == '使用する結果']
    assert separator > 0 and heading == separator + 1 and heading < len(rows) - 1
    return separator, heading


def _view(markdown):
    return SimpleNamespace(
        partial_result=False, mode='narrative',
        rendered_lines=_build_group_proof_rendered_lines(markdown),
        prior_group_links=(PriorGroupProofLink(4, 7, 7, 7),),
    )


def _render(view):
    app = create_app()
    with app.test_request_context('/'):
        html = render_template('proof_rendered_lines.html',
                               rendered_lines=view.rendered_lines,
                               prior_group_link_rows=prior_group_link_rows(view))
    return ProofDOM('<div id="synthetic">' + html + '</div>', 'synthetic')


@pytest.mark.parametrize('ref,proof', [('使用する結果', '証明'),
                                      ('## 使用する結果', '## 証明')])
def test_both_heading_spellings_move_only_html_and_preserve_anchor(ref, proof):
    markdown = (f'{ref}\n\n**[R4] Proposition 5.1.**\n\n$u=v$.\n\n'
                f'---\n\n{proof}\n\n**[R4] body marker.**\n\n$x=y$.\n\n□\n')
    view = _view(markdown)
    old = view.rendered_lines
    old_heading = next(i for i, row in enumerate(old) if row.kind == 'heading')
    old_separator = next(i for i, row in enumerate(old) if row.kind == 'separator')
    assert old_heading == 0 < old_separator
    rows = _render(view).rows
    separator, heading = _reference_boundary(rows)
    assert _row_text(rows[separator - 1]) == '□'
    assert 'body marker' in _row_text(rows[0])
    assert 'Proposition 5.1' in _row_text(rows[heading + 1])
    assert 'View group proof' in _row_text(rows[heading + 1])
    assert all('View group proof' not in _row_text(row) for row in rows[:separator])
    assert view.rendered_lines is old
    view.rendered_lines = old[old_separator + 1:] + (old[old_separator],) + old[:old_separator]
    assert _render(view).rows == rows


def test_missing_duplicate_or_misplaced_boundaries_fail_closed():
    view = _view('## 使用する結果\n\n**[R4] Source.**\n\n---\n\n## 証明\n\n□\n')
    header, anchor, separator, body = view.rendered_lines
    for lines in (
        (header, anchor, body),
        (header, header, anchor, separator, body),
        (header, anchor, separator, separator, body),
        (header, anchor, anchor, separator, body),
        (body, separator, header, anchor, anchor),
        (body, separator, anchor, header, anchor),
        (body, separator, header, anchor, header),
        (separator, header, anchor),
    ):
        view.rendered_lines = lines
        assert prior_group_link_rows(view) == {}
        assert all('View group proof' not in _row_text(row) for row in _render(view).rows)


def test_partial_diagnostics_are_kept_before_reference_section():
    view = _view('## 証明対象\n\n$x$\n\n## 使用する結果\n\n参照なし。\n\n'
                 '---\n\n## 証明\n\n**探索状態：証明未完成**\n\n'
                 '## 未解決 Goal\n\n- $x$\n\n## 探索診断\n\n- diagnostic\n')
    view.partial_result = True
    rows = _render(view).rows
    separator, _ = _reference_boundary(rows)
    body = '\n'.join(_row_text(row) for row in rows[:separator])
    assert '証明未完成' in body and '未解決 Goal' in body and 'diagnostic' in body
    assert 'View group proof' not in body


def test_real_group_and_statement_dom_order():
    app = create_app()
    app.config.update(TESTING=True)
    client = app.test_client()
    for url, container in (
        ('/?n=9&k=7', 'group-proof-rendered-lines'),
        ('/statements?chapter=5&statement=lemma-5-2', 'statement-proof-rendered-lines'),
    ):
        response = client.get(url)
        assert response.status_code == 200
        html = response.get_data(as_text=True)
        parsed = ProofDOM(html, container)
        separator, heading = _reference_boundary(parsed.rows)
        assert _row_text(parsed.rows[separator - 1]) == '□'
        assert all('View group proof' not in _row_text(row) for row in parsed.rows[:separator])
        assert len(parsed.ids) == len(set(parsed.ids))
        if container.startswith('statement'):
            section_headings = [row for row in parsed.rows if row[0][:2] == ('start', 'h4')
                                and _row_text(row) in tuple(f'({n}) の証明' for n in range(1, 5))]
            assert len(section_headings) == 4
            assert len(parsed.rows) - len(section_headings) == 112
            assert html.index('id="statement-proof-rendered-lines"') < html.index('使用する結果') < html.index('id="statement-trace"')
            assert all(href[1:] in parsed.ids for href in parsed.hrefs if href.startswith('#'))
        else:
            assert any('View group proof (n=7, k=7)' in _row_text(row) for row in parsed.rows[heading+1:])


def test_compact_style_is_scoped_to_statement_assumptions_and_conclusions():
    css = (Path(__file__).resolve().parents[1] / 'static' / 'web_style.css').read_text(encoding='utf-8')
    selector = '.statement-hypothesis .katex-display,\n.statement-conclusion .katex-display {'
    _, found, tail = css.partition(selector)
    assert found
    block = tail.split('}', 1)[0]
    assert 'margin-top: 0.15rem;' in block and 'margin-bottom: 0.15rem;' in block
    assert 'overflow' not in block and 'height' not in block
