"""R4: typed links survive the canonical handoff and actual Flask rendering."""
from dataclasses import replace
from html.parser import HTMLParser
from urllib.parse import parse_qs, urlsplit

import pytest

import phase165_r52_r3_web_adapter as adapter
import phase165_r55_nk_only_goal as search
import phase168_r3_41p13_trust_boundary as boundary
import web_app
from phase165_r52_partial_proof import ProofSearchStatus, make_partial_proof_result
from tests.test_phase181_r3_prior_group_proof_links import EXPECTED, measured
from web_completed_group_catalog import completed_groups
from web_group_navigation import completed_group_grid, prior_group_link_rows
from web_prior_group_proof_links import PriorGroupProofLink


class NavigationAnchors(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.catalog = []
        self.prior = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        if tag != "a":
            return
        attrs = dict(attrs)
        classes = attrs.get("class", "").split()
        if "completed-group-link" in classes:
            self.catalog.append(attrs)
        if "prior-group-proof-link" in classes:
            self.prior.append(attrs)


def _client():
    app = web_app.create_app()
    app.config.update(TESTING=True)
    return app.test_client()


def _coords(attrs):
    return int(attrs["data-n"]), int(attrs["data-k"])


def _assert_href(attrs):
    n, k = _coords(attrs)
    parts = urlsplit(attrs["href"])
    assert parts.path == "/" and not parts.netloc and not parts.scheme
    assert parse_qs(parts.query) == {"n": [str(n)], "k": [str(k)]}
    assert parts.fragment == "group-proof-heading"


def test_home_catalog_has_33_links_and_no_search(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("opening the catalog must not perform a search")
    monkeypatch.setattr(search, "search_group_from_registered_goal", forbidden)
    monkeypatch.setattr(web_app, "build_standard_web_group_query_view", forbidden)
    monkeypatch.setattr(web_app, "build_group_proof_progress_view", forbidden)
    monkeypatch.setattr(web_app, "build_standard_web_group_proof_view", forbidden)
    response = _client().get("/")
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    assert 'id="completed-group-explorer"' in html
    assert ':not(#completed-group-explorer)' in html
    assert '<details open>' in html
    assert 'not necessarily incomplete' in html
    assert 'id="group-proof-conclusion"' not in html
    anchors = NavigationAnchors(html)
    assert len(anchors.catalog) == 33 and not anchors.prior
    assert {_coords(a) for a in anchors.catalog} == {(e.n, e.k) for e in completed_groups()}
    for attrs in anchors.catalog:
        _assert_href(attrs)
        entry, = [e for e in completed_groups() if (e.n, e.k) == _coords(attrs)]
        assert entry.category.value in attrs["class"].split()
    columns, rows = completed_group_grid()
    assert columns == tuple(range(2, 10))
    assert tuple(k for k, cells in rows) == tuple(range(1, 8))
    assert sum(cell is None for _, cells in rows for cell in cells) == 23


def test_all_33_canonical_views_and_html_preserve_links_and_proof(measured, monkeypatch):
    actual = set()
    client = _client()
    calls = []
    def catalog_view(*, n, k, require_catalog_match):
        assert require_catalog_match is True
        calls.append((n, k))
        return measured[(n, k)][3]
    monkeypatch.setattr(web_app, "build_standard_web_group_proof_view", catalog_view)
    for (n, k), (result, model, bridge, view) in measured.items():
        # Re-render the identical model with no navigation metadata. No search.
        baseline = adapter.build_partial_web_group_proof_view(result, narrative_model=model)
        assert view.rendered_lines == baseline.rendered_lines
        assert view.steps == baseline.steps and view.conclusion_latex == baseline.conclusion_latex
        assert baseline.prior_group_links == ()
        rows = prior_group_link_rows(view)
        assert sum(len(links) for links in rows.values()) == len(view.prior_group_links)
        for row, links in rows.items():
            for link in links:
                assert view.rendered_lines[row].segments[0].value.startswith(f"[R{link.citation_number}] ")
                actual.add((n, k, link.citation_number, link.step_index, link.n, link.k))
        response = client.get(f"/?n={n}&k={k}")
        html = response.get_data(as_text=True)
        assert response.status_code == 200 and 'id="group-proof-conclusion"' in html
        assert 'generic-complete-proof' in html and '<details open>' not in html
        anchors = NavigationAnchors(html)
        assert len(anchors.catalog) == 33
        assert len(anchors.prior) == len(view.prior_group_links)
        rendered = {(int(a["data-citation-number"]), int(a["data-step-index"]), *_coords(a))
                    for a in anchors.prior}
        assert rendered == {(l.citation_number, l.step_index, l.n, l.k) for l in view.prior_group_links}
        for attrs in anchors.prior:
            _assert_href(attrs)
    assert len(calls) == len(measured) == 33
    assert actual == EXPECTED and len(actual) == 35
    assert len({row[-2:] for row in actual}) == 24


def test_real_post_and_follow_link_use_single_search_and_verifier(monkeypatch):
    real_search = search.search_group_from_registered_goal
    real_verify = boundary.verify_proof_tree_for_narrative
    calls, checked = [], []
    def record_search(**kwargs):
        calls.append((kwargs["n"], kwargs["k"], kwargs.get("goal")))
        return real_search(**kwargs)
    def record_verify(result, bridge, **kwargs):
        checked.append(result.target)
        return real_verify(result, bridge, **kwargs)
    def forbidden(*args, **kwargs):
        pytest.fail("catalog navigation must not run a second group-query search")
    monkeypatch.setattr(search, "search_group_from_registered_goal", record_search)
    monkeypatch.setattr(boundary, "verify_proof_tree_for_narrative", record_verify)
    monkeypatch.setattr(web_app, "build_standard_web_group_query_view", forbidden)
    client = _client()
    origin = client.post("/", data={"form_kind": "group_proof_progress", "n": "9", "k": "7"})
    assert origin.status_code == 200
    link, = NavigationAnchors(origin.get_data(as_text=True)).prior
    assert link["data-citation-number"] == "4" and _coords(link) == (7, 7)
    assert calls == [(9, 7, None)] and len(checked) == 1
    destination = client.get(link["href"].split("#", 1)[0])
    html = destination.get_data(as_text=True)
    assert destination.status_code == 200
    assert 'generic-complete-proof' in html and 'id="group-proof-conclusion"' in html
    assert r'\pi_{14}^{7}' in html
    assert calls == [(9, 7, None), (7, 7, None)] and len(checked) == 2
    assert checked[0].sphere_dimension == 9 and checked[1].sphere_dimension == 7


@pytest.mark.parametrize("url", ["/?n=7", "/?k=7", "/?n=7&n=8&k=7", "/?n=x&k=7",
                                  "/?n=1&k=7", "/?n=7&k=-1", "/?n=15&k=0", "/?n=2&k=8"])
def test_invalid_or_unmeasured_get_never_searches(url, monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("invalid or unmeasured catalog request must not search")
    monkeypatch.setattr(search, "search_group_from_registered_goal", forbidden)
    response = _client().get(url)
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    assert 'role="alert"' in html and 'id="group-proof-conclusion"' not in html
    assert not NavigationAnchors(html).prior


def test_catalog_current_mismatch_or_unverified_result_not_displayed(measured, monkeypatch):
    import phase165_r52_r9_shared_math as shared
    import phase169_r10e4_ordered_db_prior.db_prior as db
    result, model, bridge, view = measured[(7, 7)]
    def replay(**kwargs):
        kwargs["context_sink"](bridge)
        return result
    monkeypatch.setattr(shared, "build_shared_typed_bridge", lambda: bridge)
    monkeypatch.setattr(search, "search_group_from_registered_goal", replay)
    client = _client()
    with monkeypatch.context() as patch:
        patch.setattr(db, "exact_prior_database_result", lambda *args: object())
        html = client.get("/?n=7&k=7").get_data(as_text=True)
        assert 'Current proof does not match' in html
        assert 'id="group-proof-conclusion"' not in html
    def reject(*args, **kwargs):
        raise boundary.UnverifiedProofTree("test rejection")
    monkeypatch.setattr(boundary, "verify_proof_tree_for_narrative", reject)
    html = client.get("/?n=7&k=7").get_data(as_text=True)
    assert 'test rejection' in html and 'id="group-proof-conclusion"' not in html
    assert not NavigationAnchors(html).prior


def test_catalog_current_partial_result_is_not_promoted(measured, monkeypatch):
    import phase165_r52_r9_shared_math as shared
    result, model, bridge, view = measured[(7, 7)]
    partial = make_partial_proof_result(n=7, k=7, status=ProofSearchStatus.SEARCH_FAILED,
                                       open_goals=(result.conclusion,), diagnostics=("test incomplete",))
    monkeypatch.setattr(shared, "build_shared_typed_bridge", lambda: bridge)
    monkeypatch.setattr(search, "search_group_from_registered_goal", lambda **kwargs: partial)
    html = _client().get("/?n=7&k=7").get_data(as_text=True)
    assert 'The current search did not complete' in html
    assert 'generic-partial-proof' in html and 'Proof target' in html
    assert 'generic-complete-proof' not in html and not NavigationAnchors(html).prior


def test_citation_anchor_missing_or_duplicate_fails_closed(measured):
    view = measured[(9, 7)][3]
    assert view.prior_group_links == (PriorGroupProofLink(4, 7, 7, 7),)
    row, = prior_group_link_rows(view)
    lines = view.rendered_lines
    assert prior_group_link_rows(replace(view, rendered_lines=lines[:row] + lines[row+1:])) == {}
    assert prior_group_link_rows(replace(view, rendered_lines=lines[:row] + (lines[row],) + lines[row:])) == {}
    with pytest.raises(ValueError, match="complete narrative"):
        replace(view, partial_result=True)
