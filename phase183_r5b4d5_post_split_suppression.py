"""Exact-origin post-split display suppression; never changes a ProofStep."""
from __future__ import annotations

from typing import NamedTuple


CARDINALITY_REASON = "redundant_cardinality_from_retained_exact_presentation"
CYCLIC_REASON = "cyclic_structure_repeated_by_retained_root"


class PostSplitSuppressionPlan(NamedTuple):
    """A typed projection's checked deletion and retained row, in input coordinates."""

    suppressed_index: int
    retained_index: int
    input_position: int
    retained_input_position: int
    reason: str


class PostSplitSuppressionRecord(NamedTuple):
    """A successful deletion and the retained occurrence's new position."""

    plan: PostSplitSuppressionPlan
    retained_output_position: int


def direct_owner_position(lines, owners, index):
    """Resolve only the given step's exact ordinary owner; text cannot grant one."""
    entry = owners.get(index) if isinstance(owners, dict) else None
    if (type(entry) is not tuple or len(entry) != 2 or type(entry[0]) is not int
            or not 0 <= entry[0] < len(lines) or lines[entry[0]] != entry[1]
            or not isinstance(entry[1], str) or not entry[1].strip()):
        return None
    return entry[0]


def apply_owned_post_split_suppression(lines, model, owners, plans):
    """Apply caller-verified typed plans on a copy; return None on any invalidity.

    Group ownership is validated before and after. Suppressed keys are recorded
    separately, not attached to another mathematical step. Reference rows and
    every other occurrence are retained by explicit input positions.
    """
    from phase178_r17r3_common_renderer.projection import (
        ProjectionRows, group_emission_owners,
    )

    try:
        if (not isinstance(owners, dict) or not owners
                or type(getattr(model, "root_index", None)) is not int
                or model.root_index not in owners
                or not isinstance(plans, (tuple, list))
                or lines.count("証明") != 1 or lines.count("□") != 1):
            return None
        boundary, end = lines.index("証明"), lines.index("□")
        if boundary >= end:
            return None
        groups = group_emission_owners(owners, lines)
        original_keys = set(owners)
        suppressed, retained, deleted = set(), set(), set()
        steps = model.steps
        if any(i >= len(steps) for i in owners):
            return None
        protected = {model.root_index, *getattr(model, "hypothesis_indices", ()),
                     *getattr(model, "root_indices", ())}
        for plan in plans:
            if type(plan) is not PostSplitSuppressionPlan:
                return None
            i, p, pos, keep, reason = plan
            if (any(type(value) is not int for value in (i, p, pos, keep))
                    or not 0 <= i < len(steps) or not 0 <= p < len(steps)
                    or i == p or i in protected or i in suppressed
                    or not boundary < pos < end - 1
                    or not boundary < keep < end
                    or lines[pos+1] != "" or pos+1 in groups
                    or deleted.intersection((pos, pos+1))
                    or direct_owner_position(lines, owners, i) != pos
                    or direct_owner_position(lines, owners, p) != keep
                    or groups.get(pos) != (lines[pos], (i,))
                    or groups.get(keep) != (lines[keep], (p,))
                    or model.step_citation_numbers[i]
                    or any(i in c.step_indices for c in model.citations)):
                return None
            if reason == CARDINALITY_REASON:
                if (keep >= pos or len(steps[i].premises) != 1
                        or steps[i].premises[0] is not steps[p]):
                    return None
            elif reason == CYCLIC_REASON:
                if (p != model.root_index or keep <= pos or len(steps[p].premises) != 1
                        or steps[p].premises[0] is not steps[i]):
                    return None
            else:
                return None
            suppressed.add(i)
            retained.add(p)
            deleted.update((pos, pos+1))
        if suppressed & retained:
            return None
        if not plans:
            return lines, dict(owners), ()
        projection = ProjectionRows(lines)
        for pos in sorted((p.input_position for p in plans), reverse=True):
            projection.replace(pos, pos+2, [], [])
        origins = [p for p in range(len(lines)) if p not in deleted]
        if projection.origins != origins:
            return None
        updated = dict(owners)
        result = projection.synchronize(lines, updated)
        if (set(updated) != original_keys - suppressed
                or not retained <= set(updated)
                or model.root_index not in updated
                or len(result) != len(origins)
                or not all(result[j] is lines[p] for j, p in enumerate(origins))):
            return None
        expected = {origins.index(pos): group for pos, group in groups.items() if pos not in deleted}
        if group_emission_owners(updated, result) != expected:
            return None
        records = tuple(PostSplitSuppressionRecord(plan, origins.index(plan.retained_input_position))
                        for plan in plans)
        return result, updated, records
    except (TypeError, ValueError, IndexError, KeyError, AttributeError):
        return None


def project_owned_post_split_suppressions(lines, model, owners):
    """Connect the two audited row-only passes atomically on an exact split map.

    Returned ledger positions are relative to their own stage inputs/outputs.
    No partially tracked output is published when either stage cannot prove
    its owner contract. The caller may use the historical rendering path.
    """
    from phase179_r18_common_finite_order_renderer.projection import (
        project_owned_redundant_group_order_lines,
    )
    from phase171_r20r12_verified_cyclic_narrative.projection import (
        project_owned_redundant_cyclic_conclusion,
    )

    order = project_owned_redundant_group_order_lines(lines, model, owners)
    if order is None:
        return None
    rows, current, first = order
    cyclic = project_owned_redundant_cyclic_conclusion(rows, model, current)
    if cyclic is None:
        return None
    result, updated, second = cyclic
    ledger = first + second
    suppressed = {entry.plan.suppressed_index for entry in ledger}
    if (len(suppressed) != len(ledger) or suppressed & set(updated)
            or set(updated) | suppressed != set(owners)
            or any(entry.plan.retained_index not in updated for entry in ledger)):
        return None
    return result, updated, ledger
