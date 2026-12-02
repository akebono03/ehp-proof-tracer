"""Source-bound reference bodies; no new mathematical statement or inference."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase168_r3_37c_reference_projection import (
    _project_certified_general_reference_body,
    _verified_source_sentence,
    project_reference_bodies,
)
from phase175_r4r10_cited_58_prop25_public.source import (
    CitedTodaProp25, PROPOSITION_ASSERTION_ID, PROPOSITION_REFERENCE_ID,
    build_cited_58_prop25_sources,
)
from phase175_r4r12r10r1_cited_511_public.source import CitedToda511, canonical_511
from unified_statement_registry import UnifiedStatementRegistry
from web_group_proof_common import _group_proof_statement_latex


@pytest.fixture(scope='module')
def source_registry():
    return build_cited_58_prop25_sources().registry


def test_511_uses_exact_common_relation_renderer():
    claim = CitedToda511(canonical_511())
    latex, fallback = _group_proof_statement_latex(claim.statement)
    assert fallback is None and r'\circ' in latex
    assert _verified_source_sentence(claim) == '$' + latex + '$.'
    with patch('phase168_r3_37c_reference_projection._group_proof_statement_latex',
               return_value=('verified-renderer-value', None)) as common:
        assert _verified_source_sentence(claim) == '$verified-renderer-value$.'
        common.assert_called_once_with(claim.statement)


def test_511_wrong_claim_and_renderer_failure_refuse():
    claim = CitedToda511(canonical_511())
    assert _verified_source_sentence(replace(claim, locator='(5.8)')) is None
    with patch('phase168_r3_37c_reference_projection._group_proof_statement_latex',
               return_value=(None, 'unsupported')):
        assert _verified_source_sentence(claim) is None


def test_prop25_reference_preserves_inclusion_and_conditions(source_registry):
    a = source_registry.assertion(PROPOSITION_ASSERTION_ID)
    body, = project_reference_bodies(source_registry, (a.assertion_id,))
    assert body == _project_certified_general_reference_body(a, source_registry, a.content)
    assert r'\alpha\in\pi_{i+1}(S^{2m+1})' in body
    assert r'\beta\in\pi_{j-1}(S^{i-1})' in body
    assert r'\Delta(\alpha)\circ\beta\subset\Delta(\alpha\circ E^2\beta)' in body
    assert '$m$ が奇数' in body and '$j<3m-1$' in body and '$2$-primary' in body
    assert '包含は等号に置き換えられる' in body
    assert 'Whitehead' not in body


@pytest.mark.parametrize('damage', ('locator', 'reference_id', 'assertion_id', 'scope', 'position', 'source', 'content', 'prefix'))
def test_prop25_rejects_unbound_or_wrong_source(source_registry, damage):
    a = source_registry.assertion(PROPOSITION_ASSERTION_ID)
    r = source_registry.reference(PROPOSITION_REFERENCE_ID)
    if damage == 'locator':
        r = replace(r, locator='Proposition 2.2')
    elif damage == 'reference_id':
        r = replace(r, reference_id='wrong:' + r.reference_id)
        a = replace(a, reference_id=r.reference_id)
    elif damage == 'assertion_id':
        a = replace(a, assertion_id='wrong:' + a.assertion_id)
    elif damage == 'scope':
        a = replace(a, scope='wrong')
    elif damage == 'position':
        r = replace(r, publication_position=r.publication_position + 1)
    elif damage == 'source':
        r = replace(r, source_id='unreviewed')
    elif damage == 'content':
        a = replace(a, content=CitedTodaProp25('Proposition 2.2'))
    elif damage == 'prefix':
        r = replace(r, reference_id='shared:1:' + r.reference_id)
        a = replace(a, assertion_id='shared:2:' + a.assertion_id, reference_id=r.reference_id)
    registry = UnifiedStatementRegistry()
    registry.add_reference(r)
    registry.add_assertion(a)
    assert _project_certified_general_reference_body(a, registry, a.content) is None


def test_namespaced_registered_prop25(source_registry):
    a = source_registry.assertion(PROPOSITION_ASSERTION_ID)
    r = source_registry.reference(PROPOSITION_REFERENCE_ID)
    registry = UnifiedStatementRegistry()
    ref = replace(r, reference_id='shared:9:' + r.reference_id)
    claim = replace(a, assertion_id='shared:9:' + a.assertion_id, reference_id=ref.reference_id)
    registry.add_reference(ref)
    registry.add_assertion(claim)
    assert project_reference_bodies(registry, (claim.assertion_id,)) == project_reference_bodies(source_registry, (a.assertion_id,))
