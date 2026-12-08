"""Pure proof-model projection of narrative display order.

This module does not infer results, references, or new proof steps.
It only moves a quotient presentation after an existing later domain
presentation, retaining original step indices for provenance.
"""
from __future__ import annotations

from dataclasses import dataclass

from phase168_r3_3_proof_narrative_model import ProofNarrativeModel
from phase165_r12_r2_quotient_rules import QuotientIsomorphismStatement
from proof import Relation, RelationType


@dataclass(frozen=True)
class NarrativeOrderEntry:
    step_index: int
    after_indices: tuple[int, ...] = ()


def project_narrative_order(
    model: ProofNarrativeModel,
    suppressed_exactness: frozenset[int] | set[int] = frozenset(),
    *, allow_equal: bool = True,
) -> tuple[NarrativeOrderEntry, ...]:
    """Order proven steps without reversing a ProofStep premise dependency.

    Real proof dependencies are mandatory. Two presentation preferences are
    permitted only when their witness statements already occur in the model:
    the source-group presentation precedes its quotient, and a suspension
    generator is described after the relevant certified transport evidence.
    A stable topological order keeps unrelated steps in their original order.
    """
    from heapq import heappop, heappush
    from phase168_r3_3_proof_narrative_model import narrative_step_locator

    from expression import IteratedSuspension
    from homotopy_groups import (
        FiniteCyclicGroup, TodaIteratedSuspensionMap, TodaSuspensionMap,
    )
    from phase165_r14_r14_diagonal_and_prop42 import GeneratorSuspension
    from phase165_r14_r6_generic_iso import GeneratorImage
    from toda_rules import Toda45IsomorphismStatement

    if not isinstance(model, ProofNarrativeModel):
        raise TypeError("model must be ProofNarrativeModel")
    total = len(model.steps)
    if any(type(i) is not int or not 0 <= i < total
           for i in suppressed_exactness):
        raise ValueError("invalid suppressed proof-step index")

    # Keep all nodes (including non-rendered and suppressed ones) in the
    # dependency graph. Suppressing their prose does not erase their proofs.
    successors = [set() for _ in range(total)]
    predecessors = [set() for _ in range(total)]

    locate_step = narrative_step_locator(model.steps, allow_equal=allow_equal)

    def locate(premise):
        index = locate_step(premise)
        if index is None:
            raise ValueError("Proof Tree premise is missing from narrative model")
        return index

    def precedes_or_equals(start, destination):
        pending = [start]
        visited = set()
        while pending:
            current = pending.pop()
            if current == destination:
                return True
            if current in visited:
                continue
            visited.add(current)
            pending.extend(successors[current])
        return False

    def add_dependency(before, after, *, editorial=False):
        if before == after or before in predecessors[after]:
            return before != after
        if precedes_or_equals(after, before):
            if editorial:
                return False
            raise ValueError("Proof Tree contains a premise cycle")
        successors[before].add(after)
        predecessors[after].add(before)
        return True

    for index, step in enumerate(model.steps):
        for premise in step.premises:
            add_dependency(locate(premise), index)

    # Present a quotient only after an existing equality for its domain.
    for index, step in enumerate(model.steps):
        quotient = step.conclusion
        if not isinstance(quotient, QuotientIsomorphismStatement):
            continue
        for later in range(index + 1, total):
            candidate = model.steps[later].conclusion
            if (later not in suppressed_exactness
                    and isinstance(candidate, Relation)
                    and candidate.relation_type is RelationType.EQUALITY
                    and candidate.lhs == quotient.domain):
                add_dependency(later, index, editorial=True)
                break

    # A single E step and an iterated E^r step use the same witness search:
    # match an existing Toda isomorphism to the existing generator's target,
    # then inspect an actual cyclic-transport inference using that theorem.
    for index, step in enumerate(model.steps):
        generator = step.conclusion
        if not isinstance(generator, (GeneratorSuspension, GeneratorImage)):
            continue
        if not isinstance(generator.map, TodaSuspensionMap):
            continue
        for iso_index, iso_step in enumerate(model.steps):
            iso = iso_step.conclusion
            if not (isinstance(iso, Toda45IsomorphismStatement)
                    and isinstance(iso.map, TodaIteratedSuspensionMap)
                    and iso.map.target_group == generator.map.target_group):
                continue
            transported_index = next((relation_index
                for relation_index, relation_step in enumerate(model.steps)
                if isinstance(relation_step.conclusion, Relation)
                and relation_step.conclusion.relation_type is RelationType.EQUALITY
                and relation_step.conclusion.lhs == iso.map.target_group
                and isinstance(relation_step.conclusion.rhs, FiniteCyclicGroup)
                and isinstance(relation_step.conclusion.rhs.generator, IteratedSuspension)
                and any(locate(parent) == iso_index
                        for parent in relation_step.premises)
                and any(isinstance(parent.conclusion, Relation)
                        and parent.conclusion.lhs == iso.map.source_group
                        for parent in relation_step.premises)
            ), None)
            if transported_index is None:
                continue
            source_indices = [locate(parent)
                for parent in model.steps[transported_index].premises
                if isinstance(parent.conclusion, Relation)
                and parent.conclusion.lhs == iso.map.source_group]
            if not source_indices:
                continue
            # When E itself is the transport, the generator image may be
            # explained after the isomorphism. If it is only the final link
            # of E^r, explain it after the transported group is established.
            anchor = (iso_index if generator.map.source_group == iso.map.source_group
                      else transported_index)
            # A single extension to the generator is valid only if all its
            # editorial prerequisites can be imposed without a proof cycle.
            if (not precedes_or_equals(index, anchor)
                    and all(not precedes_or_equals(index, source)
                            for source in source_indices)):
                for source in source_indices:
                    add_dependency(source, index, editorial=True)
                add_dependency(anchor, index, editorial=True)
            break

    indegree = [len(items) for items in predecessors]
    ready = []
    for index, degree in enumerate(indegree):
        if degree == 0:
            heappush(ready, index)
    ordered = []
    while ready:
        index = heappop(ready)
        ordered.append(index)
        for after in sorted(successors[index]):
            indegree[after] -= 1
            if indegree[after] == 0:
                heappush(ready, after)
    if len(ordered) != total:
        raise ValueError("Proof Tree has a cyclic dependency")

    # Keep the NarrativeOrderEntry API; no post-hoc deferred child rendering.
    return tuple(
        NarrativeOrderEntry(index)
        for index in ordered
        if index not in suppressed_exactness
    )


