"""Render an explicitly supplied Proof Narrative Model without source inference."""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from statement_proof_scope import StatementProof

from phase165_r52_partial_proof import PartialProofResult, ProofResult, ProofSearchStatus, is_group_proof_result
from phase168_r3_3_proof_narrative_model import ProofNarrativeModel
from phase168_r3_12_body_binding import build_narrative_body_lines


def project_typed_open_goal_displays(
    goals: tuple[object, ...],
) -> tuple[tuple[object, int], ...]:
    """Group only typed representations of the same pending group equality.

    This does not change ProofSearchResult, discharge any goal, or identify
    propositions from matching LaTeX. Keep the first actual goal as the
    representative and retain the exact multiplicity for the public reader.
    """
    from homotopy_groups import (
        DirectSumGroup, FiniteCyclicGroup, FreeCyclicGroup, TodaPrimaryGroup,
    )
    from phase165_r12_r2_quotient_rules import CyclicStructureStatement
    from proof import Relation, RelationType

    structures = (DirectSumGroup, FiniteCyclicGroup, FreeCyclicGroup)

    def typed_group_structure(goal: object) -> tuple[object, object] | None:
        if isinstance(goal, CyclicStructureStatement):
            if not isinstance(goal.group, TodaPrimaryGroup):
                return None
            if goal.order is None:
                structure = FreeCyclicGroup(goal.generator)
            elif type(goal.order) is int and goal.order >= 2:
                structure = FiniteCyclicGroup(goal.order, goal.generator)
            else:
                return None
            return (goal.group, structure)
        if isinstance(goal, Relation) and goal.relation_type is RelationType.EQUALITY:
            if isinstance(goal.lhs, TodaPrimaryGroup) and isinstance(goal.rhs, structures):
                return (goal.lhs, goal.rhs)
            if isinstance(goal.rhs, TodaPrimaryGroup) and isinstance(goal.lhs, structures):
                return (goal.rhs, goal.lhs)
        return None

    displays: list[tuple[object, int]] = []
    keys: list[tuple[object, object] | None] = []
    for goal in goals:
        key = typed_group_structure(goal)
        match = None
        if key is not None:
            for index, old_key in enumerate(keys):
                if old_key is not None and old_key == key:
                    match = index
                    break
        if match is None:
            displays.append((goal, 1))
            keys.append(key)
        else:
            representative, count = displays[match]
            displays[match] = (representative, count + 1)
    return tuple(displays)


