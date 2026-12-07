"""Check common zero reasons on verified ordinary and quantified ProofSteps."""
from dataclasses import replace

import pytest

from expression import Expression

from phase168_r3_4_link_bridge import build_linked_proof_narrative_model
from phase169_r3k_narrative_projection import is_zero_relation, project_generator_order_reason
from phase176_r3r55_equality_display_isolated.projection import (
    project_zero_reason, project_equality_reason,
)
from phase182_lemma52_closure import (
    build_lemma52_closure_bridge, lemma52_closure_scope, reconstruct_lemma52_closure,
)
from phase182_lemma52_double import UniversalGroupClaim
from proof import ProofRule, Relation, RelationType
from statement_proof_scope import verify_statement_proof


@pytest.fixture(scope='module')
def verified_steps():
    bridge = build_lemma52_closure_bridge()
    scope = lemma52_closure_scope()
    result = reconstruct_lemma52_closure(bridge, scope=scope)
    assert verify_statement_proof(result, bridge, scope=scope) == (204, 16)
    return build_linked_proof_narrative_model(result, bridge).steps


def test_common_zero_reason_uses_ordinary_and_quantified_images(verified_steps):
    positives = [s for s in verified_steps if project_zero_reason(s) == '単射性より, ']
    ordinary = [s for s in positives if type(s.conclusion) is Relation]
    quantified = [s for s in positives if type(s.conclusion) is UniversalGroupClaim]
    assert ordinary and quantified
    for step in ordinary + quantified:
        assert project_zero_reason(replace(step, premises=())) is None
        assert project_zero_reason(replace(step, rule=ProofRule.GIVEN)) is None
        assert project_zero_reason(replace(step, premises=tuple(reversed(step.premises)))) is None
    for step in quantified:
        assert project_equality_reason(step) == project_zero_reason(step)
        injection, image = step.premises
        wrong = replace(image, conclusion=replace(image.conclusion, binding=None))
        changed = replace(step, premises=(injection, wrong))
        assert project_zero_reason(changed) is None
        assert project_equality_reason(changed) is None
        assert project_zero_reason(replace(step, premises=(injection, replace(image, conclusion=image.conclusion.relation)))) is None


def test_typed_zero_predicate_and_order_reason_preserve_guards(verified_steps):
    steps = [s for s in verified_steps if project_generator_order_reason(s)]
    assert steps
    for step in steps:
        claim = step.conclusion
        assert is_zero_relation(claim)
        assert is_zero_relation(claim, lhs_type=Expression)
        assert not is_zero_relation(claim, lhs_type=str)
        assert not is_zero_relation(replace(claim, relation_type=RelationType.EQUALITY))
        assert not is_zero_relation('0 = 0')
        assert project_generator_order_reason(replace(step, premises=())) is None
        assert project_generator_order_reason(replace(step, rule=ProofRule.GIVEN)) is None