def project_scoped_step_representatives(model: ProofNarrativeModel) -> tuple[int, ...]:
    """Retain the historical scoped-model API and its validation contract."""
    if not isinstance(model, ProofNarrativeModel):
        raise TypeError('model must be ProofNarrativeModel')
    if not model.root_indices or model.root_index is not None:
        raise ValueError('scoped narrative forest required')
    return project_step_representatives(model)


def project_step_representatives(
    model: ProofNarrativeModel, *, preserve_recorded_indices: bool = False,
) -> tuple[int, ...]:
    """Project exact recorded nodes, independently of the type of proof goal.

    Exact-index consumers can request identity representatives. Otherwise use
    identity postorder and share only structurally equivalent inference prose.
    This does not change, merge, or certify any ProofStep. GIVEN and HYPOTHESIS
    nodes always retain their original identities.
    """
    from proof import ProofRule

    if not isinstance(model, ProofNarrativeModel):
        raise TypeError('model must be ProofNarrativeModel')
    if len(model.step_citation_numbers) != len(model.steps):
        raise ValueError('invalid step citation map')
    positions = {id(step): i for i, step in enumerate(model.steps)}
    if len(positions) != len(model.steps):
        raise ValueError('duplicate ProofStep identities')
    if preserve_recorded_indices:
        # Existing exact-index projections and the historical equal-premise
        # order API retain their recorded nodes. Ordering validates edges.
        return tuple(range(len(model.steps)))
    representatives: list[int] = []
    buckets: dict[tuple, list[int]] = {}
    for index, step in enumerate(model.steps):
        parents = tuple(positions.get(id(p)) for p in step.premises)
        if any(p is None or p >= index for p in parents):
            raise ValueError('scoped proof must be in exact identity postorder')
        if step.rule is not ProofRule.INFERENCE or step.inference_rule is None:
            representatives.append(index)
            continue
        rule = step.inference_rule
        key = (
            type(step.conclusion), repr(step.conclusion),
            tuple(representatives[p] for p in parents),
            rule.name, rule.description, repr(rule.literature_reference),
            model.step_citation_numbers[index], step.note,
            repr(step.foundational_reference),
        )
        match = None
        for old in buckets.get(key, ()):
            previous = model.steps[old]
            if (previous.conclusion == step.conclusion
                    and previous.foundational_reference == step.foundational_reference
                    and previous.inference_rule.literature_reference == rule.literature_reference):
                match = old
                break
        if match is None:
            buckets.setdefault(key, []).append(index)
            match = index
        representatives.append(match)
    return tuple(representatives)
