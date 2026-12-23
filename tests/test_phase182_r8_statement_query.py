"""Live verified statement query and fail-closed Flask integration."""
from dataclasses import replace
from html.parser import HTMLParser

import pytest

import web_app
import web_statement_proof as web
from phase182_lemma52_closure import build_lemma52_closure_bridge, lemma52_closure_scope, reconstruct_lemma52_closure
from phase168_r3_41p13_trust_boundary.verification import UnverifiedProofTree
from statement_proof_scope import StatementProof
from phase165_r52_partial_proof import ProofResult, ProofSearchStatus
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
    assert view.citations is view.narrative_model.citations
    assert len(view.trace) == 95 and view.rendered_lines
    assert len(view.narrative_model.steps) == 223
    assert len(view.narrative_model.root_indices) == 4
    assert len(view.narrative_model.hypothesis_indices) == 3
    assert view.narrative_model.root_index is None and view.narrative_model.target is None
    assert any(c.statement_bodies for c in view.citations)
    assert set(sid for c in view.citations for sid in c.assertion_ids) == web._EXPECTED_SOURCES
    assert view.cor37_cited_only is True
    assert 'Lemma 5.2' not in {c.reference.locator for c in view.citations}
    assert {'Lemma 1.1', 'LABEL lem:double-coset'} & {c.reference.locator for c in view.citations}
    assert 'Corollary 3.7' in {c.reference.locator for c in view.citations}
    for row in view.trace:
        assert row.number > 0 and all(0 < p < row.number for p in row.premise_numbers)
        assert row.latex or row.fallback
    assert all(1 <= n <= len(view.citations) for row in view.trace for n in row.citation_numbers)
    assert not hasattr(web, '_NARRATIVE')
    assert not hasattr(view, 'sections')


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
    original = web._build_lemma52_closure_candidate
    verifier = web.verify_statement_proof
    renderer = web.render_model_backed_narrative_markdown
    searches, verified, rendered = [], [], []
    def render(result, model, **kwargs):
        rendered.append((result, model))
        return renderer(result, model, **kwargs)
    def search(bridge, *, scope):
        searches.append(scope)
        return original(bridge, scope=scope)
    def verify(result, bridge, *, scope):
        verified.append(scope)
        return verifier(result, bridge, scope=scope)
    monkeypatch.setattr(web, '_build_lemma52_closure_candidate', search)
    monkeypatch.setattr(web, 'verify_statement_proof', verify)
    monkeypatch.setattr(web, 'render_model_backed_narrative_markdown', render)
    response = client().get(URL)
    html = response.get_data(as_text=True)
    assert response.status_code == 200 and 'id="statement-proof-status"' in html
    assert 'Corollary 3.7' in html and '独立証明' in html
    assert len(searches) == len(verified) == len(rendered) == 1 and searches[0] is verified[0]
    result, model = rendered[0]
    assert isinstance(result, ProofResult)
    assert result.source_scope is searches[0]
    assert all(model.steps[i] is root for i, root in zip(model.root_indices, result.roots))
    assert all(model.steps[i] is result.source_scope.hypothesis_step(h)
               for i, h in zip(model.hypothesis_indices, result.source_scope.hypotheses))
    assert 'id="statement-proof-rendered-lines"' in html
    assert 'class="group-proof-rendered-line"' in html
    assert 'class="statement-trace-link"' not in html
    assert '群構造を決定する' not in html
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
    original = web._build_lemma52_closure_candidate
    def incomplete(bridge, *, scope):
        result = original(bridge, scope=scope)
        # A structural result may be partial, but the public route must reject it.
        return replace(result, status=ProofSearchStatus.PARTIAL,
                       conclusions=result.conclusions[:3], roots=result.roots[:3],
                       recorded_steps=result.roots[:3], open_goals=(result.conclusions[3],))
    monkeypatch.setattr(web, '_build_lemma52_closure_candidate', incomplete)
    response = client().get(URL)
    assert response.status_code == 503
    assert 'id="statement-proof-status"' not in response.get_data(as_text=True)


def test_shared_renderer_failure_never_publishes(monkeypatch):
    def reject(*args, **kwargs):
        raise ValueError('test shared display failure')
    monkeypatch.setattr(web, 'render_model_backed_narrative_markdown', reject)
    response = client().get(URL)
    assert response.status_code == 503
    assert 'id="statement-proof-status"' not in response.get_data(as_text=True)
    assert 'test shared display failure' not in response.get_data(as_text=True)


def test_group_route_unchanged_and_no_statement_search(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail('group query must not run statement search')
    monkeypatch.setattr(web, 'build_standard_web_statement_proof_view', forbidden)
    response = client().get('/?n=3&k=3')
    html = response.get_data(as_text=True)
    assert response.status_code == 200 and 'id="group-proof-conclusion"' in html
    assert 'generic-complete-proof' in html and 'id="statement-proof-status"' not in html


def test_scoped_model_binding_preserves_exact_roots_and_conditions():
    from phase168_r3_4_link_bridge import build_linked_proof_narrative_model
    from phase168_r3_12_body_binding import build_narrative_body_lines
    from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
    from phase168_r3_3_proof_narrative_model import root_ancestor_step_indices
    from tests.test_phase183_r5b3c_root_equality_chains import assert_root_display
    bridge = build_lemma52_closure_bridge()
    scope = lemma52_closure_scope()
    result = reconstruct_lemma52_closure(bridge, scope=scope)
    model = build_linked_proof_narrative_model(result, bridge)
    body = build_narrative_body_lines(result, model)
    assert tuple(line.step_index for line in body if line.role == 'root') == model.root_indices
    assert set(line.step_index for line in body if line.role == 'hypothesis') == set(model.hypothesis_indices)
    ancestors = frozenset().union(*(root_ancestor_step_indices(model.steps, i) for i in model.root_indices))
    assert all(i in ancestors for c in model.citations for i in c.step_indices)
    markdown = render_model_backed_narrative_markdown(result, model)
    assert markdown.count('使用する結果') == 1
    assert '群構造を決定する' not in markdown
    assert '$i>3$ のとき' in markdown and r'$1\le i\le3$ のとき' in markdown
    assert 'いずれの場合も' in markdown
    assert r'任意の $γ\in \pi_{i + 2}(S^{4})$ に対し' in markdown
    assert r'任意の $δ\in \pi_{i + 1}(S^{3})$ に対し' in markdown
    assert '二つの不定性部分群はいずれも零' in markdown
    for line in body:
        if line.role == 'root':
            assert_root_display(markdown, line.step_index, line.statement_latex)
    for line in body:
        if isinstance(model.steps[line.step_index].conclusion, web.CaseClaim):
            assert r'\Longrightarrow' in line.statement_latex
    with pytest.raises(ValueError):
        build_narrative_body_lines(result, replace(model, root_indices=model.root_indices[:-1]))
    with pytest.raises(ValueError):
        build_narrative_body_lines(result, replace(model, hypothesis_indices=model.hypothesis_indices[:-1]))
