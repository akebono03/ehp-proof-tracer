"""Explicit free-cyclic eta-family goals for the shared typed Web search.

The goal describes a claim to prove; the construction is never a proof premise.
"""
from __future__ import annotations

import re
from dataclasses import replace

from expression import GeneratorSymbol, HomotopyElement
from homotopy_groups import FreeCyclicGroup, TodaPrimaryGroup
from phase165_r52_r3_web_adapter import build_partial_web_group_proof_view
from phase165_r52_partial_proof import GroupStructureStatus, PartialProofResult, ProofSearchStatus, is_group_proof_result
from phase165_r52_r9_shared_math import build_shared_typed_bridge, search_shared_group_goal
from proof import Relation


def parse_explicit_free_cyclic_eta_goal(*, n: int, k: int, generator: str) -> FreeCyclicGroup:
    """Parse eta_n for a free cyclic goal with compatible source and target."""
    if type(n) is not int or n < 2:
        raise ValueError("n must be an integer >= 2")
    if type(k) is not int or k < 0:
        raise ValueError("k must be a nonnegative integer")
    match = re.fullmatch(r"eta_([0-9]+)", generator.strip())
    if match is None:
        raise ValueError("Generator must be written eta_n, for example eta_2")
    index = int(match.group(1))
    if index != n or k != 1:
        raise ValueError("eta_n has source n+1 and target n; require k=1 and generator eta_n")
    element = HomotopyElement(
        name=f"η{str(index).translate(str.maketrans('0123456789', '₀₁₂₃₄₅₆₇₈₉'))}",
        dimension=n, source=n + 1, target=n,
        generator=GeneratorSymbol(family="η", index=index),
    )
    return FreeCyclicGroup(element)


def build_explicit_free_cyclic_eta_web_view(
    *, n: int, k: int, generator: str, max_depth: int = 2, mode: str = "narrative"
):
    """Search the exact explicit claim; verify complete model handoffs."""
    if mode not in ("trace", "outline", "narrative"):
        raise ValueError("mode must be trace, outline, or narrative")
    group_structure = parse_explicit_free_cyclic_eta_goal(n=n, k=k, generator=generator)
    if mode == "trace":
        result = search_shared_group_goal(n=n, k=k, group_structure=group_structure)
        if isinstance(result, PartialProofResult) and result.status is ProofSearchStatus.COMPLETE:
            result = replace(result, structure_status=GroupStructureStatus.KNOWN)
        return build_partial_web_group_proof_view(result, max_depth=max_depth, mode=mode)

    from phase166_r3t_goal_source_binding.goal_source import resolve_specialized_goal_citing_id
    from phase168_r3_41p13_trust_boundary import UnverifiedProofTree
    from web_group_proof import build_screened_web_group_proof_view

    goal = Relation(TodaPrimaryGroup(n + k, n), group_structure)
    bridge = build_shared_typed_bridge()
    search_contexts = []
    citing_id = resolve_specialized_goal_citing_id(bridge, goal)
    search_kwargs = dict(
        n=n, k=k, group_structure=group_structure, bridge=bridge,
        context_sink=search_contexts.append, return_common=True,
    )
    if citing_id is not None:
        search_kwargs["citing_assertion_id"] = citing_id
    result = search_shared_group_goal(**search_kwargs)
    if not is_group_proof_result(result):
        raise TypeError("result must be PartialProofResult or a single-group ProofResult")
    if result.status is ProofSearchStatus.COMPLETE:
        if (type(result.conclusion) is not type(goal)
                or result.conclusion != goal or result.target != goal.lhs):
            raise UnverifiedProofTree("completed proof differs from explicit goal")
        result = replace(result, structure_status=GroupStructureStatus.KNOWN)
    return build_screened_web_group_proof_view(
        result, bridge=bridge, search_contexts=search_contexts,
        max_depth=max_depth, mode=mode,
    )
