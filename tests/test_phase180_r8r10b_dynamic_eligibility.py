"""Regression contract for the exact dynamically registered Lemma 5.4 class."""
from dataclasses import dataclass, make_dataclass

import pytest

from phase173_r4_r1_lemma54_source_bridge.source import TodaLemma54TypedSource
from phase180_mathematical_statement_eligibility import mathematical_statement_allows
from tests.test_phase180_r8r7b_statement_eligibility import fixture, screen
from unified_statement_registry import AssertionOrigin
from proof import ProofRule


@dataclass(frozen=True)
class UnapprovedLemma54Subclass(TodaLemma54TypedSource):
    pass


def spoofed_lemma54():
    original = TodaLemma54TypedSource()
    cls = make_dataclass(
        'TodaLemma54TypedSource',
        [(name, str) for name in ('source_id', 'hopf_formula', 'membership_formula', 'double_formula')],
        frozen=True,
    )
    cls.__module__ = TodaLemma54TypedSource.__module__
    cls.__qualname__ = TodaLemma54TypedSource.__qualname__
    return cls(original.source_id, original.hopf_formula,
               original.membership_formula, original.double_formula)


@pytest.mark.parametrize('mode', ('positioned', 'derived'))
@pytest.mark.parametrize('case, expected', (
    ('exact', True), ('subclass', False), ('spoof', False), ('class_object', False),
))
def test_dynamic_lemma54_exact_class_admission(mode, case, expected):
    content = {
        'exact': TodaLemma54TypedSource(),
        'subclass': UnapprovedLemma54Subclass(),
        'spoof': spoofed_lemma54(),
        'class_object': TodaLemma54TypedSource,
    }[case]
    bridge, goal = fixture(content)
    assert mathematical_statement_allows(content) is expected
    result = screen(bridge, goal, mode)
    assert tuple(link.assertion_id for link in result.proof_links) == (('source',) if expected else ())
    assert not bridge.proof_links
    if expected:
        step = result.proof_links[0].step
        assert step.rule is ProofRule.GIVEN and not step.premises
        assert step.conclusion == content
        assert result.registry.assertion('source').origin is AssertionOrigin.FIXED_STATEMENT


def test_lemma54_class_not_registered_in_default_bridge():
    from phase165_r52_r9_shared_math import build_shared_typed_bridge
    bridge = build_shared_typed_bridge()
    assert len(bridge.registry._assertions) == 249
    assert len(bridge.registry._references) == 176
    assert not any(type(a.content) is TodaLemma54TypedSource
                   for a in bridge.registry._assertions.values())
