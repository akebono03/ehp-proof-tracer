"""Proof-tree-backed citation projection; no rendering or search decisions."""
from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from statement_proof_scope import StatementProof
from homotopy_groups import TodaPrimaryGroup

from phase165_r52_partial_proof import CertifiedAbstractStructure, PartialProofResult, ProofResult, ProofSearchStatus, is_group_proof_result
from proof import LiteratureReference, ProofRule, ProofStep
from unified_statement_registry import ProofStepLink, UnifiedStatementRegistry


@dataclass(frozen=True)
class NarrativeCitation:
    number: int
    reference: LiteratureReference
    step_indices: tuple[int, ...]
    assertion_ids: tuple[str, ...] = ()
    reference_ids: tuple[str, ...] = ()
    statement_bodies: tuple[str, ...] = ()


@dataclass(frozen=True)
class ProofNarrativeModel:
    steps: tuple[ProofStep, ...]
    citations: tuple[NarrativeCitation, ...]
    step_citation_numbers: tuple[tuple[int, ...], ...]
    # Compatibility field for the historical single-group display API.
    root_index: int | None
    status: ProofSearchStatus | None = None
    target: TodaPrimaryGroup | None = None
    open_goals: tuple[object, ...] = ()
    diagnostics: tuple[str, ...] = ()
    abstract_structure: CertifiedAbstractStructure | None = None
    # All newly built models carry exact ordered conclusion and hypothesis
    # indices, regardless of the number of conclusions. No proof is certified
    # by these display indices. root_index remains a compatibility projection.
    root_indices: tuple[int, ...] = ()
    hypothesis_indices: tuple[int, ...] = ()


def narrative_step_locator(steps: tuple[ProofStep, ...], *, allow_equal: bool = False):
    """Index recorded nodes by identity; allow unique equality only for old APIs.

    Missing or ambiguous nodes return None. This is display binding, not proof
    verification or structural sharing of inferred statements.
    """
    positions = {id(step): i for i, step in enumerate(steps)}
    if len(positions) != len(steps):
        raise ValueError("duplicate ProofStep identities")

    def locate(premise):
        index = positions.get(id(premise))
        if index is not None or not allow_equal:
            return index
        matches = [i for i, step in enumerate(steps) if step == premise]
        return matches[0] if len(matches) == 1 else None

    return locate


def root_ancestor_step_indices(
    steps: tuple[ProofStep, ...], root_index: int, *, allow_equal: bool = True,
) -> frozenset[int]:
    """Find recorded ancestors; equality is only a historical display option.

    The old two-argument API retains its unique-equal fallback. Common
    completed-result callers explicitly require exact node identity.
    This traversal does not authenticate or replay mathematical evidence.
    """
    if type(root_index) is not int or not 0 <= root_index < len(steps):
        raise ValueError("complete proof requires a valid root index")
    locate = narrative_step_locator(steps, allow_equal=allow_equal)
    visited: set[int] = set()
    pending = [root_index]
    while pending:
        index = pending.pop()
        if index in visited:
            continue
        visited.add(index)
        for premise in steps[index].premises:
            source = locate(premise)
            if source is None:
                raise ValueError("missing or ambiguous ProofStep premise" if allow_equal
                                 else "missing exact ProofStep premise")
            pending.append(source)
    return frozenset(visited)


