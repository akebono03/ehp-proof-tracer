"""Structural normalization is not an alternative trust boundary."""
from dataclasses import FrozenInstanceError, replace

import pytest

from phase165_r52_partial_proof import (
    GroupStructureStatus, ProofResult, ProofSearchStatus,
    make_partial_proof_result, normalize_proof_result,
)
from proof import ProofRule, ProofStep
from statement_proof_scope import StatementProof, StatementProofScope, verify_statement_proof
from tests.test_phase182_r3_statement_scope import A, B, H, S, catalog, provider, rule
from phase165_r3_recursive_search import GoalExpansion
from statement_proof_scope import reconstruct_statement_proof


@pytest.mark.parametrize("hypotheses, goals", [((H,), (A,)), ((), (A, B))])
def test_independent_hypothesis_and_root_counts(hypotheses, goals):
    scope = StatementProofScope("target", hypotheses, goals)
    bridge = catalog()

    def expand(goal):
        premises = hypotheses + (S,)
        return (GoalExpansion(rule(goal, premises), premises),)

    legacy = reconstruct_statement_proof(scope, bridge, expand)
    normalized = normalize_proof_result(legacy)
    assert normalized.source_scope is scope
    assert normalized.declared_goals is scope.conclusions
    assert normalized.conclusions is scope.conclusions
    assert normalized.roots is legacy.roots
    assert normalized.recorded_steps is legacy.roots
    assert normalized.hypotheses == hypotheses
    assert all(step is scope.hypothesis_step(h)
               for step, h in zip(normalized.hypothesis_steps, hypotheses))
    assert normalized.status is ProofSearchStatus.COMPLETE
    assert normalized.search_request is None
    assert normalized.open_goals == ()
    verify_statement_proof(legacy, bridge, scope=scope)
    with pytest.raises(FrozenInstanceError):
        normalized.status = ProofSearchStatus.PARTIAL


def test_incomplete_group_preserves_search_record_and_no_final_root():
    step = ProofStep(A, (), ProofRule.GIVEN)
    legacy = make_partial_proof_result(n=3, k=3, status=ProofSearchStatus.PARTIAL,
                                       proven_steps=(step,), open_goals=(B,),
                                       references=("prior source",), diagnostics=("unresolved",))
    normalized = normalize_proof_result(legacy)
    assert normalized.search_request is legacy.target
    assert normalized.recorded_steps is legacy.proven_steps
    assert normalized.recorded_steps[0] is step
    assert normalized.open_goals is legacy.open_goals
    assert normalized.references is legacy.references
    assert normalized.diagnostics is legacy.diagnostics
    assert normalized.structure_status is GroupStructureStatus.UNKNOWN
    assert not normalized.roots and not normalized.conclusions
    assert not normalized.declared_goals and not normalized.hypothesis_steps
    assert normalized.status is ProofSearchStatus.PARTIAL


def test_group_root_selection_preserves_last_exact_match_and_full_record():
    first = ProofStep(A, (), ProofRule.GIVEN)
    other = ProofStep(B, (), ProofRule.GIVEN)
    last = replace(first)
    legacy = make_partial_proof_result(n=3, k=3, status=ProofSearchStatus.COMPLETE,
                                       conclusion=A, proven_steps=(first, other, last))
    normalized = normalize_proof_result(legacy)
    assert normalized.roots[0] is last
    assert normalized.conclusions[0] is A
    assert normalized.recorded_steps is legacy.proven_steps
    assert len(normalized.recorded_steps) == 3
    assert normalized.declared_goals == ()
    # Structural projection intentionally does not authenticate a GIVEN root.
    assert normalized.roots[0].rule is ProofRule.GIVEN


def test_missing_and_wrong_conclusion_roots_rejected():
    scope = StatementProofScope("target", (H,), (A, B))
    result = reconstruct_statement_proof(scope, catalog(), provider)
    with pytest.raises(ValueError):
        normalize_proof_result(StatementProof(scope, result.roots[:1]))
    with pytest.raises(ValueError):
        normalize_proof_result(StatementProof(scope, tuple(reversed(result.roots))))
    with pytest.raises(ValueError):
        replace(normalize_proof_result(result), recorded_steps=())
    with pytest.raises(ValueError):
        replace(normalize_proof_result(result), open_goals=(A,))
    with pytest.raises(TypeError):
        normalize_proof_result(object())


