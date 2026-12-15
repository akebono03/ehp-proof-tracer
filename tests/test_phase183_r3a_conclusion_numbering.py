"""R3A: number only multiple conclusions in their verified display order."""
from html.parser import HTMLParser
from types import SimpleNamespace

import pytest


class ConclusionDOM(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.events = []
        self.math = []
        self.ids = []
        self.hrefs = []
        self.number = None
        self.feed(html)
        self.close()
        assert self.number is None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = attrs.get('class', '').split()
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if 'href' in attrs:
            self.hrefs.append(attrs['href'])
        if 'data-latex' in attrs:
            self.math.append(attrs['data-latex'])
        if 'statement-conclusion-number' in classes:
            assert tag == 'span' and 'data-latex' not in attrs
            assert self.number is None
            self.number = []
        if 'statement-conclusion' in classes:
            assert tag == 'div' and self.number is None
            self.events.append(('math', attrs['data-latex']))

    def handle_data(self, data):
        if self.number is not None:
            self.number.append(data)

    def handle_endtag(self, tag):
        if tag == 'span' and self.number is not None:
            self.events.append(('number', ''.join(self.number).strip()))
            self.number = None


def synthetic_view(values):
    return SimpleNamespace(
        entry=SimpleNamespace(title='Synthetic display fixture'),
        hypotheses=(), conclusions=tuple(SimpleNamespace(latex=v) for v in values),
        citations=(), rendered_lines=(), trace=(), distinct_inference_count=0,
        given_count=0, inference_count=0, index_domain='', cor37_cited_only=False,
    )


def expected_events(values):
    events = []
    for index, value in enumerate(values, 1):
        if len(values) > 1:
            events.append(('number', f'({index})'))
        events.append(('math', value))
    return events


@pytest.mark.parametrize('count', [0, 1, 2, 4, 6])
def test_conclusion_numbering_is_generic_and_does_not_change_math(count):
    from flask import render_template
    from web_app import create_app

    values = tuple('x=y' if i % 2 else 'u=v' for i in range(count))
    app = create_app()
    with app.test_request_context('/statements'):
        html = render_template('statement_query.html', catalog=(),
                               view=synthetic_view(values), error=None)
    parsed = ConclusionDOM(html)
    assert parsed.events == expected_events(values)
    assert parsed.math == list(values)
    assert html.count('class="statement-numbered-conclusion"') == (count if count > 1 else 0)


def test_live_numbering_follows_verified_conclusion_order():
    from web_app import create_app
    from web_statement_proof import lemma52_closure_scope, statement_latex

    app = create_app()
    app.config.update(TESTING=True)
    client = app.test_client()
    response = client.get('/statements?chapter=5&statement=lemma-5-2')
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    values = tuple(statement_latex(c) for c in lemma52_closure_scope().conclusions)
    parsed = ConclusionDOM(html)
    assert len(values) == 4 and parsed.events == expected_events(values)
    assert len(parsed.math) == 194 and len(parsed.ids) == len(set(parsed.ids)) == 117
    assert all(href[1:] in parsed.ids for href in parsed.hrefs if href.startswith('#'))
    assert 'class="statement-conclusion-number"' not in client.get('/?n=9&k=7').get_data(as_text=True)