def narrative_graph_context(model, *, representatives=None):
    """Resolve exact recorded edges and consumers, never certify a proof.

    Parent rows retain original indices. Consumers include every recorded
    node, even outside the root scope; optional display representatives
    merge only consumer accounting, not premise identities.
    """
    if (getattr(model, 'status', None) is not ProofSearchStatus.COMPLETE
            or getattr(model, 'open_goals', ())):
        return None
    steps = getattr(model, 'steps', None)
    numbers = getattr(model, 'step_citation_numbers', None)
    root = getattr(model, 'root_index', None)
    roots = (root,) if root is not None else getattr(model, 'root_indices', ())
    if (not isinstance(steps, tuple) or not isinstance(numbers, tuple)
            or len(steps) != len(numbers) or not roots):
        return None
    try:
        locate = narrative_step_locator(steps)
        scope = frozenset().union(*(root_ancestor_step_indices(steps, r, allow_equal=False)
                                    for r in roots))
    except ValueError:
        return None
    parents = tuple(tuple(locate(p) for p in step.premises) for step in steps)
    if any(p is None for ps in parents for p in ps):
        return None
    reps = tuple(range(len(steps))) if representatives is None else representatives
    if (len(reps) != len(steps) or any(type(r) is not int or not 0 <= r <= i
                                     or reps[r] != r for i, r in enumerate(reps))):
        return None
    consumers = {i: set() for i in reps}
    for i, ps in enumerate(parents):
        for p in ps:
            consumers[reps[p]].add(reps[i])
    return scope, parents, consumers, locate


def verified_narrative_steps(result: PartialProofResult | StatementProof | ProofResult) -> tuple[ProofStep, ...]:
    """Collect presentation nodes from the common result, never certify them.

    Ordered search records are retained verbatim. The current scope contract
    stores roots rather than a complete ordered record; expand those exact
    roots and declared hypotheses in postorder. Auxiliary abstract evidence
    retains its existing guarded traversal. No rule replay is introduced.
    """
    from statement_proof_scope import StatementProofScope
    from phase165_r52_partial_proof import normalize_proof_result

    common = result if isinstance(result, ProofResult) else normalize_proof_result(result)
    root_record = isinstance(common.source_scope, StatementProofScope)
    if not root_record and not is_group_proof_result(common):
        raise TypeError("result must be PartialProofResult or a valid ProofResult")

    record = common.recorded_steps
    if root_record:
        if (len(record) != len(common.roots)
                or any(a is not b for a, b in zip(record, common.roots))):
            raise ValueError("scoped record must retain exact conclusion roots")
        nodes = []
        seeds = record + common.hypothesis_steps
    else:
        # Do not trim, deduplicate, reorder or fill gaps in an observed
        # search record, even for incomplete searches.
        nodes = list(record)
        seeds = ()
    seen = {id(step) for step in nodes}
    active = set()

    def visit(step):
        if not isinstance(step, ProofStep):
            raise TypeError("invalid scoped proof step")
        key = id(step)
        if key in active:
            raise ValueError("cyclic proof ancestry")
        if key in seen:
            return
        active.add(key)
        for premise in step.premises:
            visit(premise)
        active.remove(key)
        seen.add(key)
        nodes.append(step)

    for seed in seeds:
        visit(seed)

    structure = common.abstract_structure
    if structure is not None:
        if structure.group != common.search_request or common.status is ProofSearchStatus.COMPLETE:
            raise ValueError("incompatible abstract certificate for narrative")
        from phase173_r4_r15r16r3_staged_guard_fix.tree_adapter import (
            verified_tree_postorder,
        )
        # Retain the guarded traversal even if a node is already recorded.
        # Merge only by identity, never by equality or rendered text.
        for step in verified_tree_postorder(structure.proof_step):
            key = id(step)
            if key not in seen:
                seen.add(key)
                nodes.append(step)
    return tuple(nodes)


def scoped_narrative_indices(result, steps):
    """Compatibility entry for scoped results; use the common projection."""
    from phase165_r52_partial_proof import normalize_proof_result
    from statement_proof_scope import StatementProofScope

    common = normalize_proof_result(result)
    if not isinstance(common.source_scope, StatementProofScope):
        raise TypeError("expected scoped proof result")
    return narrative_step_indices(common, steps)


