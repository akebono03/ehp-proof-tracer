"""Select typed group proof goals from registered fixed claims, never from legacy results."""
from __future__ import annotations

from dataclasses import fields, is_dataclass, replace

from homotopy_groups import DirectSumGroup, FiniteCyclicGroup, FreeCyclicGroup, TodaPrimaryGroup
from phase165_r52_partial_proof import GroupStructureStatus, ProofResult, ProofSearchStatus, make_partial_proof_result
from phase165_r52_r9_shared_math import build_shared_typed_bridge, search_shared_group_goal
from proof import Relation, RelationType
from unified_statement_registry import AssertionOrigin
from phase166_r3t_goal_source_binding.goal_source import resolve_specialized_goal_citing_id


_GROUP_STRUCTURES = (DirectSumGroup, FiniteCyclicGroup, FreeCyclicGroup)


def registered_group_goal_candidates(bridge, *, n: int, k: int) -> tuple[Relation, ...]:
    """Read concrete Relation components of fixed typed assertions as goals only."""
    target = TodaPrimaryGroup(group_dimension=n + k, sphere_dimension=n)
    candidates: list[Relation] = []

    def inspect(content: object) -> None:
        if isinstance(content, Relation):
            if (content.relation_type is RelationType.EQUALITY
                    and content.lhs == target
                    and isinstance(content.rhs, _GROUP_STRUCTURES)
                    and not any(candidate == content for candidate in candidates)):
                candidates.append(content)
            return
        if is_dataclass(content) and not isinstance(content, type):
            for part in fields(content):
                value = getattr(content, part.name)
                if isinstance(value, (Relation,)) or (is_dataclass(value) and not isinstance(value, type)):
                    inspect(value)
                elif isinstance(value, (tuple, list)):
                    for item in value:
                        if isinstance(item, Relation) or (is_dataclass(item) and not isinstance(item, type)):
                            inspect(item)

    for assertion in bridge.registry._assertions.values():
        if assertion.origin is AssertionOrigin.FIXED_STATEMENT:
            inspect(assertion.content)
    return tuple(candidates)


