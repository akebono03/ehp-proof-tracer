"""R52-R2: observe the canonical search without converting goals into proof."""

from homotopy_groups import TodaPrimaryGroup
from phase165_r3_recursive_search import (
    RegisteredGoalUnresolved,
    reconstruct_registered_goal,
)
from phase165_r52_partial_proof import (
    GroupStructureStatus,
    ProofSearchStatus,
    make_partial_proof_result,
)
from proof import ProofStep


def search_registered_partial_proof(
    *,
    n: int,
    k: int,
    goal: object | None = None,
    bridge: object | None = None,
    citing_assertion_id: str | None = None,
    expansion_provider: object | None = None,
    verified_assertion_ids: tuple[str, ...] = (),
    lookup_mode: str = "legacy",
    structure_status: GroupStructureStatus = GroupStructureStatus.UNKNOWN,
    references: tuple[str, ...] = (),
    completed_internal_proofs: tuple = (),
    return_common: bool = False,
):
    """Build the common result directly from observed search progress.

    The default return is the existing group API, a compatibility projection.
    The opt-in common result retains the actual declared goal and returned root.
    Neither result is a substitute for the public proof trust boundary.
    """
    from homotopy_groups import TodaPrimaryGroupZeroStatement
    from phase165_r52_partial_proof import ProofResult

    if not isinstance(return_common, bool):
        raise TypeError("return_common must be a bool")
    if isinstance(n, bool) or not isinstance(n, int) or n < 2:
        raise ValueError("n must be an integer >= 2")
    if isinstance(k, bool) or not isinstance(k, int) or k < 0:
        raise ValueError("k must be a nonnegative integer")
    if not isinstance(structure_status, GroupStructureStatus):
        raise TypeError("structure_status must be GroupStructureStatus")
    target_group = TodaPrimaryGroup(group_dimension=n + k, sphere_dimension=n)
    observed_steps: list[ProofStep] = []
    observed_unresolved: list[object] = []

    def finish(status, *, root=None, open_goals=(), diagnostics=()):
        common = ProofResult(
            status=status,
            search_request=target_group,
            declared_goals=(goal,) if goal is not None else (),
            conclusions=(root.conclusion,) if root is not None else (),
            roots=(root,) if root is not None else (),
            recorded_steps=tuple(observed_steps),
            open_goals=open_goals,
            diagnostics=diagnostics,
            references=references,
            structure_status=structure_status,
        )
        if return_common:
            return common
        return make_partial_proof_result(
            n=n, k=k, status=common.status,
            structure_status=common.structure_status,
            references=common.references,
            proven_steps=common.recorded_steps,
            open_goals=common.open_goals,
            diagnostics=common.diagnostics,
            conclusion=common.conclusions[0] if common.conclusions else None,
        )

    if any(item is None for item in (goal, bridge, citing_assertion_id, expansion_provider)):
        return finish(
            ProofSearchStatus.NOT_SEARCHED,
            open_goals=(goal,) if goal is not None else (),
            diagnostics=("登録済み探索入力が不足しているため未探索",),
        )

    def same(a: object, b: object) -> bool:
        return type(a) is type(b) and a == b

    def observer(kind: str, observed_goal: object, step: ProofStep | None) -> None:
        if kind == "proved":
            if step is None or not isinstance(step, ProofStep):
                raise TypeError("proved observation must contain a ProofStep")
            if not any(existing is step for existing in observed_steps):
                observed_steps.append(step)
            # Record only steps accepted by the canonical recursive search.
            from proof_origin_capture import note_accepted_search_step
            note_accepted_search_step(step)
        elif kind == "unresolved":
            if not any(same(item, observed_goal) for item in observed_unresolved):
                observed_unresolved.append(observed_goal)
        else:
            raise ValueError("unknown search observation")

    error = None
    try:
        root_step = reconstruct_registered_goal(
            goal, bridge, citing_assertion_id, expansion_provider,
            verified_assertion_ids=verified_assertion_ids,
            lookup_mode=lookup_mode,
            progress_observer=observer,
            completed_internal_proofs=completed_internal_proofs,
        )
    except RegisteredGoalUnresolved as exc:
        root_step = None
        error = str(exc)

    unsolved = tuple(
        item for item in observed_unresolved
        if not any(same(item, step.conclusion) for step in observed_steps)
    )
    if root_step is None:
        if not any(same(item, goal) for item in unsolved):
            unsolved += (goal,)
        return finish(
            ProofSearchStatus.PARTIAL if observed_steps else ProofSearchStatus.SEARCH_FAILED,
            open_goals=unsolved,
            diagnostics=(error or "探索が未解決のまま終了",),
        )

    root_group = (
        root_step.conclusion.group
        if isinstance(root_step.conclusion, TodaPrimaryGroupZeroStatement)
        else getattr(root_step.conclusion, "lhs", None)
    )
    if root_group != target_group or not same(root_step.conclusion, goal):
        return finish(
            ProofSearchStatus.PARTIAL, open_goals=(goal,),
            diagnostics=("導出された結論が要求された型付き Goal と一致しない",),
        )
    return finish(ProofSearchStatus.COMPLETE, root=root_step)
