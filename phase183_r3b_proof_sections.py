"""Conclusion-numbered headings from exact proof ancestry and emitted rows.

This is presentation only. Neither the recorded graph nor any sentence is
reordered, reconstructed, verified, or replaced here.
"""
from __future__ import annotations


def plan_owned_proof_sections(lines, roots, parents, representatives, owners):
    """Return (original line position, conclusion number) pairs or no plan.

    Only an entirely owned, contiguous proof body is eligible. Each shared
    representative belongs to the first declared conclusion using it. A
    later root used by an earlier one, an unowned row, a conflicting owner,
    or a noncontiguous section declines the plan rather than guessing.
    """
    total = len(parents)
    if (len(roots) < 2 or len(set(roots)) != len(roots)
            or any(type(r) is not int or not 0 <= r < total for r in roots)
            or len(representatives) != total
            or any(type(r) is not int or not 0 <= r <= i
                   or representatives[r] != r for i, r in enumerate(representatives))
            or any(type(p) is not int or not 0 <= p < i
                   for i, ps in enumerate(parents) for p in ps)
            or not isinstance(owners, dict)):
        return ()
    starts = [i for i, line in enumerate(lines) if line in ('証明', '## 証明')]
    ends = [i for i, line in enumerate(lines) if line == '□']
    if (len(starts) != 1 or len(ends) != 1 or starts[0] >= ends[0]
            or any(line.strip() for line in lines[ends[0] + 1:])):
        return ()
    start, end = starts[0], ends[0]
    first = {}
    for number, root in enumerate(roots, 1):
        pending, seen = [root], set()
        while pending:
            index = pending.pop()
            if index in seen:
                continue
            seen.add(index)
            first.setdefault(representatives[index], number)
            pending.extend(parents[index])
    root_reps = tuple(representatives[r] for r in roots)
    if tuple(first.get(r) for r in root_reps) != tuple(range(1, len(roots) + 1)):
        return ()
    from phase178_r17r3_common_renderer.projection import group_emission_owners

    try:
        groups = group_emission_owners(owners, lines)
    except ValueError:
        return ()
    by_position = {}
    for pos, (_, indices) in groups.items():
        if (not start < pos < end
                or any(not 0 <= index < total for index in indices)):
            return ()
        reps = tuple(representatives[index] for index in indices)
        numbers = {first.get(rep) for rep in reps}
        if len(numbers) != 1 or None in numbers:
            return ()
        number, = numbers
        # A combined row may finish a section, but cannot contain a root
        # followed by another step, or mix two conclusion sections.
        if any(rep in root_reps for rep in reps[:-1]):
            return ()
        by_position[pos] = (number, reps[-1])
    body_positions = [i for i in range(start + 1, end) if lines[i].strip()]
    if set(body_positions) != set(by_position):
        return ()
    plan, previous, last_rep = [], 0, None
    for pos in body_positions:
        number, rep = by_position[pos]
        if number != previous:
            if number != previous + 1 or (previous and last_rep != root_reps[previous - 1]):
                return ()
            plan.append((pos, number))
            previous = number
        last_rep = rep
    if previous != len(roots) or last_rep != root_reps[-1]:
        return ()
    return tuple(plan)


def project_owned_proof_sections(lines, model, owners):
    """Use the same exact identities and display representatives as emission."""
    roots = getattr(model, 'root_indices', ())
    if getattr(model, 'root_index', None) is not None or len(roots) < 2 or owners is None:
        return lines
    from phase168_r3_29_order_projection import project_step_representatives

    steps = model.steps
    positions = {id(step): index for index, step in enumerate(steps)}
    if len(positions) != len(steps):
        return lines
    parents = tuple(tuple(positions.get(id(p)) for p in step.premises) for step in steps)
    try:
        representatives = project_step_representatives(model)
    except (TypeError, ValueError):
        return lines
    plan = plan_owned_proof_sections(lines, roots, parents, representatives, owners)
    if not plan:
        return lines
    from proof import ProofRule
    from phase183_r4_premise_references import plan_direct_premise_references

    result = list(lines)
    hypotheses = tuple(model.hypothesis_indices)
    actual_hypotheses = {i for i, step in enumerate(steps)
                         if step.rule is ProofRule.HYPOTHESIS}
    if set(hypotheses) == actual_hypotheses:
        for pos, _, _, _, prefix in plan_direct_premise_references(
                roots, hypotheses, parents, representatives, owners, plan):
            result[pos] = prefix + result[pos]
    for pos, number in reversed(plan):
        result[pos:pos] = [f'### ({number}) の証明', '']
    return result
