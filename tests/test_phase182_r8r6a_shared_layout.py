"""Both verified Web proof types share the same narrative layout contract."""
from html.parser import HTMLParser
from pathlib import Path

from web_app import create_app


class ProofLayout(HTMLParser):
    def __init__(self, html, section_id):
        super().__init__(convert_charrefs=True)
        self.section_id = section_id
        self.in_section = False
        self.in_body = False
        self.body_depth = 0
        self.body_attrs = None
        self.headings = []
        self.heading = None
        self.separators = 0
        self.math_count = 0
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'section' and attrs.get('aria-labelledby') == self.section_id:
            self.in_section = True
        if not self.in_section:
            return
        if tag == 'div' and 'proof-rendered-lines' in attrs.get('class', '').split():
            assert self.body_attrs is None
            self.body_attrs = attrs
            self.in_body = True
        if self.in_body and tag == 'div':
            self.body_depth += 1
        if tag in ('h3', 'h4'):
            self.heading = (tag, self.in_body, [])
        if self.in_body:
            if tag == 'hr' and 'group-proof-section-separator' in attrs.get('class', '').split():
                self.separators += 1
            if 'data-latex' in attrs:
                self.math_count += 1

    def handle_data(self, data):
        if self.heading is not None:
            self.heading[2].append(data)

    def handle_endtag(self, tag):
        if self.heading is not None and tag == self.heading[0]:
            kind, inside, chunks = self.heading
            self.headings.append((kind, inside, ' '.join(''.join(chunks).split())))
            self.heading = None
        if self.in_body and tag == 'div':
            self.body_depth -= 1
            if self.body_depth == 0:
                self.in_body = False
        if tag == 'section' and self.in_section:
            self.in_section = False


def test_group_and_statement_use_shared_narrative_layout():
    app = create_app()
    app.config.update(TESTING=True)
    client = app.test_client()
    for url, heading, body in (
        ('/?n=3&k=3', 'group-proof-heading', 'group-proof-rendered-lines'),
        ('/statements?chapter=5&statement=lemma-5-2', 'statement-proof-heading', 'statement-proof-rendered-lines'),
    ):
        response = client.get(url)
        assert response.status_code == 200
        parsed = ProofLayout(response.get_data(as_text=True), heading)
        assert parsed.body_attrs is not None
        assert parsed.body_attrs['id'] == body
        assert parsed.body_attrs['data-proof-mode'] == 'narrative'
        assert parsed.headings.count(('h3', False, 'Proof')) == 1
        assert parsed.headings.count(('h4', True, '使用する結果')) == 1
        assert parsed.headings.index(('h3', False, 'Proof')) < parsed.headings.index(('h4', True, '使用する結果'))
        assert parsed.separators == 1
        assert parsed.math_count > 0


def test_common_styles_target_shared_class_and_keep_existing_values():
    css = (Path(__file__).resolve().parents[1] / 'static' / 'web_style.css').read_text(encoding='utf-8')
    assert '#group-proof-rendered-lines' not in css
    for selector, declarations in (
        ('.proof-rendered-lines', ('max-width: 52rem;', 'margin-left: auto;', 'margin-right: auto;')),
        ('.proof-rendered-lines .group-proof-rendered-line', ('line-height: 1.75;',)),
        ('.proof-rendered-lines .group-proof-rendered-inline-math', ('display: inline;',)),
        ('.proof-rendered-lines .group-proof-rendered-display-math', ('margin-top: 0.5rem;', 'margin-bottom: 0.5rem;')),
        ('.proof-rendered-lines .katex-display', ('margin-top: 0.5rem;', 'margin-bottom: 0.5rem;')),
    ):
        before, found, after = css.partition(selector + ' {')
        assert found, selector
        block = after.split('}', 1)[0]
        assert all(declaration in block for declaration in declarations)
