"""Direct premise references for an already checked multi-root section plan.

No ancestry-based inference, textual conclusion matching, or new proof step.
The section planner owns the validation of emission positions and root order.
"""
from __future__ import annotations


def premise_reference_prefix(text, hypothesis, prior_numbers):
    """Join the checked premise labels to an existing reason, if present."""
    labels = (['仮定'] if hypothesis else []) + [f'({n})' for n in prior_numbers]
    if not labels:
        return ''
    reason = 'および'.join(labels)
    if not hypothesis and len(labels) == 1:
        reason += ' '
    head, delimiter, _ = text.partition('$')
    # This only chooses the grammatical connector, never the proof premises.
    if delimiter and head.endswith(('より, ', 'を用いて, ')):
        return reason + 'および'
    return reason + 'より, '


def plan_direct_premise_references(roots, hypotheses, parents, representatives,
                                   owners, section_plan):
    """Return (position, step index, hypothesis, prior numbers, prefix).

    The caller supplies a nonempty plan from plan_owned_proof_sections for
    these exact parents, representatives and owners. Only direct recorded
    premise identities (or their checked display representatives) qualify.
    An earlier numbered root must already have its own emitted section.
    """
    if not section_plan:
        return ()
    if (len(set(hypotheses)) != len(hypotheses)
            or any(type(h) is not int or not 0 <= h < len(parents)
                   or parents[h] or representatives[h] != h for h in hypotheses)
            or set(hypotheses).intersection(roots)):
        return ()
    hypothesis_set = set(hypotheses)
    root_numbers = {representatives[r]: n for n, r in enumerate(roots, 1)}
    from phase178_r17r3_common_renderer.projection import group_emission_owners

    try:
        groups = group_emission_owners(owners)
    except ValueError:
        return ()
    results = []
    for pos, (text, indices) in sorted(groups.items()):
        if any(not 0 <= index < len(parents) for index in indices):
            return ()
        number = max(n for start, n in section_plan if start <= pos)
        inside = {representatives[i] for i in indices}
        direct = tuple(p for i in indices for p in parents[i]
                       if representatives[p] not in inside)
        index = indices[-1]
        hypothesis = any(p in hypothesis_set for p in direct)
        prior = tuple(sorted({root_numbers[representatives[p]] for p in direct
                              if representatives[p] in root_numbers
                              and root_numbers[representatives[p]] < number}))
        prefix = premise_reference_prefix(text, hypothesis, prior)
        if prefix:
            results.append((pos, index, hypothesis, prior, prefix))
    return tuple(results)
