"""Live verified statement query and fail-closed Flask integration."""
from dataclasses import replace
from html.parser import HTMLParser

import pytest

import web_app
import web_statement_proof as web
from phase182_lemma52_closure import build_lemma52_closure_bridge, lemma52_closure_scope, reconstruct_lemma52_closure
from phase168_r3_41p13_trust_boundary.verification import UnverifiedProofTree
from statement_proof_scope import StatementProof
from phase182_lemma52_double import IndexCase

URL = '/statements?chapter=5&statement=lemma-5-2'


@pytest.fixture(scope='module')
def view():
    return web.build_standard_web_statement_proof_view(web.LEMMA52)


def client():
    app = web_app.create_app()
    app.config.update(TESTING=True)
    return app.test_client()


def test_catalog_is_measured_and_does_not_search(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail('catalog must not perform proof search')
    monkeypatch.setattr(web, 'build_lemma52_closure_bridge', forbidden)
    monkeypatch.setattr(web, 'build_standard_web_statement_proof_view', forbidden)
    c = client()
    home = c.get('/').get_data(as_text=True)
    assert 'href="/statements"' in home and 'Statement query' in home
    assert home.count('class="completed-group-link ') == 33
    page = c.get('/statements')
    assert page.status_code == 200
    html = page.get_data(as_text=True)
    assert 'Completed Statement Explorer' in html and 'Lemma 5.2' in html
    assert 'id="statement-proof-status"' not in html
    assert 'href="/"' in html
    assert web.completed_statements() == (web.LEMMA52,)


def test_current_verified_view_matches_r7(view):
    assert view.entry is web.LEMMA52
    assert (view.inference_count, view.distinct_inference_count, view.given_count) == (204, 76, 16)
    assert len(view.hypotheses) == 3 and len(view.conclusions) == 4
    assert len(view.citations) == 13 and len(view.sections) == 8 and len(view.trace) == 95
    assert set(sid for c in view.citations for sid in c.source_ids) == web._EXPECTED_SOURCES
    assert view.cor37_cited_only is True
    assert 'Lemma 5.2' not in {c.locator for c in view.citations}
    assert 'Lemma 1.1' in {c.locator for c in view.citations}
    assert 'Corollary 3.7' in {c.locator for c in view.citations}
    for row in view.trace:
        assert row.number > 0 and all(0 < p < row.number for p in row.premise_numbers)
        assert row.latex or row.fallback
    assert all(view.trace[r.number-1] is r for s in view.sections for r in s.rows)


def test_ordinary_membership_and_toda_membership_distinct(view):
    assert r'\pi_{i}(S^{3})' in view.hypotheses[0].latex
    assert r'\pi_{i + 2}^{3}' in view.conclusions[2].latex.replace('i+2', 'i + 2')
    assert view.conclusions[2].latex != view.hypotheses[0].latex
    assert all(r.latex for r in view.conclusions)
    assert any(r'4\beta' in (r.latex or '').replace(' ', '') for r in view.trace)
    assert any(r'\forall' in (r.latex or '') for r in view.trace)



def test_all_scope_statements_render_without_forest_and_indexed_case_membership():
    scope = lemma52_closure_scope()
    for statement in scope.hypotheses + scope.conclusions:
        assert web.statement_latex(statement), type(statement).__name__
    member = scope.hypotheses[2]
    latex = web.statement_latex(member)
    # The shared renderer currently leaves alpha as a Unicode math symbol.
    # Compare the same expression without requiring one encoding of alpha.
    normalized = latex.replace(' ', '').replace('α', r'\alpha')
    assert normalized == r'\beta\in\{\eta_{3},2\iota_{4},E\alpha\}_{1}'
    ordinary = replace(member, bracket=replace(member.bracket, index=None))
    assert web.statement_latex(ordinary) == latex.removesuffix('_{1}')
    i = scope.hypotheses[0].group_dimension
    assert web.statement_latex(web.CaseClaim(i, IndexCase.POSITIVE_STEM, member)) == r'i>3\quad\Longrightarrow\quad ' + latex
    assert web.statement_latex(web.CaseClaim(i, IndexCase.LOW_DIMENSION, member)) == r'1\le i\le3\quad\Longrightarrow\quad ' + latex


class StatementHtml(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.links = []
        self.math = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids.append(a['id'])
        if tag == 'a' and 'href' in a:
            self.links.append(a['href'])
        if 'data-latex' in a:
            self.math.append(a['data-latex'])


def test_real_flask_request_runs_current_search_and_verification(monkeypatch):
    original = web.reconstruct_lemma52_closure
    verifier = web.verify_statement_proof
    searches, verified = [], []
    def search(bridge, *, scope):
        searches.append(scope)
        return original(bridge, scope=scope)
    def verify(result, bridge, *, scope):
        verified.append(scope)
        return verifier(result, bridge, scope=scope)
    monkeypatch.setattr(web, 'reconstruct_lemma52_closure', search)
    monkeypatch.setattr(web, 'verify_statement_proof', verify)
    response = client().get(URL)
    html = response.get_data(as_text=True)
    assert response.status_code == 200 and 'id="statement-proof-status"' in html
    assert 'Corollary 3.7' in html and '独立証明' in html
    assert len(searches) == len(verified) == 1 and searches[0] is verified[0]
    parsed = StatementHtml(html)
    assert len(parsed.ids) == len(set(parsed.ids))
    assert all(href[1:] in parsed.ids for href in parsed.links if href.startswith('#'))
    assert sum(x.startswith('statement-step-') for x in parsed.ids) == 95
    assert html.count('class="statement-math statement-conclusion"') == 4
    assert html.count('class="statement-math statement-hypothesis"') == 3
    assert all(parsed.math)


@pytest.mark.parametrize('url,status', [('/statements?chapter=5',400),
    ('/statements?statement=lemma-5-2',400),
    ('/statements?chapter=5&chapter=5&statement=lemma-5-2',400),
    ('/statements?chapter=5&statement=lemma-5-2&statement=x',400),
    ('/statements?chapter=5&statement=lemma-5-2&goal=x',400),
    ('/statements?chapter=4&statement=lemma-5-2',404),
    ('/statements?chapter=5&statement=lemma-5-3',404)])
def test_invalid_query_does_not_search(monkeypatch, url, status):
    def forbidden(*args, **kwargs):
        pytest.fail('unregistered statement must not be searched')
    monkeypatch.setattr(web, 'build_standard_web_statement_proof_view', forbidden)
    response = client().get(url)
    assert response.status_code == status
    html = response.get_data(as_text=True)
    assert 'role="alert"' in html and 'id="statement-proof-status"' not in html


def test_verifier_failure_never_publishes(monkeypatch):
    def reject(*args, **kwargs):
        raise UnverifiedProofTree('test private failure')
    monkeypatch.setattr(web, 'verify_statement_proof', reject)
    response = client().get(URL)
    assert response.status_code == 503
    html = response.get_data(as_text=True)
    assert 'role="alert"' in html and 'id="statement-proof-status"' not in html
    assert 'test private failure' not in html


def test_missing_source_never_publishes(monkeypatch):
    bridge = build_lemma52_closure_bridge()
    missing = replace(bridge, proof_links=tuple(l for l in bridge.proof_links if l.assertion_id != web.PRIMARY_ID))
    monkeypatch.setattr(web, 'build_lemma52_closure_bridge', lambda: missing)
    response = client().get(URL)
    assert response.status_code == 503
    assert 'id="statement-proof-status"' not in response.get_data(as_text=True)


def test_incomplete_result_never_publishes(monkeypatch):
    original = web.reconstruct_lemma52_closure
    def incomplete(bridge, *, scope):
        result = original(bridge, scope=scope)
        return StatementProof(scope, result.roots[:3])
    monkeypatch.setattr(web, 'reconstruct_lemma52_closure', incomplete)
    response = client().get(URL)
    assert response.status_code == 503
    assert 'id="statement-proof-status"' not in response.get_data(as_text=True)


def test_narrative_missing_anchor_never_publishes(monkeypatch):
    monkeypatch.setattr(web, '_NARRATIVE', web._NARRATIVE + (('bad', 'bad', ('not an actual rule',)),))
    response = client().get(URL)
    assert response.status_code == 503
    assert 'id="statement-proof-status"' not in response.get_data(as_text=True)


def test_group_route_unchanged_and_no_statement_search(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail('group query must not run statement search')
    monkeypatch.setattr(web, 'build_standard_web_statement_proof_view', forbidden)
    response = client().get('/?n=3&k=3')
    html = response.get_data(as_text=True)
    assert response.status_code == 200 and 'id="group-proof-conclusion"' in html
    assert 'generic-complete-proof' in html and 'id="statement-proof-status"' not in html
