from web_group_proof_common import (
    WebGroupProofStepView,
    WebGroupProofInlineSegmentView,
    WebGroupProofRenderedLineView,
    WebGroupProofView,
    _group_proof_rule_name,
    _group_proof_statement_latex,
    _split_group_proof_rendered_line,
    _build_group_proof_inline_segments,
    _build_group_proof_rendered_lines,
)

from dataclasses import dataclass

from toda_human_readable_renderer import (
  render_toda_public_group_relation_latex,
)
from toda_proof_narrative_renderer import (
  render_toda_proof_statement_latex,
)

from toda_group_query import TodaGroupQuery
from toda_group_query_semantics import TodaGroupQueryDomainKind
from toda_group_query_semantics import classify_toda_group_query_domain


def build_standard_web_group_proof_view(
  n: int,
  k: int,
  max_depth: int = 2,
  mode: str = "narrative",
  *,
  goal=None,
  citation_source: str = "model",
  require_catalog_match: bool = False,
) -> WebGroupProofView:
  """Render canonical Web proofs; reject unverifiable complete proof trees.

  Complete model narratives must cross the searched/screened proof boundary.
  Partial and explicitly requested legacy/trace routes retain their old APIs
  without being marked as verified. Catalog navigation also checks the current
  exact typed DB conclusion, without supplying it as a new search goal.
  """
  query = TodaGroupQuery(n=n, k=k)
  domain = classify_toda_group_query_domain(query)
  if domain.kind is not TodaGroupQueryDomainKind.POSITIVE_DIMENSION:
    raise ValueError("group proof is available only for positive-dimensional group queries")
  if isinstance(max_depth, bool) or not isinstance(max_depth, int):
    raise TypeError("max_depth must be an int")
  if max_depth < 0:
    raise ValueError("max_depth must be nonnegative")
  if mode not in ("trace", "outline", "narrative"):
    raise ValueError("mode must be trace, outline, or narrative")
  if citation_source not in ("legacy", "model"):
    raise ValueError("citation_source must be legacy or model")
  if type(require_catalog_match) is not bool:
    raise TypeError("require_catalog_match must be a bool")
  if require_catalog_match:
    from web_completed_group_catalog import find_completed_group
    if goal is not None or citation_source != "model" or mode == "trace":
      raise ValueError("catalog navigation requires the ordinary verified proof route")
    if find_completed_group(n, k) is None:
      raise ValueError("Group is outside the measured completed catalog; use Group query.")

  from phase165_r55_nk_only_goal import search_group_from_registered_goal
  from phase165_r52_r3_web_adapter import build_partial_web_group_proof_view

  if citation_source == "legacy" or mode == "trace":
    result = search_group_from_registered_goal(n=n, k=k, goal=goal)
    return build_partial_web_group_proof_view(
      result,
      max_depth=max_depth,
      mode=mode,
    )

  from phase165_r52_r9_shared_math import build_shared_typed_bridge

  bridge = build_shared_typed_bridge()
  search_contexts = []
  result = search_group_from_registered_goal(
    n=n, k=k, goal=goal, bridge=bridge,
    context_sink=search_contexts.append, return_common=True,
  )
  from phase165_r52_partial_proof import is_group_proof_result
  if not is_group_proof_result(result):
    raise TypeError("result must be PartialProofResult or a single-group ProofResult")
  if require_catalog_match:
    from phase165_r52_partial_proof import ProofSearchStatus
    from phase169_r10e4_ordered_db_prior.db_prior import exact_prior_database_result
    if result.target != query.target:
      raise ValueError("Catalog search returned a different group target.")
    if result.status is ProofSearchStatus.COMPLETE:
      expected = exact_prior_database_result(n, k)
      if (expected is None or type(result.conclusion) is not type(expected)
          or result.conclusion != expected or result.open_goals):
        raise ValueError("Current proof does not match the exact registered group result.")
  return build_screened_web_group_proof_view(
    result, bridge=bridge, search_contexts=search_contexts,
    max_depth=max_depth, mode=mode,
  )


def build_screened_web_group_proof_view(
  result, *, bridge, search_contexts, max_depth: int = 2,
  mode: str = "narrative",
) -> WebGroupProofView:
  """Common handoff for canonical searched results and their screened context.

  The caller must pass the original registry and the context emitted by the
  same search. This is not a trust certificate for arbitrary caller input.
  """
  from phase165_r52_partial_proof import ProofSearchStatus, is_group_proof_result
  from phase165_r52_r3_web_adapter import build_partial_web_group_proof_view
  from phase168_r3_4_link_bridge import build_linked_proof_narrative_model
  from phase166_r3t_goal_source_binding.goal_source import resolve_specialized_goal_citing_id
  from phase168_r3_41p13_trust_boundary import (
    UnverifiedProofTree,
    verify_proof_tree_for_narrative,
  )

  if not is_group_proof_result(result):
    raise TypeError("result must be PartialProofResult or a single-group ProofResult")
  if mode not in ("outline", "narrative"):
    raise ValueError("screened handoff requires outline or narrative")
  model_bridge = search_contexts[-1] if search_contexts else bridge

  # Preserve the existing canonical verification policy and call signatures.
  if result.status is ProofSearchStatus.COMPLETE:
    if not search_contexts:
      raise UnverifiedProofTree("complete proof has no screened search context")
    citing_id = resolve_specialized_goal_citing_id(bridge, result.conclusion)
    if citing_id is None:
      from homotopy_groups import TodaPrimaryGroupZeroStatement
      from proof import Relation, RelationType
      valid_derived_group = (
        isinstance(result.conclusion, Relation)
        and result.conclusion.relation_type is RelationType.EQUALITY
        and result.conclusion.lhs == result.target
      ) or (
        isinstance(result.conclusion, TodaPrimaryGroupZeroStatement)
        and result.conclusion.group == result.target
      )
      if not valid_derived_group:
        raise UnverifiedProofTree("complete unpositioned proof lacks a typed group target")
    if citing_id is None:
      verify_proof_tree_for_narrative(
        result, model_bridge, citing_assertion_id=None,
        derived_target_without_citing_id=True,
      )
    else:
      verify_proof_tree_for_narrative(
        result, model_bridge, citing_assertion_id=citing_id,
      )
  model = build_linked_proof_narrative_model(result, model_bridge)
  adapter_kwargs = {}
  if result.status is ProofSearchStatus.COMPLETE:
    from web_prior_group_proof_links import project_prior_group_proof_links
    links = project_prior_group_proof_links(result, model, screened_bridge=model_bridge)
    if links:
      adapter_kwargs["prior_group_links"] = links
  return build_partial_web_group_proof_view(
    result,
    max_depth=max_depth,
    mode=mode,
    narrative_model=model,
    **adapter_kwargs,
  )


# Phase 165 R52-R3 explicit partial-result Web entry
def build_web_partial_group_proof_view(
    result, *, max_depth: int = 2, mode: str = "narrative",
) -> WebGroupProofView:
    """Render incomplete proof progress with the shared proof-backed Model.

    Completed compatibility results and trace mode retain their former route.
    No new references, proof steps, or search results are inferred.
    """
    from phase165_r52_r3_web_adapter import build_partial_web_group_proof_view
    from phase165_r52_partial_proof import ProofSearchStatus

    narrative_model = None
    if mode != "trace" and result.status is not ProofSearchStatus.COMPLETE:
        from phase168_r3_3_proof_narrative_model import build_proof_narrative_model

        narrative_model = build_proof_narrative_model(result)
    return build_partial_web_group_proof_view(
        result, max_depth=max_depth, mode=mode,
        narrative_model=narrative_model,
    )
