"""Typed direct source projection; synthetic fixtures do not certify proofs."""
from dataclasses import replace
from types import SimpleNamespace

from phase168_r3_3_proof_narrative_model import narrative_step_locator
from phase169_r3k_narrative_projection import direct_premise_citation_numbers
from proof import ProofRule, ProofStep


def test_typed_direct_sources_exclude_other_types_and_ancestors():
    first = ProofStep('theorem', (), ProofRule.GIVEN)
    other = ProofStep(42, (), ProofRule.GIVEN)
    derived = ProofStep('intermediate', (first,), ProofRule.INFERENCE)
    root = ProofStep('target', (other, derived), ProofRule.INFERENCE)
    both = replace(root, premises=(other, first))
    model = SimpleNamespace(steps=(first, other, derived, root),
                            step_citation_numbers=((1,), (2,), (), ()))
    assert direct_premise_citation_numbers(model, root, given_type=str) == ()
    assert direct_premise_citation_numbers(model, root, given_type=int) == (2,)
    assert direct_premise_citation_numbers(model, both, given_type=str) == (1,)
    assert direct_premise_citation_numbers(model, both) == (1, 2)
    assert direct_premise_citation_numbers(model, both, given_type=(int, str)) == (1, 2)
    assert direct_premise_citation_numbers(model, first, given_type=str) == ()


def test_typed_direct_sources_use_identity_and_explicit_legacy_locator():
    first = ProofStep('source', (), ProofRule.GIVEN)
    twin = replace(first)
    foreign = replace(first)
    root = ProofStep('derived', (twin,), ProofRule.INFERENCE)
    model = SimpleNamespace(steps=(first, twin, root),
                            step_citation_numbers=((1,), (2,), ()))
    assert direct_premise_citation_numbers(model, root, given_type=str) == (2,)
    copy_root = replace(root, premises=(foreign,))
    assert direct_premise_citation_numbers(model, copy_root, given_type=str) == ()
    assert direct_premise_citation_numbers(model, copy_root, given_type=str,
        locate_step=narrative_step_locator(model.steps, allow_equal=True)) == ()
    single = SimpleNamespace(steps=(first,), step_citation_numbers=((1,),))
    assert direct_premise_citation_numbers(single, copy_root, given_type=str) == ()
    assert direct_premise_citation_numbers(single, copy_root, given_type=str,
        locate_step=narrative_step_locator(single.steps, allow_equal=True)) == (1,)
