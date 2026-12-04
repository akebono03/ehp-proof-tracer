"""The common Reference projection shows only the reviewed source clauses."""
from dataclasses import replace

import pytest

from phase168_r3_37c_reference_projection import project_reference_bodies
from phase182_lemma52_closure import (
    PRIMARY_ID, PRIMARY_DIGEST, Toda43PrimaryGroupDefinition,
    build_lemma52_closure_bridge,
)
from phase182_lemma52_double import DOUBLE_REVIEWED
from phase182_lemma52_hopf import REVIEWED
from unified_statement_registry import AssertionOrigin, UnifiedStatementRegistry
from web_statement_proof import LEMMA52, build_standard_web_statement_proof_view
from web_app import create_app


ROWS = REVIEWED + DOUBLE_REVIEWED + (
    (PRIMARY_ID.removeprefix('phase182:typed:'), '(4.3)', 6600,
     PRIMARY_DIGEST, Toda43PrimaryGroupDefinition()),
)
EXPECTED_FRAGMENTS = {
    '(2.1)': (r'\alpha\circ(\beta_1\pm\beta_2)', r'\circ E\beta'),
    'Proposition 2.6': (r'\beta\in\pi_k(K)', r'E(\alpha\circ\beta)=\beta\circ\gamma=0',
                        r'-\Delta^{-1}(\alpha\circ\beta)\circ E^2\gamma'),
    'Lemma 4.5': ('n=2,4,8', r'\pi_{i-1}(S^{n-1})', '単射', r'(r\iota_{n-1})\circ\beta=r\beta'),
    'LABEL lem:double-coset': (r'$[E^{n+1}W,Z]$ がアーベル群, 特に $n>0$ の場合,', '剰余類', r'[E^{n+1}X,Z]\circ E^{n+1}\gamma', r'\alpha\circ E^n([EW,Y])'),
    'Proposition 1.2': (r'\alpha,\beta,\gamma$ のいずれかが $0$', r'0\in\{\alpha,E^n\beta,E^n\gamma\}_n'),
    'Proposition 1.3': ('n\\ge0', r'-E\{\alpha,E^n\beta,E^n\gamma\}_n', r'\subset'),
    'Proposition 1.4': (r'\gamma\circ\delta=0', r'(-1)^{n+1}', r'\circ E^{n+1}\delta'),
    'Corollary 3.7': (r'r\equiv2\pmod{4}', 'k>0', r'r\beta=0', r'E\beta\circ\eta_{m+k+1}\in'),
    '(4.3)': (r'\pi_i^n:=\begin{cases}', r'E^{-1}(\pi_{2n}(S^{n+1};2))', r'i\ne n,2n-1'),
}


@pytest.fixture(scope='module')
def bridge():
    return build_lemma52_closure_bridge()


@pytest.mark.parametrize('row', ROWS, ids=[r[1] for r in ROWS])
def test_reviewed_clause_has_body_in_common_projection(bridge, row):
    sid, locator, position, digest, schema = row
    key = 'phase182:typed:' + sid
    body = project_reference_bodies(bridge.registry, (key,), scoped=True)
    assert len(body) == 1
    assert all(fragment in body[0] for fragment in EXPECTED_FRAGMENTS[locator])
    assert project_reference_bodies(bridge.registry, (key,)) == body
    assert body[0].count('$') % 2 == 0
    for redundant in ('懸垂に関する条項', 'のみを引用する', 'の条項を引用する',
                      '定義された Toda bracket', 'の場合を引用する', '定義された $'):
        assert redundant not in body[0]
    if locator == 'Corollary 3.7':
        assert r'r\not\equiv' not in body[0]
        assert r'$r\equiv2\pmod{4}$ のとき,' in body[0]
        assert body[0].index(r'$r\beta=0$') < body[0].index(r'$r\equiv2\pmod{4}$')
    if locator == 'Proposition 1.3':
        assert r'\Omega_0' not in body[0]


@pytest.mark.parametrize('alteration', ['scope', 'locator', 'position', 'archive', 'schema'])
def test_changed_source_does_not_project_reviewed_clause(bridge, alteration):
    sid, locator, position, digest, schema = REVIEWED[1]
    key = 'phase182:typed:' + sid
    original = bridge.registry.assertion(key)
    registry = UnifiedStatementRegistry()
    for ref in bridge.registry._references.values():
        if ref.reference_id == original.reference_id:
            if alteration == 'locator':
                ref = replace(ref, locator='other source')
            if alteration == 'position':
                ref = replace(ref, publication_position=position + 1)
        registry.add_reference(ref)
    for entry in bridge.registry._assertions.values():
        if entry.assertion_id == key:
            if alteration == 'scope':
                entry = replace(entry, scope=('reviewed adopted source schema', sid, 'bad digest'))
            if alteration == 'schema':
                entry = replace(entry, content=replace(schema, formula='unreviewed formula'))
        if (alteration == 'archive' and entry.reference_id == original.reference_id
                and entry.origin is AssertionOrigin.SOURCE_ARCHIVE):
            entry = replace(entry, content={**entry.content, 'source_text': 'altered'})
        registry.add_assertion(entry)
    assert project_reference_bodies(registry, (key,), scoped=True) == ()


def test_all_live_reference_bodies_and_original_proof_counts():
    view = build_standard_web_statement_proof_view(LEMMA52)
    assert len(view.citations) == 13
    assert all(c.statement_bodies for c in view.citations)
    assert (view.inference_count, view.distinct_inference_count, view.given_count) == (204, 76, 16)
    assert len(view.narrative_model.steps) == 223
    assert len(view.narrative_model.root_indices) == 4
    assert len(view.narrative_model.hypothesis_indices) == 3
    assert len(view.trace) == 95 and view.cor37_cited_only
    response = create_app().test_client().get('/statements?chapter=5&statement=lemma-5-2')
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert '引用内容の数式表示は未対応' not in html
    assert '独立証明' in html
    assert 'Corollary 3.7' in html
    for redundant in ('懸垂に関する条項', 'のみを引用する', 'の条項を引用する',
                      '定義された Toda bracket', 'の場合を引用する'):
        assert redundant not in html
    assert 'がアーベル群, 特に' in html
