"""Metadata only: no changes to source admission in this substep."""
from dataclasses import replace

import pytest

from phase165_r5_manifest_bridge import DEFAULT_MANIFEST
from phase165_r52_r9_shared_math import build_shared_typed_bridge
from phase180_publication_order_domain import (
    TODA_ADOPTED_ORDER_DOMAIN, adopted_order_domain, bind_publication_position,
)
from unified_statement_registry import LiteratureEntry, ReferenceKind


def reference(domain=None):
    return LiteratureEntry('test-ref', ReferenceKind.EQUATION, 'test', 'source', 10,
                           publication_order_domain=domain)


def test_metadata_default_and_explicit_domain():
    assert reference().publication_order_domain is None
    assert reference('fixture-order').publication_order_domain == 'fixture-order'
    assert replace(reference('fixture-order'), reference_id='renamed').publication_order_domain == 'fixture-order'


@pytest.mark.parametrize('bad', ('', ' ', 42, True))
def test_invalid_domain_rejected(bad):
    with pytest.raises((TypeError, ValueError)):
        reference(bad)


def test_bind_position_does_not_overwrite_domain():
    before = reference()
    after = bind_publication_position(before, 20, TODA_ADOPTED_ORDER_DOMAIN)
    assert before.publication_order_domain is None and before.publication_position == 10
    assert after.publication_order_domain == TODA_ADOPTED_ORDER_DOMAIN and after.publication_position == 20
    assert bind_publication_position(after, 30, TODA_ADOPTED_ORDER_DOMAIN).publication_position == 30
    for wrong in ('another-domain', None):
        with pytest.raises(ValueError, match='conflicting publication order domain'):
            bind_publication_position(after, 30, wrong)


def test_only_pinned_manifest_recognized(tmp_path):
    assert adopted_order_domain(DEFAULT_MANIFEST) == TODA_ADOPTED_ORDER_DOMAIN
    copy = tmp_path / 'manifest.json'
    copy.write_bytes(DEFAULT_MANIFEST.read_bytes().replace(b'\r\n', b'\n'))
    assert adopted_order_domain(copy) == TODA_ADOPTED_ORDER_DOMAIN
    copy.write_bytes(copy.read_bytes().replace(b'\n', b'\r\n'))
    assert adopted_order_domain(copy) == TODA_ADOPTED_ORDER_DOMAIN
    copy.write_bytes(copy.read_bytes() + b' ')
    assert adopted_order_domain(copy) is None
    assert adopted_order_domain(DEFAULT_MANIFEST, sources=((copy, '0' * 40),)) is None


def test_default_shared_reference_domains_are_explicit():
    bridge = build_shared_typed_bridge()
    assert len(bridge.registry._references) == 176
    assert {r.publication_order_domain for r in bridge.registry._references.values()} == {TODA_ADOPTED_ORDER_DOMAIN}
    assert all(r.publication_position is not None for r in bridge.registry._references.values())