def test_not_searched_and_failed_states():
    for status, diagnostics in ((ProofSearchStatus.NOT_SEARCHED, ()),
                                (ProofSearchStatus.SEARCH_FAILED, ("failed",))):
        result = make_partial_proof_result(n=3, k=3, status=status, diagnostics=diagnostics)
        normalized = normalize_proof_result(result)
        assert normalized.status is status
        assert normalized.diagnostics is diagnostics
        assert not normalized.roots and not normalized.conclusions
    with pytest.raises(ValueError):
        ProofResult(status=ProofSearchStatus.COMPLETE)


def test_real_group_verified_handoff_preserves_result(monkeypatch):
    import phase168_r3_41p13_trust_boundary as boundary
    from web_group_proof import build_standard_web_group_proof_view

    original = boundary.verify_proof_tree_for_narrative
    observed = []

    def verify(result, bridge, **kwargs):
        counts = original(result, bridge, **kwargs)
        observed.append(result)
        return counts

    monkeypatch.setattr(boundary, "verify_proof_tree_for_narrative", verify)
    view = build_standard_web_group_proof_view(n=5, k=3, require_catalog_match=True)
    assert not view.partial_result and view.key == "generic-complete-proof"
    result, = observed
    normalized = normalize_proof_result(result)
    assert normalized.status is ProofSearchStatus.COMPLETE
    assert normalized.search_request is result.target
    assert normalized.recorded_steps is result.proven_steps
    assert normalized.conclusions[0] is result.conclusion
    assert normalized.roots[0] is next(step for step in reversed(result.proven_steps)
                                      if type(step.conclusion) is type(result.conclusion)
                                      and step.conclusion == result.conclusion)


def test_real_lemma52_preserves_scope_roots_and_sources():
    from phase182_lemma52_closure import (
        build_lemma52_closure_bridge, lemma52_closure_scope, reconstruct_lemma52_closure,
    )
    bridge = build_lemma52_closure_bridge()
    scope = lemma52_closure_scope()
    result = reconstruct_lemma52_closure(bridge, scope=scope)
    before = verify_statement_proof(result, bridge, scope=scope)
    normalized = normalize_proof_result(result)
    assert before == (204, 16)
    assert normalized.source_scope is scope
    assert normalized.roots is result.roots
    assert normalized.recorded_steps is result.roots
    assert normalized.conclusions is scope.conclusions
    assert len(normalized.roots) == 4 and len(normalized.hypothesis_steps) == 3
    assert all(step is scope.hypothesis_step(h) for step, h in
               zip(normalized.hypothesis_steps, scope.hypotheses))
    assert verify_statement_proof(result, bridge, scope=scope) == before


def test_real_abstract_certificate_is_not_a_named_completion():
    from phase165_r52_r9_shared_math import build_shared_typed_bridge
    from phase169_r10e4_ordered_db_prior.db_prior import exact_prior_database_result
    from phase173_r4_r15r8_public_abstract_sidecar.attach import attach_certified_abstract_structure

    bridge = build_shared_typed_bridge()
    goal = exact_prior_database_result(4, 31)
    base = make_partial_proof_result(n=4, k=31, status=ProofSearchStatus.SEARCH_FAILED,
                                     open_goals=(goal,), diagnostics=("named goal unresolved",))
    result = attach_certified_abstract_structure(base, n=4, k=31, goal=goal, bridge=bridge)
    assert result.abstract_structure is not None
    normalized = normalize_proof_result(result)
    assert normalized.abstract_structure is result.abstract_structure
    assert normalized.abstract_structure.proof_step is result.abstract_structure.proof_step
    assert normalized.status is ProofSearchStatus.SEARCH_FAILED
    assert normalized.structure_status is GroupStructureStatus.UNKNOWN
    assert normalized.open_goals is result.open_goals
    assert not normalized.roots and not normalized.conclusions