def search_group_from_registered_goal(*, n: int, k: int, bridge=None, proof_order_catalog=None, goal=None, context_sink=None, return_common: bool = False):
    """Search typed goals. Zero goals use the same evidenced backward engine."""
    from homotopy_groups import TodaPrimaryGroupZeroStatement

    from phase166_r3af_goal_adapter import database_zero_group_goal_candidates

    if type(return_common) is not bool:
        raise TypeError("return_common must be a bool")
    if isinstance(n, bool) or not isinstance(n, int) or n < 2:
        raise ValueError("n must be an integer >= 2")
    if isinstance(k, bool) or not isinstance(k, int) or k < 0:
        raise ValueError("k must be a nonnegative integer")
    target = TodaPrimaryGroup(n + k, n)
    result_options = {"return_common": True} if return_common else {}

    def unresolved(open_goal, diagnostic, *, declared_goal=None):
        if return_common:
            return ProofResult(
                status=ProofSearchStatus.SEARCH_FAILED,
                search_request=target,
                declared_goals=(declared_goal,) if declared_goal is not None else (),
                open_goals=(open_goal,), diagnostics=(diagnostic,),
                structure_status=GroupStructureStatus.UNKNOWN,
            )
        return make_partial_proof_result(
            n=n, k=k, status=ProofSearchStatus.SEARCH_FAILED,
            open_goals=(open_goal,), diagnostics=(diagnostic,),
        )

    if goal is not None:
        valid_relation = (
            isinstance(goal, Relation)
            and goal.relation_type is RelationType.EQUALITY
            and goal.lhs == target
            and isinstance(goal.rhs, _GROUP_STRUCTURES)
        )
        valid_zero = (
            isinstance(goal, TodaPrimaryGroupZeroStatement)
            and goal.group == target
        )
        if not valid_relation and not valid_zero:
            raise ValueError("goal must be a typed group statement for the requested n,k")

    if goal is None:
        zeros = database_zero_group_goal_candidates(n=n, k=k)
        if len(zeros) == 1:
            candidate = zeros[0]
        else:
            if bridge is None:
                bridge = build_shared_typed_bridge()
            candidates = registered_group_goal_candidates(bridge, n=n, k=k)
            if len(candidates) != 1:
                explanation = (
                    "群構造・生成元の型付き証明目標を指定してください"
                    if not candidates else
                    "群構造の型付き候補が複数あり、証明目標を一意に選択できない"
                )
                return unresolved(target, explanation)
            candidate = candidates[0]
    else:
        candidate = goal

    if bridge is None:
        bridge = build_shared_typed_bridge()

    if isinstance(candidate, TodaPrimaryGroupZeroStatement):
        from phase169_r10e2_unpositioned_citation.source_first import (
            screen_independent_sources_for_derived_goal,
        )
        from phase165_r52_r2_search_adapter import search_registered_partial_proof

        from phase165_r52_r9_shared_math import shared_expansion_provider

        assertions = tuple(bridge.registry._assertions.values())
        if not assertions:
            return unresolved(candidate, "型付き命題台帳が空です", declared_goal=candidate)
        # The DB target has no publication position. Cite only independently
        # positioned fixed source statements; invent no target citation ID.
        context_id = assertions[0].assertion_id
        from phase173_r4_r11_zero_public_connection.route import (
            prepare_zero_toda56_public_connection,
        )
        zero_connection = prepare_zero_toda56_public_connection(
            bridge=bridge, goal=candidate,
        )
        if zero_connection is None:
            screened = screen_independent_sources_for_derived_goal(
                bridge, goal=candidate,
            )
            provider = shared_expansion_provider(
                screened, proof_target=candidate,
            )
        else:
            screened, provider = zero_connection
        if context_sink is not None:
            context_sink(screened)
        from phase174_r3_r7_r53_public_source_bound_kernel.provider import (
            build_public_source_bound_kernel_provider,
        )
        provider = build_public_source_bound_kernel_provider(provider, screened)
        return search_registered_partial_proof(
            n=n, k=k, goal=candidate, bridge=screened,
            citing_assertion_id=context_id,
            expansion_provider=provider, lookup_mode="typed_reference",
            **result_options,
        )

    if proof_order_catalog is None:
        from phase165_r57_r16_web_proof_order import resolve_reviewed_order_catalog

        proof_order_catalog, order_diagnostic = resolve_reviewed_order_catalog(
            bridge, n=n, k=k,
        )
        if order_diagnostic is not None:
            pending = unresolved(candidate, order_diagnostic, declared_goal=candidate)
            if n == 4 and k >= 3:
                from phase173_r4_r15r8_public_abstract_sidecar.attach import (
                    attach_certified_abstract_structure,
                )
                return attach_certified_abstract_structure(
                    pending, n=n, k=k, goal=candidate, bridge=bridge,
                )
            return pending
    citing_id = resolve_specialized_goal_citing_id(bridge, candidate)
    search_kwargs = dict(
        n=n, k=k, group_structure=candidate.rhs, bridge=bridge,
        proof_order_catalog=proof_order_catalog,
        context_sink=context_sink,
        **result_options,
    )
    if citing_id is not None:
        search_kwargs["citing_assertion_id"] = citing_id
    result = search_shared_group_goal(**search_kwargs)
    if return_common:
        if not isinstance(result, ProofResult):
            raise TypeError("native group search must return ProofResult")
        conclusion = result.conclusions[0] if result.conclusions else None
    else:
        conclusion = result.conclusion
    if result.status is ProofSearchStatus.COMPLETE and conclusion == candidate:
        return replace(result, structure_status=GroupStructureStatus.KNOWN)
    if n == 4 and k >= 3:
        from phase173_r4_r15r8_public_abstract_sidecar.attach import (
            attach_certified_abstract_structure,
        )
        return attach_certified_abstract_structure(
            result, n=n, k=k, goal=candidate, bridge=bridge,
        )
    return result




# R57-R8 REGISTERED GENERIC GOAL SPECIALIZATION
_phase165_r57_r8_previous_registered_group_goal_candidates = registered_group_goal_candidates

def registered_group_goal_candidates(bridge, *, n: int, k: int):
    """Select DB typed goals, using structured generator IDs where available.

    This selector only supplies goals and never supplies mathematical evidence.
    Registered statement and symbolic fallback remain available.
    """
    from homotopy_groups import TodaPrimaryGroup
    from phase165_r57_r8_eta_specialization import specialized_eta_group_goal_candidates
    from phase166_r3af_goal_adapter import database_group_goal_candidates
    from phase166_r3aj_structured_generator import database_structured_group_goal_candidates

    # Preserve the established eta generator identity used in pi_3^2 proofs.
    # Multi-factor generator expressions must be structural rather than names.
    if k >= 2:
        structured = database_structured_group_goal_candidates(n=n, k=k)
        if structured:
            return structured
    database = database_group_goal_candidates(n=n, k=k)
    if database:
        return database
    existing = _phase165_r57_r8_previous_registered_group_goal_candidates(
        bridge=bridge, n=n, k=k,
    )
    if not isinstance(existing, tuple):
        raise TypeError("R55 selector must return a tuple")
    group = TodaPrimaryGroup(group_dimension=n+k, sphere_dimension=n)
    symbolic = specialized_eta_group_goal_candidates(group, bridge)
    output = list(existing)
    for candidate in symbolic:
        if not any(type(candidate) is type(old) and candidate == old for old in output):
            output.append(candidate)
    return tuple(output)