def narrative_step_indices(
    result: ProofResult, steps: tuple[ProofStep, ...],
) -> tuple[tuple[int, ...], tuple[int, ...]]:
    """Project exact ordered indices once, retaining scoped ownership checks."""
    from statement_proof_scope import StatementProofScope, same_statement

    scope = result.source_scope
    scoped = isinstance(scope, StatementProofScope)
    positions = {id(step): index for index, step in enumerate(steps)}
    if scoped:
        owned = tuple(scope.hypothesis_step(h) for h in scope.hypotheses)
        if (len(result.hypothesis_steps) != len(owned)
                or not all(a is b for a, b in zip(result.hypothesis_steps, owned))):
            raise ValueError("foreign scoped hypothesis")
        if len(positions) != len(steps) or len(result.roots) != len(scope.conclusions):
            raise ValueError("invalid scoped narrative forest")
        for root, goal in zip(result.roots, scope.conclusions):
            if root.rule is not ProofRule.INFERENCE or not same_statement(root.conclusion, goal):
                raise ValueError("scoped root does not match its conclusion")
        if any(step.rule is ProofRule.HYPOTHESIS and not scope.owns_hypothesis(step)
               for step in steps):
            raise ValueError("foreign scoped hypothesis")
    roots = tuple(positions[id(root)] for root in result.roots)
    hypotheses = tuple(positions[id(step)] for step in result.hypothesis_steps)
    if scoped and (not roots or len(set(roots)) != len(roots)
                   or set(roots) & set(hypotheses)):
        raise ValueError("invalid scoped narrative roots")
    return roots, hypotheses


def citation_link_matches(
    result: PartialProofResult | StatementProof | ProofResult,
    step: ProofStep,
    link: ProofStepLink,
) -> bool:
    """Match registered presentation links, not authenticate proof evidence.

    Native completed results and scoped proofs require exact node identity.
    Historical group inputs and incomplete group records retain their existing
    value-based display compatibility. Never match by conclusion alone.
    """
    if link.step is None:
        return False
    if link.step is step:
        return True
    if isinstance(result, PartialProofResult) or (
        isinstance(result, ProofResult)
        and result.source_scope is None
        and result.status is not ProofSearchStatus.COMPLETE
    ):
        return link.step == step
    return False


