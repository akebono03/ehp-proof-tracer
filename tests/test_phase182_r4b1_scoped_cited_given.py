"""Real shared-source integration, not a proof of Lemma 5.2."""
from dataclasses import replace

import pytest

from expression import GeneratorSymbol, HomotopyElement
from homotopy_groups import FreeCyclicGroup, TodaPrimaryGroup
from phase165_r52_r9_shared_math import build_shared_typed_bridge
from phase165_r57_r20_general_specialization import expand_cited_general_specialization
from phase168_r3_41p13_trust_boundary.verification import UnverifiedProofTree
from proof import LiteratureReference, PremisePattern, ProofRule, Relation, RelationType
from statement_proof_scope import StatementProof, StatementProofScope, reconstruct_statement_proof, verify_statement_proof


ANCHOR = "shared:0:phase163:archive:toda:tex:ch5:0004"
DIAGONAL = "shared:3:adopted:assertion:toda51:diagonal"
PROP51 = "shared:2:toda:adopted:prop5.1:finite_dimensional"
ETA_DEFINITION = "shared:7:adopted:assertion:toda5:eta_family_definition"
SOURCE_IDS = (DIAGONAL, PROP51, PROP51 + ":component:pi3_2_group_relation",
              PROP51 + ":component:delta_iota5_relation",
              PROP51 + ":component:higher_eta_group_relation", ETA_DEFINITION)


@pytest.fixture(scope="module")
def bridge():
    return build_shared_typed_bridge()


def diagonal_goal():
    return Relation(lhs=TodaPrimaryGroup(5, 5), rhs=FreeCyclicGroup(
        generator=HomotopyElement(name="ι_5", dimension=5,
                                  generator=GeneratorSymbol(family="ι", index=5))),
        relation_type=RelationType.EQUALITY)


def task():
    # Diagnostic scope for a prior mathematical specialization only.
    # This is not a registered or completed Lemma 5.2 proof.
    return StatementProofScope(ANCHOR, (), (diagonal_goal(),))


def linked_step(bridge, key):
    links = tuple(link for link in bridge.proof_links if link.assertion_id == key)
    assert len(links) == 1
    return links[0].step


@pytest.mark.parametrize("key", SOURCE_IDS)
def test_real_prior_given_preserves_identity_and_citation(bridge, key):
    scope = task()
    scope.validate(bridge)
    assertion = bridge.registry.assertion(key)
    step = linked_step(bridge, key)
    assert step.rule is ProofRule.GIVEN
    assert step.inference_rule is not None
    assert scope.source_allowed(bridge, key)
    candidates = scope.given_steps(bridge, assertion.content)
    assert len(candidates) == 1
    assert candidates[0] is step
    assert step.inference_rule.literature_reference.locator == bridge.registry.reference(assertion.reference_id).locator


def test_real_diagonal_specialization_uses_common_search_and_replay(bridge):
    scope = task()
    source = bridge.registry.assertion(DIAGONAL).content
    result = reconstruct_statement_proof(scope, bridge,
        lambda goal: expand_cited_general_specialization(goal, (source,)))
    root, = result.roots
    assert root.rule is ProofRule.INFERENCE
    assert root.conclusion == diagonal_goal()
    assert root.premises[0] is linked_step(bridge, DIAGONAL)
    assert verify_statement_proof(result, bridge, scope=scope) == (1, 1)
    fake = replace(root.premises[0])
    with pytest.raises(UnverifiedProofTree, match="GIVEN"):
        verify_statement_proof(StatementProof(scope, (replace(root, premises=(fake,)),)), bridge, scope=scope)


@pytest.mark.parametrize("change", ["no_reference", "wrong_locator", "premise_patterns", "builder", "pattern", "guard"])
def test_invalid_given_metadata_rejected(bridge, change):
    source = bridge.registry.assertion(DIAGONAL).content
    old = linked_step(bridge, DIAGONAL)
    meta = old.inference_rule
    changes = {
        "no_reference": {"literature_reference": None},
        "wrong_locator": {"literature_reference": LiteratureReference(label="wrong", locator="Lemma 5.2")},
        "premise_patterns": {"premise_patterns": (PremisePattern(statement_type=Relation),)},
        "builder": {"conclusion_builder": lambda premises: source},
        "pattern": {"conclusion_pattern": source},
        "guard": {"match_guard": lambda premises, bindings: True},
    }
    fake = replace(old, inference_rule=replace(meta, **changes[change]))
    modified = replace(bridge, proof_links=tuple(
        replace(link, step=fake) if link.assertion_id == DIAGONAL else link
        for link in bridge.proof_links))
    with pytest.raises(ValueError, match="invalid scoped source proof link"):
        task().given_steps(modified, source)


def test_target_and_archive_are_still_not_eligible(bridge):
    scope = task()
    assert not scope.source_allowed(bridge, ANCHOR)
    assert scope.given_steps(bridge, bridge.registry.assertion(ANCHOR).content) == ()
    assert scope.given_steps(bridge, diagonal_goal()) == ()
    assert not scope.source_allowed(bridge, "shared:0:phase163:archive:toda:tex:ch2:0017")