def render_model_backed_narrative_markdown(
    result: PartialProofResult | StatementProof | ProofResult, model: ProofNarrativeModel,
    *, coset_layouts=None,
) -> str:
    """Render typed Proof Tree steps; preserve incomplete search state from model."""
    from proof import ProofRule, Relation, RelationType
    from map_facts import EHP_DELTA_MAP, EHP_E_MAP, EHP_H_MAP
    from toda_rules import TodaProp42ExactnessStatement
    from phase165_r14_r14_diagonal_and_prop42 import GeneratorSuspension
    from phase165_r14_r6_generic_iso import GeneratorImage, MapInjective
    from phase165_r12_r11_prop42_unified import TodaProp42GeneralExactnessStatement
    from phase165_r52_r27_r5_literature import TodaProp44UniversalStatement
    from phase168_r3_29_order_projection import project_narrative_order, project_step_representatives
    from phase169_r3k_narrative_projection import (
        project_bound_step_sentence, project_specialization_citation_evidence,
        project_compact_reason_citation_numbers, project_generator_order_reason,
    )
    from phase176_r3r55_equality_display_isolated.projection import project_zero_reason, project_equality_reason
    from phase168_r3_3_proof_narrative_model import (
        narrative_step_locator, root_ancestor_step_indices,
    )
    from phase169_r3k_narrative_projection import direct_premise_citation_numbers
    from phase168_r3_26_exactness_projection import project_exactness_chains
    from phase168_r3_27_typed_statement_projection import (
        group_tex, element_tex, typed_sentence, toda45_specialization_evidence,
        project_toda45_specialization_citation_numbers,
        project_stable_eta_notation_transition,
    )

    from statement_proof_scope import StatementProof, StatementProofScope
    scoped = isinstance(result, StatementProof) or (
        isinstance(result, ProofResult) and isinstance(result.source_scope, StatementProofScope)
    )
    if not scoped and not is_group_proof_result(result):
        raise TypeError("result must be PartialProofResult or a valid ProofResult")
    if not isinstance(model, ProofNarrativeModel):
        raise TypeError("model must be ProofNarrativeModel")
    body_lines = build_narrative_body_lines(result, model)
    body_by_step = {line.step_index: line for line in body_lines}
    incomplete = not scoped and result.status is not ProofSearchStatus.COMPLETE
    group_complete = not incomplete and not scoped
    legacy = isinstance(result, PartialProofResult)
    locate_step = None if incomplete else narrative_step_locator(model.steps, allow_equal=legacy)

    def direct_given_premise_citation_numbers(step, direct_numbers):
        """Use citations of an existing direct GIVEN premise, without replaying a rule.

        The Proof Tree is supplied by Backward Search. Citation ownership is
        already stored in the Narrative Model and is not re-inferred here.
        """
        if step.rule is not ProofRule.INFERENCE or len(step.premises) != 1:
            return ()
        given_step = step.premises[0]
        if given_step.rule is not ProofRule.GIVEN:
            return ()
        # Keep the old presentationally eligible typed statement families.
        # Proof validity itself was checked before this model was constructed.
        from homotopy_groups import TodaPrimaryGroupZeroStatement
        from phase165_r12_r15_toda51 import Toda51BelowDiagonalZeroStatement
        source, target = given_step.conclusion, step.conclusion
        is_direct_relation = isinstance(source, Relation) and isinstance(target, Relation)
        is_typed_zero = (
            isinstance(target, TodaPrimaryGroupZeroStatement)
            and isinstance(source, (TodaPrimaryGroupZeroStatement,
                                    Toda51BelowDiagonalZeroStatement))
        )
        # A verified GIVEN may wrap precisely the typed statement read by
        # the next inference.  Cite only the actual direct premise, never a
        # source discovered from locator text or matching display strings.
        embedded = getattr(source, "statement", None)
        is_cited_typed_statement = (
            embedded is not None
            and type(embedded) is type(target)
            and embedded == target
        )
        if not (is_direct_relation or is_typed_zero or is_cited_typed_statement):
            return ()
        return direct_numbers

    # Native metadata was validated by build_narrative_body_lines.
    # The historical manual model API still needs these publication checks.
    if legacy:
        if model.abstract_structure is not result.abstract_structure:
            raise ValueError("Narrative Model abstract certificate must match searched result")
        if incomplete and (
            model.status is not result.status
            or model.target != result.target
            or model.open_goals != result.open_goals
            or model.diagnostics != result.diagnostics
        ):
            raise ValueError("narrative model partial state must match searched result")
    chains = ()
    if not incomplete:
        roots = model.root_indices or (model.root_index,)
        protected_indices = frozenset(roots + model.hypothesis_indices)
        root_scope = frozenset().union(*(root_ancestor_step_indices(
            model.steps, i, allow_equal=legacy,
        ) for i in roots))

        # Single-root projections still consume original step indices.
        # Keep that compatibility contract until those projections are migrated.
        preserve_indices = model.root_index is not None
        if preserve_indices:
            chains = tuple(chain for chain in project_exactness_chains(model)
                           if all(i in root_scope for i in chain.step_indices))
        suppressed_exactness = {i for chain in chains for i in chain.step_indices}
        representatives = project_step_representatives(model, preserve_recorded_indices=preserve_indices)
        order = tuple(dict.fromkeys(representatives[entry.step_index]
                                    for entry in project_narrative_order(model, suppressed_exactness, allow_equal=legacy)
                                    if entry.step_index in root_scope))

    lines = ["使用する結果", ""]
    zero_hidden, zero_sentences = frozenset(), {}
    if scoped:
        from phase176_r3r55_equality_display_isolated.projection import (
            project_zero_transfer_chains, project_quantified_zero_chains,
        )
        zero_hidden, zero_sentences = project_zero_transfer_chains(model, order, body_by_step)
        quantified_hidden, quantified_sentences = project_quantified_zero_chains(model, order, body_by_step)
        zero_hidden = zero_hidden | quantified_hidden
        zero_sentences.update(quantified_sentences)
        from phase169_r3k_narrative_projection import project_exhaustive_case_sentences
        case_hidden, case_sentences = project_exhaustive_case_sentences(
            model, order, body_by_step, suppressed=zero_hidden, replaced=zero_sentences,
        )
        covered_definition_indices = set()
    elif incomplete:
        # A partial Proof Tree may contain pending premises. Display each
        # observed step in its recorded order, without claiming a new proof.
        order = tuple(range(len(model.steps)))
        target_latex = group_tex(model.target)
        if target_latex is None:
            raise ValueError("unsupported partial target group")
        lines = ["## 証明対象", "", f"${target_latex}$", "", "## 使用する結果", ""]

    from phase168_r3_37c_reference_projection import project_reference_locator

    from phase176_r3r56_cited_source_display_isolated.projection import (
        plan_source_citation_emissions, source_reference_clauses, project_source_bound_sentence,
    )
    source_references, source_body = plan_source_citation_emissions(model) if not incomplete else ((), {})
    reference_owners = {}
    for citation in model.citations:
        reference_start = len(lines)
        locator = project_reference_locator(citation, model, completed=not incomplete)
        lines.append(f"**[R{citation.number}] {locator}.**")
        lines.append("")
        for sentence in citation.statement_bodies:
            lines.extend((sentence, ""))
        if scoped and not citation.statement_bodies:
            lines.extend(("（引用内容の数式表示は未対応。詳細な証明記録を参照。）", ""))
        for clause in source_reference_clauses(citation, locator, lines[reference_start:], source_references):
            lines.extend((clause, ""))
        reference_owners[citation.number] = (reference_start, len(lines))
    if incomplete:
        if not model.citations:
            lines.extend(("参照情報を持つ ProofStep はありません。", ""))
        labels = {
            ProofSearchStatus.NOT_SEARCHED: "未探索",
            ProofSearchStatus.PARTIAL: "部分証明・未完成",
            ProofSearchStatus.SEARCH_FAILED: "証明未完成",
        }
        lines.extend(("---", "", "## 証明", "", f"**探索状態：{labels[model.status]}**", ""))
        if model.steps:
            lines.extend(("### 確認済み ProofStep（与件を含む）", ""))
    else:
        lines.extend(("証明", ""))
        if group_complete and not chains:
            target_name = group_tex(model.target)
            if target_name is not None:
                lines.extend((f"${target_name}$の群構造を決定する.", ""))
    for chain_index, chain in enumerate(chains):
        map_tex = {EHP_E_MAP: "E", EHP_H_MAP: "H", EHP_DELTA_MAP: r"\Delta"}
        sequence = group_tex(chain.arrows[0][0])
        for source, symbol, target in chain.arrows:
            if group_tex(target) is None or symbol not in map_tex:
                raise ValueError("unsupported certified exactness arrow")
            sequence += rf" \xrightarrow{{{map_tex[symbol]}}} {group_tex(target)}"
        # The merged sequence stands for these certified exactness ProofSteps.
        # Cite their own sources; never search bibliography labels by text.
        exactness_numbers = tuple(dict.fromkeys(
            number
            for step_index in chain.step_indices
            for number in (
                model.step_citation_numbers[step_index]
                + direct_premise_citation_numbers(
                    model, model.steps[step_index], locate_step=locate_step,
                    given_type=TodaProp42GeneralExactnessStatement
                )
            )
        ))
        prefix = (
            f"${group_tex(model.target)}$の群構造を決定するために, "
            if chain_index == 0 else "さらに, "
        )
        if exactness_numbers:
            tags = ", ".join(f"[R{number}]" for number in exactness_numbers)
            lines.append(f"{prefix}{tags}を用いて次の完全列を考える.")
        else:
            lines.append(f"{prefix}次の完全列を考える.")
        lines.append("")
        lines.append(f"${sequence}$.")
        lines.append("")
    # A later certified step can subsume a purely intermediate display step.
    # Keep both ProofSteps in the tree; omit prose only when the consumed
    # premise has no distinct citation and no other consumers.
    specialization_evidence = {}
    if not incomplete:
        for index in order:
            specialization_evidence[index] = project_specialization_citation_evidence(
                model, model.steps[index], zero_hidden if index in zero_sentences else frozenset(),
            )
    suppressed_body_indices = set()
    if group_complete:
        from expression import IteratedSuspension
        from homotopy_groups import FiniteCyclicGroup, TodaDeltaMap, TodaSuspensionMap
        from phase165_r12_r12_ehp_consequences import EHPImageEqualsKernelStatement
        from phase165_r12_r13_kernel_image import SuspensionKernelFreeCyclicStatement
        from toda_rules import TodaDeltaImageFreeCyclicStatement

        consumers = [set() for _ in model.steps]
        for consumer_index, consumer in enumerate(model.steps):
            for parent in consumer.premises:
                parent_index = locate_step(parent)
                if parent_index is not None:
                    consumers[parent_index].add(consumer_index)

        def only_consumed_by(candidate, consumer):
            index = locate_step(candidate)
            return index is not None and consumers[index] == {locate_step(consumer)}

        for later_index in order:
            consumer = model.steps[later_index]
            conclusion = consumer.conclusion
            if (consumer.rule is ProofRule.INFERENCE
                    and isinstance(conclusion, SuspensionKernelFreeCyclicStatement)
                    and len(consumer.premises) == 2):
                image_step, equality_step = consumer.premises
                image = image_step.conclusion
                equality = equality_step.conclusion
                if (isinstance(image, TodaDeltaImageFreeCyclicStatement)
                        and isinstance(equality, EHPImageEqualsKernelStatement)
                        and image.image_group == conclusion.kernel_group
                        and equality.window.first_map == EHP_DELTA_MAP
                        and equality.window.second_map == EHP_E_MAP
                        and image.map == TodaDeltaMap(
                            equality.window.source_term, equality.window.middle_term
                        )
                        and conclusion.map == TodaSuspensionMap(
                            equality.window.middle_term, equality.window.target_term
                        )):
                    earlier_index = locate_step(equality_step)
                    if (earlier_index is not None
                            and earlier_index in order
                            and earlier_index not in protected_indices
                            and equality_step.rule is ProofRule.INFERENCE
                            and not model.step_citation_numbers[earlier_index]
                            and only_consumed_by(equality_step, consumer)):
                        suppressed_body_indices.add(earlier_index)

            if (consumer.rule is ProofRule.INFERENCE
                    and isinstance(conclusion, Relation)
                    and len(consumer.premises) == 2
                    and isinstance(conclusion.rhs, FiniteCyclicGroup)):
                transported_step, witness_step = consumer.premises
                transported = transported_step.conclusion
                if (transported_step.rule is ProofRule.INFERENCE
                        and isinstance(transported, Relation)
                        and isinstance(transported.rhs, FiniteCyclicGroup)
                        and isinstance(witness_step.conclusion, GeneratorSuspension)
                        and transported.relation_type is RelationType.EQUALITY
                        and conclusion.relation_type is RelationType.EQUALITY
                        and isinstance(witness_step.conclusion.map, TodaSuspensionMap)
                        and isinstance(transported.rhs.generator, IteratedSuspension)
                        and type(transported.rhs.generator.exponent) is int
                        and transported.rhs.generator.exponent == 1
                        and element_tex(transported.rhs.generator.expression) is not None
                        and element_tex(transported.rhs.generator.expression)
                            == element_tex(witness_step.conclusion.source_generator)
                        and element_tex(conclusion.rhs.generator) is not None
                        and element_tex(conclusion.rhs.generator)
                            == element_tex(witness_step.conclusion.target_generator)
                        and transported.lhs == conclusion.lhs
                        and transported.rhs.order == conclusion.rhs.order
                        and transported.lhs == witness_step.conclusion.map.target_group):
                    earlier_index = locate_step(transported_step)
                    if (earlier_index is not None
                            and earlier_index in order
                            and earlier_index not in protected_indices
                            and not model.step_citation_numbers[earlier_index]
                            and only_consumed_by(transported_step, consumer)):
                        suppressed_body_indices.add(earlier_index)
    from homotopy_groups import TodaPrimaryGroupZeroStatement
    from expression import ScalarSymbol
    from homotopy_groups import TodaPrimaryGroup
    from web_group_proof_common import _group_proof_statement_latex
    displayed_cyclic_math = set()
    from phase171_r20r12_verified_cyclic_narrative.projection import (
        verified_order_four_summary,
        suppress_exact_duplicate_body_lines,
    )
    order_summary = verified_order_four_summary(model) if group_complete else None
    from phase179_r18_common_finite_order_renderer.projection import (
        legacy_summary_covered_ids, finite_statement_sentence,
    )
    covered_order_steps = legacy_summary_covered_ids(model, order_summary)
    # A certified composite GeneratorImage incorporates its two verified
    # generator-suspension premises. Suppress their separate prose only when
    # they are uncited, used by that image alone, and its eta-square image
    # can actually be displayed. No ProofSteps or citations are discarded.
    if group_complete:
        for image_index in order:
            image_step = model.steps[image_index]
            image = image_step.conclusion
            if (image_step.rule is not ProofRule.INFERENCE
                    or not isinstance(image, GeneratorImage)
                    or not isinstance(image.map, TodaSuspensionMap)
                    or len(image_step.premises) != 2
                    or element_tex(image.source_generator) is None
                    or element_tex(image.target_generator) is None
                    or not specialization_evidence[image_index][0]
                    or not all(isinstance(parent.conclusion, GeneratorSuspension)
                               for parent in image_step.premises)):
                continue
            for parent in image_step.premises:
                parent_index = locate_step(parent)
                if (parent_index is not None and parent_index in order
                        and parent_index not in protected_indices
                        and parent.rule is ProofRule.INFERENCE
                        and not model.step_citation_numbers[parent_index]
                        and only_consumed_by(parent, image_step)):
                    suppressed_body_indices.add(parent_index)
    # R10A: presentation-only projection of the already-verified E^r image chain.
    # The Proof Tree, its citations, and all original ProofSteps remain intact.
    from phase169_r10a_verified_stable_chain_projection.projection import (
        VerifiedStableImageChainDisplay,
        project_verified_stable_image_chain,
    )
    from phase169_r10a2_unified_one_stem.one_stem_projection import (
        project_verified_one_stem_notation_chain,
    )
    stable_chain_display = (
        (project_verified_stable_image_chain(model, order)
         or project_verified_one_stem_notation_chain(model, order))
        if group_complete else None
    )
    if stable_chain_display is not None:
        suppressed_body_indices.update(stable_chain_display.hidden_indices)
    # R10EC: a complete, verified direct-sum proof may present the actual
    # E^r endpoints, while retaining all certified ProofSteps and citations.
    from phase169_r10ec_direct_sum_narrative_projection.projection import (
        project_verified_direct_sum_transport,
    )
    direct_sum_display = (
        project_verified_direct_sum_transport(model, order)
        if group_complete else None
    )
    if direct_sum_display is not None:
        suppressed_body_indices.update(direct_sum_display.hidden_indices)
    if group_complete:
        from phase172_r2_suspension_relation_display.projection import (
            redundant_suspension_relation_indices,
        )
        suppressed_body_indices.update(
            redundant_suspension_relation_indices(
                model, order, suppressed_body_indices,
            )
        )
    hopf_display = None
    if group_complete:
        from phase172_r3_hopf_chain_display.projection import (
            project_verified_hopf_chain,
        )
        hopf_display = project_verified_hopf_chain(
            model, order, suppressed_body_indices,
        )
        if hopf_display is not None:
            suppressed_body_indices.update(hopf_display.hidden_indices)
    if group_complete:
        from phase172_r4_hopf_surjectivity_display.projection import (
            redundant_hopf_surjectivity_indices,
        )
        suppressed_body_indices.update(
            redundant_hopf_surjectivity_indices(
                model, order, suppressed_body_indices,
            )
        )
    protected_equalities = set(protected_indices) if scoped else set()
    if group_complete:
        if order_summary is not None:
            protected_equalities.update(order)
        if direct_sum_display is not None:
            protected_equalities.add(direct_sum_display.root_index)
        if stable_chain_display is not None:
            protected_equalities.add(stable_chain_display.root_index)
        if hopf_display is not None:
            protected_equalities.update((hopf_display.formula_index, hopf_display.image_index))
    if not incomplete:
        from phase176_r3r55_equality_display_isolated.projection import (
            bound_suppression_protection, plan_equality_suppression,
        )
        suppression_protected = set(protected_equalities)
        if scoped:
            suppression_protected.update(bound_suppression_protection(
                model, order, body_by_step, representatives,
                reserved=zero_hidden | case_hidden | set(zero_sentences) | set(case_sentences),
            ))
        suppressed_body_indices.update(plan_equality_suppression(
            model, order, suppressed_body_indices, suppression_protected,
        ))
    concise_delta_sentences = {}
    equality_chain_sentences = {}
    retained_cited_equalities = {}
    pre_emission_transfer_stages = []
    if group_complete:
        from phase183_r5b4d5_pre_emission_ownership import PreEmissionTransferStage
        from phase177_r17r1_finite_delta_reason_display.projection import project_concise_delta_display
        hidden, concise_delta_sentences = project_concise_delta_display(
            model, order, suppressed_body_indices,
        )
        suppressed_body_indices.update(hidden)
        from phase177_r17r4r1_prop25_suspension_elision.projection import (
            plan_prop25_suspension_elision,
        )
        prior_hidden = frozenset(suppressed_body_indices)
        transfer_protected = frozenset(protected_equalities)
        transfers = plan_prop25_suspension_elision(
            model, order, prior_hidden, transfer_protected,
        )
        pre_emission_transfer_stages.append(PreEmissionTransferStage(
            transfers, prior_hidden, transfer_protected,
        ))
        suppressed_body_indices.update(i for transfer in transfers for i in transfer.source_indices)
        from phase177_r17r4r2_prop25_equality_chain.projection import (
            plan_prop25_equality_chain,
        )
        prior_hidden = frozenset(suppressed_body_indices)
        transfers, equality_chain_sentences = plan_prop25_equality_chain(
            model, order, prior_hidden, transfer_protected,
        )
        pre_emission_transfer_stages.append(PreEmissionTransferStage(
            transfers, prior_hidden, transfer_protected,
        ))
        suppressed_body_indices.update(i for transfer in transfers for i in transfer.source_indices)
        from phase179_r33_common_equality_chain_renderer.projection import (
            plan_multiple_suspension_chain_steps,
        )
        prior_hidden = frozenset(suppressed_body_indices)
        transfer_protected = frozenset(
            protected_indices | protected_equalities | set(concise_delta_sentences)
            | set(equality_chain_sentences)
            | {i for i in order if id(model.steps[i]) in covered_order_steps}
        )
        transfers, multiple_chain_sentences = plan_multiple_suspension_chain_steps(
            model, order, body_by_step, prior_hidden, transfer_protected,
        )
        pre_emission_transfer_stages.append(PreEmissionTransferStage(
            transfers, prior_hidden, transfer_protected,
        ))
        suppressed_body_indices.update(
            i for transfer in transfers for i in transfer.source_indices
            if i not in transfer.already_hidden_indices
        )
        equality_chain_sentences.update(multiple_chain_sentences)
    composition_transfers = {}
    if not incomplete:
        from phase178_r12r2_zero_composition_elision.projection import (
            project_typed_zero_elision_indices,
        )
        unavailable = (protected_indices | protected_equalities
                       | set(concise_delta_sentences) | set(equality_chain_sentences)
                       | {i for i in order if id(model.steps[i]) in covered_order_steps})
        if scoped:
            unavailable = unavailable | zero_hidden | case_hidden | set(zero_sentences) | set(case_sentences)
        suppressed_body_indices.update(project_typed_zero_elision_indices(
            lines, model, order, suppressed=suppressed_body_indices,
            protected=unavailable, specialization_evidence=specialization_evidence,
        ))
        from phase178_r17r3_common_renderer.projection import project_composite_suspension_plan
        composition_hidden, composition_transfers = project_composite_suspension_plan(
            lines, model, order, suppressed=suppressed_body_indices,
            protected=unavailable, specialization_evidence=specialization_evidence,
            body_by_step=body_by_step,
        )
        suppressed_body_indices.update(composition_hidden)
        from phase178_r17r3_common_renderer.projection import project_typed_suspension_iso_indices
        suppressed_body_indices.update(project_typed_suspension_iso_indices(
            lines, model, order, suppressed=suppressed_body_indices,
            protected=unavailable, specialization_evidence=specialization_evidence,
        ))
        from phase179_r6r1_common_renderer_refinement.projection import project_typed_zero_inference_elision_indices
        suppressed_body_indices.update(project_typed_zero_inference_elision_indices(
            lines, model, order, suppressed=suppressed_body_indices,
            protected=unavailable, specialization_evidence=specialization_evidence, body_by_step=body_by_step,
        ))
    zero_equation_context = None
    if not incomplete:
        from phase178_r17r3_common_renderer.projection import graph_context
        from phase178_r12r1_suspension_composition_display.projection import project_zero_equation_sentence
        from phase179_r6r1_common_renderer_refinement.projection import project_zero_domain_reason
        zero_equation_context = graph_context(lines, model, with_dependencies=True)
    quotient_order_owners = {}

    def record_emission_owner(index, emission_start):
        if not incomplete and len(lines) == emission_start + 2 and lines[-1] == "":
            quotient_order_owners[index] = (emission_start, lines[emission_start])

    for index in order:
        if order_summary is not None and index == model.root_index:
            emission_start = len(lines)
            lines.extend((order_summary, ""))
            # The existing verified summary covers these exact typed steps.
            # Its final cyclic-structure conclusion remains a separate owner.
            members = tuple(i for i, step in enumerate(model.steps)
                            if id(step) in covered_order_steps)
            if (len(members) >= 2 and len(members) == len(covered_order_steps)
                    and set(members) <= root_scope
                    and index not in members
                    and not set(members).intersection(quotient_order_owners)):
                from phase178_r17r3_common_renderer.projection import MergedEmissionOwner
                owner = MergedEmissionOwner(emission_start, order_summary, members)
                quotient_order_owners.update((i, owner) for i in members)
        if direct_sum_display is not None and index == direct_sum_display.root_index:
            lines.extend((direct_sum_display.statement, ""))
        if stable_chain_display is not None and index == stable_chain_display.root_index:
            source_tags = ", ".join(
                f"[R{number}]" for number in stable_chain_display.citation_numbers
            )
            compressed_statement = (
                rf"$E^{{{stable_chain_display.exponent}}}"
                rf"({stable_chain_display.source_tex})="
                rf"{stable_chain_display.target_tex}$"
            )
            if source_tags:
                prefix = f"{source_tags}より, "
            elif isinstance(stable_chain_display, VerifiedStableImageChainDisplay):
                prefix = "Definition より, "
            else:
                prefix = ""
            lines.extend((f"{prefix}{compressed_statement}.", ""))
        if index in suppressed_body_indices:
            continue
        if index in equality_chain_sentences:
            emission_start = len(lines)
            lines.extend((equality_chain_sentences[index], ""))
            record_emission_owner(index, emission_start)
            continue
        if hopf_display is not None and index in (
            hopf_display.formula_index, hopf_display.image_index,
        ):
            latex, fallback = _group_proof_statement_latex(
                model.steps[index].conclusion,
            )
            if latex is None or fallback is not None:
                raise ValueError("verified Hopf line cannot be rendered")
            numbers = (
                hopf_display.formula_citations
                if index == hopf_display.formula_index
                else hopf_display.image_citations
            )
            source_tags = ", ".join(f"[R{number}]" for number in numbers)
            emission_start = len(lines)
            lines.extend((f"{source_tags}より, ${latex}$.", ""))
            record_emission_owner(index, emission_start)
            continue
        step = model.steps[index]
        statement = step.conclusion
        # The existing verified Phase 171 summary covers these exact nodes.
        if id(step) in covered_order_steps:
            continue
        if group_complete:
            from phase169_r3k_narrative_projection import duplicate_group_relation_notice
            notice = duplicate_group_relation_notice(model, index, displayed_cyclic_math)
            if notice is not None:
                # The duplicate has already been displayed; its provenance
                # remains in Reference and the verified Proof Tree.
                if notice and order_summary is None:
                    lines.extend((notice, ""))
                continue
            from homotopy_groups import FiniteCyclicGroup
            if (isinstance(statement, Relation)
                    and statement.relation_type is RelationType.EQUALITY
                    and isinstance(statement.lhs, TodaPrimaryGroup)
                    and isinstance(statement.rhs, FiniteCyclicGroup)):
                latex, problem = _group_proof_statement_latex(statement)
                if latex is not None and problem is None:
                    displayed_cyclic_math.add(latex)
        body_line = body_by_step.get(index)
        tags = ", ".join(f"[R{number}]" for number in model.step_citation_numbers[index])
        prefix = ((f"{tags}より, " if step.rule is ProofRule.GIVEN else f"{tags}を用いて, ")
                  if tags and (step.rule is ProofRule.GIVEN or not group_complete) else "")
        if incomplete:
            # Observed steps and unresolved goals are not a completed proof.
            finite_sentence = finite_statement_sentence(statement, step)
            if isinstance(statement, str):
                statement_text = statement
            elif finite_sentence is not None:
                statement_text = finite_sentence
            elif body_line is not None:
                statement_text = f"${body_line.statement_latex}$"
            else:
                statement_text = typed_sentence(statement, step)
                if statement_text is None:
                    latex, fallback = _group_proof_statement_latex(statement)
                    if latex is None or fallback is not None:
                        continue
                    statement_text = f"${latex}$"
            role = "与件" if step.rule is ProofRule.GIVEN else "推論"
            lines.append(f"- {role}: {prefix}{statement_text}")
            continue
        direct_numbers = direct_premise_citation_numbers(model, step, locate_step=locate_step)
        specialization, definitions = specialization_evidence[index]
        specialization_prefix = (", ".join(f"[R{number}]" for number in specialization) + (
            "の定義と既に示した零等式より, " if index in zero_sentences else "より, ")
            if specialization else "")
        if scoped:
            # Declared hypotheses and unrenderable intermediates remain in
            # the query view/trace. Do not discard a binder to obtain prose.
            if (step.rule is ProofRule.HYPOTHESIS or index in zero_hidden or index in case_hidden
                    or (body_line is None and not isinstance(statement, str))):
                continue
            if not tags:
                if direct_numbers:
                    connector = "より, " if len(step.premises) == 1 else "を用いて, "
                    prefix = ", ".join(f"[R{number}]" for number in direct_numbers) + connector
                elif specialization_prefix:
                    prefix = specialization_prefix
                    for definition in definitions:
                        definition_index = locate_step(definition)
                        if definition_index is not None and definition_index not in protected_indices:
                            covered_definition_indices.add(representatives[definition_index])
            sentence = case_sentences.get(index, zero_sentences.get(index))
        else:
            # The symbolic circle theorem belongs in Reference; the proof uses
            # its certified integer specialization and must not lose i > 1.
            if (isinstance(statement, TodaPrimaryGroupZeroStatement)
                    and statement.group.sphere_dimension == 1
                    and isinstance(statement.group.group_dimension, ScalarSymbol)):
                continue
            # A cited symbolic diagonal GIVEN is the Reference's general schema.
            # Only its concrete proof specializations belong in the proof body.
            if (step.rule is ProofRule.GIVEN
                    and isinstance(statement, Relation)
                    and isinstance(statement.lhs, TodaPrimaryGroup)
                    and isinstance(statement.lhs.group_dimension, ScalarSymbol)
                    and statement.lhs.group_dimension == statement.lhs.sphere_dimension
                    and any(
                        citation.number in model.step_citation_numbers[index]
                        and any(r"\pi_{n}^{n}" in body for body in citation.statement_bodies)
                        for citation in model.citations
                    )):
                continue
            # R3Z: general higher-eta clauses belong to Reference, not the proof body.
            # Hide one only when a directly dependent certified specialization is
            # retained in this display. The citation and both ProofSteps survive.
            if (step.rule is ProofRule.GIVEN
                    and isinstance(statement, Relation)
                    and model.step_citation_numbers[index]):
                from phase165_r57_r8_eta_specialization import _is_generic_eta_group_relation
                from phase165_r57_r20_general_specialization import specialize_typed_statement
                if (_is_generic_eta_group_relation(statement)
                        and any(
                            derived_index not in suppressed_body_indices
                            and derived_index != index
                            and derived.rule is ProofRule.INFERENCE
                            and isinstance(derived.conclusion, Relation)
                            and any(locate_step(parent) == index
                                    for parent in derived.premises)
                            and specialize_typed_statement(
                                statement, derived.conclusion
                            ) is not None
                            for derived_index in order
                            for derived in (model.steps[derived_index],)
                        )):
                    continue
            # Only verbalize the certified stable-eta normalization already
            # represented by this step's source relation and cited definition.
            transition = (
            None
            if stable_chain_display is not None and index == stable_chain_display.root_index
            else project_stable_eta_notation_transition(model, index)
        )
            if transition is not None:
                lines.extend((transition, ""))
            sentence = concise_delta_sentences.get(index)
            if sentence is None:
                sentence = typed_sentence(step.conclusion, step)
            # -g=g in a verified order-two cyclic target; remove the redundant
            # sign only when its exact typed group structure is already proved.
            from toda_rules import TodaDeltaImageUpToSignStatement
            if isinstance(statement, TodaDeltaImageUpToSignStatement):
                from homotopy_groups import FiniteCyclicGroup
                target_order_two = any(
                    isinstance(candidate.conclusion, Relation)
                    and candidate.conclusion.relation_type is RelationType.EQUALITY
                    and candidate.conclusion.lhs == statement.map.target_group
                    and isinstance(candidate.conclusion.rhs, FiniteCyclicGroup)
                    and candidate.conclusion.rhs.order == 2
                    and candidate.conclusion.rhs.generator == statement.positive_value
                    for candidate in model.steps
                )
                if target_order_two:
                    from toda_proof_narrative_renderer import render_toda_expression_latex
                    lhs = render_toda_expression_latex(statement.element)
                    rhs = render_toda_expression_latex(statement.positive_value)
                    sentence = rf"$\Delta({lhs})={rhs}$."
            if index not in protected_indices:
                from phase174_r3_r6_r3_common_narrative.projection import (
                    project_verified_cyclic_extension_reason,
                )
                extension_reason = project_verified_cyclic_extension_reason(
                    step.conclusion, step,
                )
                if extension_reason is not None:
                    sentence = extension_reason
            cited_equality_start = len(lines)
            if sentence is not None:
                # The certified kernel step already consumes the suppressed
                # exactness equality and a concrete Delta image. Compose only
                # the displayed equality, without re-running a proof rule.
                if (isinstance(statement, SuspensionKernelFreeCyclicStatement)
                        and any(
                            isinstance(parent.conclusion, EHPImageEqualsKernelStatement)
                            and locate_step(parent) in suppressed_body_indices
                            for parent in step.premises
                        )):
                    generator = element_tex(statement.kernel_group.generator)
                    if generator is not None:
                        sentence = (
                            rf"完全性より, $\ker E=\operatorname{{Im}}\Delta="
                            rf"\mathbb{{Z}}\{{{generator}\}}$."
                        )
                if step.rule is ProofRule.INFERENCE:
                    sourced_numbers = project_toda45_specialization_citation_numbers(model, index)
                    if sourced_numbers:
                        prefix = ", ".join(f"[R{number}]" for number in sourced_numbers) + "を "
                    elif specialization_prefix:
                        prefix = specialization_prefix
                    else:
                        source_numbers = project_compact_reason_citation_numbers(model, step, locate_step=locate_step)
                        if source_numbers:
                            prefix = ", ".join(f"[R{number}]" for number in source_numbers) + "より, "
                from homotopy_groups import TodaSuspensionIsomorphismStatement
                if (isinstance(statement, TodaSuspensionIsomorphismStatement)
                        and step.rule is ProofRule.INFERENCE
                        and any(
                            isinstance(parent.conclusion, GeneratorSuspension)
                            and parent.conclusion.map == statement.map
                            for parent in step.premises
                        )):
                    prefix = "これより, " + prefix
                if sentence.endswith("である."):
                    sentence = sentence[:-4] + "."
                elif sentence.endswith("が成り立つ."):
                    sentence = sentence[:-6] + "."
            elif body_line is not None:
                if body_line.role == "given":
                    prefix = prefix or "前提として, "
                elif body_line.role == "root":
                    prefix = f"{tags}を用いて, " if tags else "以上より, "
                elif tags:
                    # Direct reading requires the actual single GIVEN premise.
                    matching_direct_given = (
                        step.rule is ProofRule.INFERENCE
                        and len(step.premises) == 1
                        and step.premises[0].rule is ProofRule.GIVEN
                        and direct_numbers == tuple(body_line.citation_numbers)
                    )
                    prefix = f"{tags}より, " if matching_direct_given else f"{tags}を用いて, "
                else:
                    sources = direct_given_premise_citation_numbers(step, direct_numbers)
                    prefix = (", ".join(f"[R{number}]" for number in sources) + "より, "
                              if sources else "")
        # All completed, retained steps use the same bound projection and
        # emission; the preceding policies supply only sentence candidates.
        if sentence is None:
            projected = (project_bound_step_sentence(
                step, body_line.statement_latex,
            ) if body_line is not None else None)
            fallback = (statement + "." if scoped and isinstance(statement, str)
                        else f"${body_line.statement_latex}$." if body_line is not None else None)
            sentence = projected or fallback
        emission_start = len(lines)
        if sentence is not None:
            # Theorem citations use only the actual direct typed GIVEN premises.
            source_type = (TodaProp44UniversalStatement if isinstance(statement, MapInjective)
                           else TodaProp42GeneralExactnessStatement
                           if isinstance(statement, TodaProp42ExactnessStatement) and not tags else None)
            if source_type is not None and direct_numbers:
                source_numbers = direct_premise_citation_numbers(
                    model, step, locate_step=locate_step, given_type=source_type,
                )
                missing = tuple(n for n in source_numbers if f"[R{n}]" not in prefix + sentence)
                if missing:
                    if source_type is TodaProp42GeneralExactnessStatement and prefix == "以上より, ":
                        prefix = ""
                    prefix = ", ".join(f"[R{n}]" for n in missing) + "より, " + prefix
            reason = project_zero_reason(step) or project_equality_reason(step) or project_generator_order_reason(step)
            if zero_equation_context is not None:
                domain_reason = project_zero_domain_reason(
                    model, index, sentence, prefix, reason, zero_equation_context,
                    protected=unavailable, suppressed=suppressed_body_indices, lines=lines,
                )
                if domain_reason is not None:
                    prefix, reason = "", domain_reason
                sentence = project_zero_equation_sentence(
                    model, index, sentence, prefix, reason, zero_equation_context,
                    protected=unavailable, suppressed=suppressed_body_indices, lines=lines,
                ) or sentence
            if index in composition_transfers:
                _, original, replacement = composition_transfers.pop(index)
                if sentence != original or prefix or reason:
                    raise ValueError("planned composition citation has a different body owner")
                sentence = replacement
            emitted = project_source_bound_sentence(index, prefix + (reason or "") + sentence, source_body)
            lines.extend((emitted, ""))
        if (group_complete and len(lines) == cited_equality_start + 2
                and lines[-1] == ""):
            from phase177_r17r5_duplicate_cited_equality.projection import (
                omit_duplicate_cited_equality,
            )
            if omit_duplicate_cited_equality(
                model, index, lines[cited_equality_start], retained_cited_equalities,
                protected_equalities,
            ):
                del lines[cited_equality_start:]
        record_emission_owner(index, emission_start)
    if composition_transfers:
        raise ValueError("planned composition citation was not emitted")
    if incomplete:
        if model.open_goals:
            lines.extend(("", "## 未解決 Goal", ""))
            for goal, count in project_typed_open_goal_displays(model.open_goals):
                if isinstance(goal, str):
                    shown = goal
                else:
                    latex, fallback = _group_proof_statement_latex(goal)
                    shown = (f"${latex}$" if latex is not None and fallback is None
                             else type(goal).__name__ + "（数式表示未対応）")
                # This is display grouping only. Every original typed pending
                # goal still exists in model.open_goals and in the search state.
                if count > 1:
                    shown += f"（同じ群構造の未解決 Goal {count} 件を表示上集約）"
                lines.append("- " + shown)
        if model.diagnostics:
            lines.extend(("", "## 探索診断", ""))
            for diagnostic in model.diagnostics:
                lines.append("- " + diagnostic)
        if model.abstract_structure is not None:
            from phase173_r4_r15r9_shared_abstract_renderer.projection import (
                render_certified_abstract_model_section,
            )
            lines.extend(("", render_certified_abstract_model_section(model)))
        lines.extend(("", "未解決 Goal は証明済みの結論ではありません。"))
    else:
        if scoped and any(i not in body_by_step and i not in covered_definition_indices
                          and model.steps[i].rule is ProofRule.INFERENCE for i in order):
            lines.extend(("（数式表示未対応の中間推論は詳細な証明記録に保持しています。）", ""))
        lines.append("□")
    if order_summary is not None:
        lines = suppress_exact_duplicate_body_lines(lines, owners=quotient_order_owners)
    if not incomplete:
        from phase178_r17r3_common_renderer.projection import apply_owned_projection, project_typed_finite_quotient_order
        projected = project_typed_finite_quotient_order(
            lines, model, quotient_order_owners,
            protected=protected_indices | protected_equalities, suppressed=suppressed_body_indices,
        )
        lines = apply_owned_projection(lines, projected, quotient_order_owners)
        from phase179_r29_common_direct_sum_renderer.projection import project_owned_cited_direct_sum
        projected = project_owned_cited_direct_sum(lines, model, quotient_order_owners, reference_owners)
        lines = apply_owned_projection(lines, projected, quotient_order_owners, reference_owners)
        from phase179_r18_common_finite_order_renderer.projection import project_owned_finite_order_chains
        projected = project_owned_finite_order_chains(lines, model, quotient_order_owners)
        lines = apply_owned_projection(lines, projected, quotient_order_owners)
        from phase176_r3r56_cited_source_display_isolated.projection import project_owned_cited_bindings
        projected = project_owned_cited_bindings(lines, model, quotient_order_owners)
        lines = apply_owned_projection(lines, projected, quotient_order_owners, same_positions=True)
        # Bind only actual accepted transfer paths, after all preceding owned
        # projections have settled the retained row positions. No text matching.
        if any(stage.transfers for stage in pre_emission_transfer_stages):
            from phase168_r3_3_proof_narrative_model import narrative_graph_context
            from phase183_r5b4d5_pre_emission_ownership import bind_pre_emission_transfer_owners
            transfer_context = narrative_graph_context(model)
            if transfer_context is None:
                raise ValueError("accepted pre-emission transfer lacks identity graph")
            _, transfer_parents, _, _ = transfer_context
            quotient_order_owners = bind_pre_emission_transfer_owners(
                lines, quotient_order_owners, transfer_parents, order,
                tuple(pre_emission_transfer_stages), frozenset(suppressed_body_indices),
            )
        from phase171_r20r13_eta_sentence_layout.projection import (
            format_complete_proof_sentences,
        )
        lines = format_complete_proof_sentences(
            lines, model, cited_bindings_projected=True, source_citations_emitted=True,
            equation_owners=quotient_order_owners, equation_protected=unavailable,
            coset_layouts=coset_layouts,
        )
    return "\n".join(lines).rstrip() + "\n"