def build_proof_narrative_model(
    result: PartialProofResult | StatementProof | ProofResult,
    *,
    registry: UnifiedStatementRegistry | None = None,
    proof_links: tuple[ProofStepLink, ...] = (),
) -> ProofNarrativeModel:
    """Project only explicit proof-step and registered-link citations.

    Native completed results require exact ProofStep identity; historical
    group and incomplete records retain value-based display compatibility.
    A matching conclusion or display string is never sufficient. Root inference citations
    remain eligible. Neither a root conclusion nor an unused registry assertion
    becomes a premise through this projection.
    """
    from statement_proof_scope import StatementProof, StatementProofScope
    from phase165_r52_partial_proof import normalize_proof_result
    scoped = isinstance(result, StatementProof) or (
        isinstance(result, ProofResult) and isinstance(result.source_scope, StatementProofScope)
    )
    if not scoped and not is_group_proof_result(result):
        raise TypeError("result must be PartialProofResult or a valid ProofResult")
    if registry is not None and not isinstance(registry, UnifiedStatementRegistry):
        raise TypeError("registry must be UnifiedStatementRegistry or None")
    if not isinstance(proof_links, tuple) or not all(
        isinstance(link, ProofStepLink) for link in proof_links
    ):
        raise TypeError("proof_links must be a tuple of ProofStepLink")
    if proof_links and registry is None:
        raise ValueError("registry is required for proof_links")

    from phase168_r3_37c_reference_projection import (
        project_step_rule_reference,
    )
    common = normalize_proof_result(result)
    steps = verified_narrative_steps(common)
    roots, hypotheses = narrative_step_indices(common, steps)
    # The old single-group API is a compatibility projection only.
    root_index = None if scoped or not roots else roots[0]
    # Preserve the full search record; only completed root ancestry is cited.
    citation_scope = (
        frozenset().union(*(root_ancestor_step_indices(
            steps, i, allow_equal=isinstance(result, PartialProofResult),
        ) for i in roots))
        if common.status is ProofSearchStatus.COMPLETE
        else frozenset(range(len(steps)))
    )
    # Locator is the printed source position. Labels are presentation metadata,
    # not independent source identities. Exact matching avoids conflating nearby
    # propositions or components with different locators.
    references: list[LiteratureReference] = []
    locators: list[str] = []
    associations: list[list[int]] = []
    assertion_ids: list[list[str]] = []
    reference_ids: list[list[str]] = []
    registry_index: dict[str, int] = {}
    per_step: list[tuple[int, ...]] = []

    for step_index, step in enumerate(steps):
        if step_index not in citation_scope:
            per_step.append(())
            continue
        linked: list[tuple[LiteratureReference, str | None, str | None]] = []
        if registry is not None:
            for link in proof_links:
                if not citation_link_matches(result, step, link):
                    continue
                assertion = registry.assertion(link.assertion_id)
                entry = registry.reference(assertion.reference_id)
                linked.append((LiteratureReference(
                    label=entry.locator, locator=entry.locator,
                ), assertion.assertion_id, assertion.reference_id))

        located = list(linked)
        rule_reference = project_step_rule_reference(
            step, source_scope=common.source_scope,
        )
        if rule_reference is not None:
            rule_locator = rule_reference.locator or rule_reference.label
            # A registry heading may include a descriptive title following the
            # short printed heading attached to the very same GIVEN. Only that
            # heading/title shape is an alias; a numbered subsection or a
            # genuinely different locator remains a distinct citation.
            def same_source_heading(registered: LiteratureReference) -> bool:
                registered_locator = registered.locator or registered.label
                if registered_locator == rule_locator:
                    return True
                if step.rule is not ProofRule.GIVEN:
                    return False
                prefix = rule_locator + " "
                if not registered_locator.startswith(prefix):
                    return False
                suffix = registered_locator[len(prefix):]
                return suffix.startswith("The ") and len(suffix) > 4

            if not any(same_source_heading(reference) for reference, _, _ in linked):
                located.append((rule_reference, None, None))

        numbers: list[int] = []
        for reference, assertion_id, reference_id in located:
            locator = reference.locator or reference.label
            # The registered identity takes precedence over display labels.
            # Printed locator remains the compatibility fallback for independent
            # registry copies and inference rules without a registry entry.
            if reference_id is not None and reference_id in registry_index:
                ref_index = registry_index[reference_id]
            elif locator in locators:
                ref_index = locators.index(locator)
            else:
                ref_index = len(references)
                locators.append(locator)
                references.append(reference)
                associations.append([])
                assertion_ids.append([])
                reference_ids.append([])
            if reference_id is not None:
                registry_index[reference_id] = ref_index
                if reference_id not in reference_ids[ref_index]:
                    reference_ids[ref_index].append(reference_id)
                # Prefer the richer registered locator over an earlier
                # inference-only display entry for the same printed source.
                if references[ref_index].locator != locator:
                    references[ref_index] = reference
            number = ref_index + 1
            if step_index not in associations[ref_index]:
                associations[ref_index].append(step_index)
            if assertion_id is not None and assertion_id not in assertion_ids[ref_index]:
                assertion_ids[ref_index].append(assertion_id)
            if number not in numbers:
                numbers.append(number)
        per_step.append(tuple(numbers))

    from phase168_r3_37c_reference_projection import (
        project_reference_bodies, project_cited_proof_step_reference_bodies,
    )
    citations = tuple(
        NarrativeCitation(
            number=i + 1,
            reference=reference,
            step_indices=tuple(associations[i]),
            assertion_ids=tuple(assertion_ids[i]),
            reference_ids=tuple(reference_ids[i]),
            statement_bodies=(
                project_reference_bodies(
                    registry, tuple(assertion_ids[i]),
                    scoped=common.source_scope is not None,
                )
                or project_cited_proof_step_reference_bodies(
                    reference, tuple(steps[j] for j in associations[i]),
                )
            ),
        )
        for i, reference in enumerate(references)
    )
    return ProofNarrativeModel(
        steps=steps,
        citations=citations,
        step_citation_numbers=tuple(per_step),
        root_index=root_index,
        status=common.status,
        target=common.search_request,
        open_goals=common.open_goals,
        diagnostics=common.diagnostics,
        abstract_structure=common.abstract_structure,
        root_indices=roots,
        hypothesis_indices=hypotheses,
    )
