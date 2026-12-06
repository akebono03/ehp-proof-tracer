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
) -> str:
    """Render typed Proof Tree steps; preserve incomplete search state from model."""
    from proof import ProofRule, Relation, RelationType
    from map_facts import EHP_DELTA_MAP, EHP_E_MAP, EHP_H_MAP
    from toda_rules import TodaProp42ExactnessStatement
    from phase165_r14_r14_diagonal_and_prop42 import GeneratorSuspension
    from phase165_r14_r6_generic_iso import GeneratorImage
    from phase165_r12_r20_eta_definition import TodaEtaFamilyGeneralDefinition
    from phase165_r12_r11_prop42_unified import TodaProp42GeneralExactnessStatement
    from phase165_r12_r21_eta_generator_chain import _eta_pair
    from phase168_r3_29_order_projection import project_narrative_order
    from phase168_r3_3_proof_narrative_model import root_ancestor_step_indices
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

    def cited_general_ancestor_numbers(step, given_type):
        """Return only registered citations of typed GIVEN proof ancestors."""
        numbers = []
        visited = set()
        pending = [step]
        while pending:
            ancestor = pending.pop()
            if id(ancestor) in visited:
                continue
            visited.add(id(ancestor))
            if ancestor.rule is ProofRule.GIVEN and isinstance(ancestor.conclusion, given_type):
                for source_index, candidate in enumerate(model.steps):
                    if candidate == ancestor:
                        for number in model.step_citation_numbers[source_index]:
                            if number not in numbers:
                                numbers.append(number)
                        break
            pending.extend(ancestor.premises)
        return tuple(numbers)


    def direct_given_premise_citation_numbers(step):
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
        return tuple(dict.fromkeys(
            number
            for source_index, candidate in enumerate(model.steps)
            if candidate is given_step or (not scoped and candidate == given_step)
            for number in model.step_citation_numbers[source_index]
        ))

    def single_source_ancestor_numbers(step):
        """Cite only a unique verified GIVEN ancestor, not every tree source."""
        sources = set()
        pending = [step]
        seen = set()
        while pending:
            ancestor = pending.pop()
            if id(ancestor) in seen:
                continue
            seen.add(id(ancestor))
            if ancestor.rule is ProofRule.GIVEN:
                for idx, candidate in enumerate(model.steps):
                    if candidate is ancestor or (not scoped and candidate == ancestor):
                        sources.update(model.step_citation_numbers[idx])
                        break
            pending.extend(ancestor.premises)
        return tuple(sorted(sources)) if len(sources) == 1 else ()

    incomplete = not scoped and result.status is not ProofSearchStatus.COMPLETE
    group_complete = not incomplete and not scoped
    legacy = isinstance(result, PartialProofResult)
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
    if not incomplete:
        roots = model.root_indices or (model.root_index,)
        root_scope = frozenset().union(*(root_ancestor_step_indices(
            model.steps, i, allow_equal=legacy,
        ) for i in roots))

    if scoped:
        chains = ()
        from phase168_r3_29_order_projection import project_scoped_step_representatives
        representatives = project_scoped_step_representatives(model)
        # Every original premise precedes its consumer in the existing order.
        # A representative is emitted at its first equivalent occurrence;
        # all original indices and citation associations remain in the model.
        order = tuple(dict.fromkeys(representatives[entry.step_index]
                                    for entry in project_narrative_order(model)
                                    if entry.step_index in root_scope))
        from phase176_r3r55_equality_display_isolated.projection import (
            project_zero_transfer_chains, project_zero_reason,
            project_quantified_zero_chains, project_equality_reason,
        )
        zero_hidden, zero_sentences = project_zero_transfer_chains(model, order, body_by_step)
        quantified_hidden, quantified_sentences = project_quantified_zero_chains(model, order, body_by_step)
        zero_hidden = zero_hidden | quantified_hidden
        zero_sentences.update(quantified_sentences)
        lines = ["使用する結果", ""]
    elif incomplete:
        # A partial Proof Tree may contain pending premises. Display each
        # observed step in its recorded order, without claiming a new proof.
        chains = ()
        order = tuple(range(len(model.steps)))
        target_latex = group_tex(model.target)
        if target_latex is None:
            raise ValueError("unsupported partial target group")
        lines = ["## 証明対象", "", f"${target_latex}$", "", "## 使用する結果", ""]
    else:
        chains = tuple(
            chain for chain in project_exactness_chains(model)
            if all(index in root_scope for index in chain.step_indices)
        )
        suppressed_exactness = {index for chain in chains for index in chain.step_indices}
        order = tuple(
            entry.step_index
            for entry in project_narrative_order(model, suppressed_exactness)
            if entry.step_index in root_scope
        )
        lines = ["使用する結果", ""]

    from phase172_r5_prior_reference_display.projection import (
        display_prior_reference_locator,
    )
    for citation in model.citations:
        locator = citation.reference.locator or citation.reference.label
        if scoped and locator == "LABEL lem:double-coset":
            locator = "Lemma 1.1"
        if group_complete:
            displayed = display_prior_reference_locator(citation, model)
            if displayed is not None:
                locator = displayed
            from phase174_r3_r6_r3_common_narrative.projection import (
                display_cited_nu_family_locator,
            )
            family_locator = display_cited_nu_family_locator(citation, model)
            if family_locator is not None:
                locator = family_locator
        lines.append(f"**[R{citation.number}] {locator}.**")
        lines.append("")
        for sentence in citation.statement_bodies:
            lines.extend((sentence, ""))
        if scoped and not citation.statement_bodies:
            lines.extend(("（引用内容の数式表示は未対応。詳細な証明記録を参照。）", ""))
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
                + cited_general_ancestor_numbers(
                    model.steps[step_index], TodaProp42GeneralExactnessStatement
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
    suppressed_body_indices = set()
    if group_complete:
        from expression import IteratedSuspension
        from homotopy_groups import FiniteCyclicGroup, TodaDeltaMap, TodaSuspensionMap
        from phase165_r12_r12_ehp_consequences import EHPImageEqualsKernelStatement
        from phase165_r12_r13_kernel_image import SuspensionKernelFreeCyclicStatement
        from toda_rules import TodaDeltaImageFreeCyclicStatement

        def unique_step_index(premise):
            matches = [i for i, candidate in enumerate(model.steps) if candidate is premise]
            if len(matches) == 1:
                return matches[0]
            if matches:
                return None
            matches = [i for i, candidate in enumerate(model.steps) if candidate == premise]
            return matches[0] if len(matches) == 1 else None

        def only_consumed_by(candidate, consumer):
            return sum(
                any(parent is candidate or parent == candidate for parent in step.premises)
                for step in model.steps
            ) == 1 and any(
                parent is candidate or parent == candidate for parent in consumer.premises
            )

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
                    earlier_index = unique_step_index(equality_step)
                    if (earlier_index is not None
                            and earlier_index in order
                            and earlier_index != model.root_index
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
                    earlier_index = unique_step_index(transported_step)
                    if (earlier_index is not None
                            and earlier_index in order
                            and earlier_index != model.root_index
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
                    or not cited_general_ancestor_numbers(
                        image_step, TodaEtaFamilyGeneralDefinition
                    )
                    or not all(isinstance(parent.conclusion, GeneratorSuspension)
                               for parent in image_step.premises)):
                continue
            for parent in image_step.premises:
                parent_index = unique_step_index(parent)
                if (parent_index is not None and parent_index in order
                        and parent_index != model.root_index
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
    if group_complete:
        protected_equalities = set()
        if order_summary is not None:
            protected_equalities.update(order)
        if direct_sum_display is not None:
            protected_equalities.add(direct_sum_display.root_index)
        if stable_chain_display is not None:
            protected_equalities.add(stable_chain_display.root_index)
        if hopf_display is not None:
            protected_equalities.update((hopf_display.formula_index, hopf_display.image_index))
        from phase176_r3r55_equality_display_isolated.projection import (
            project_redundant_equalities,
        )
        suppressed_body_indices.update(project_redundant_equalities(
            model, order, suppressed_body_indices, protected_equalities,
        ))
    concise_delta_sentences = {}
    prop25_chain_sentences = {}
    retained_cited_equalities = {}
    if group_complete:
        from phase177_r17r1_finite_delta_reason_display.projection import project_concise_delta_display
        hidden, concise_delta_sentences = project_concise_delta_display(
            model, order, suppressed_body_indices,
        )
        suppressed_body_indices.update(hidden)
        from phase177_r17r4r1_prop25_suspension_elision.projection import (
            project_prop25_suspension_elision,
        )
        suppressed_body_indices.update(project_prop25_suspension_elision(
            model, order, suppressed_body_indices, protected_equalities,
        ))
        from phase177_r17r4r2_prop25_equality_chain.projection import (
            project_prop25_equality_chain,
        )
        hidden, prop25_chain_sentences = project_prop25_equality_chain(
            model, order, suppressed_body_indices, protected_equalities,
        )
        suppressed_body_indices.update(hidden)
    for index in order:
        if order_summary is not None and index == model.root_index:
            lines.extend((order_summary, ""))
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
        if index in prop25_chain_sentences:
            lines.extend((prop25_chain_sentences[index], ""))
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
            lines.extend((f"{source_tags}より, ${latex}$.", ""))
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
        if incomplete or scoped:
            body_line = body_by_step.get(index)
            if scoped and (step.rule is ProofRule.HYPOTHESIS or index in zero_hidden):
                # The declared hypotheses are displayed by the query view.
                continue
            # R18R1: prefer the checked finite-order sentence for accepted
            # steps. Other statements retain the existing display priority.
            finite_sentence = None if scoped else finite_statement_sentence(statement, step)
            if isinstance(statement, str):
                statement_text = statement
            elif finite_sentence is not None:
                statement_text = finite_sentence
            elif body_line is not None:
                statement_text = f"${body_line.statement_latex}$"
            elif scoped:
                # Unrenderable intermediate nodes stay in the verified trace.
                # Never strip a condition/binder to obtain a display string.
                continue
            else:
                sentence = typed_sentence(statement, step)
                if sentence is not None:
                    statement_text = sentence
                else:
                    # Keep every verified ProofStep and its provenance in the
                    # unified Model, but never expose internal Python type names
                    # as a mathematical proof sentence. Unsupported statements
                    # remain part of the proof tree and of cited References.
                    latex, fallback = _group_proof_statement_latex(statement)
                    if latex is None or fallback is not None:
                        continue
                    statement_text = f"${latex}$"
            role = "与件" if step.rule is ProofRule.GIVEN else "推論"
            numbers = model.step_citation_numbers[index]
            tags = ", ".join(f"[R{number}]" for number in numbers)
            if tags:
                source_prefix = f"{tags}より, " if step.rule is ProofRule.GIVEN else f"{tags}を用いて, "
            else:
                source_prefix = ""
            if scoped:
                from phase169_r3k_narrative_projection import (
                    direct_premise_citation_numbers, project_exactness_sentence,
                    project_proven_map_property, project_specialization_citation_numbers,
                    project_generator_order_reason,
                )
                if not tags:
                    sources = direct_premise_citation_numbers(model, step)
                    specialization = () if sources else project_specialization_citation_numbers(
                        model, step, zero_hidden if index in zero_sentences else frozenset(),
                    )
                    if specialization:
                        connector = "の定義と既に示した零等式より, " if index in zero_sentences else "より, "
                        source_prefix = ", ".join(f"[R{number}]" for number in specialization) + connector
                    if sources:
                        connector = "より, " if len(step.premises) == 1 else "を用いて, "
                        source_prefix = ", ".join(f"[R{number}]" for number in sources) + connector
                projected = None
                if body_line is not None:
                    projected = project_exactness_sentence(step, body_line.statement_latex)
                    if projected is None:
                        projected = project_proven_map_property(
                            step, body_line.statement_latex, typed_arrow=True,
                        )
                sentence = zero_sentences.get(index, projected if projected is not None
                                              else statement_text + ".")
                reason = (project_zero_reason(step) or project_equality_reason(step)
                          or project_generator_order_reason(step) or "")
                lines.extend((source_prefix + reason + sentence, ""))
            else:
                lines.append(f"- {role}: {source_prefix}{statement_text}")
            continue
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
                        and any(parent is step or parent == step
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
        body_line = body_by_step.get(index)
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
        if index != model.root_index:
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
                        and unique_step_index(parent) in suppressed_body_indices
                        for parent in step.premises
                    )):
                generator = element_tex(statement.kernel_group.generator)
                if generator is not None:
                    sentence = (
                        rf"完全性より, $\ker E=\operatorname{{Im}}\Delta="
                        rf"\mathbb{{Z}}\{{{generator}\}}$."
                    )
            numbers = model.step_citation_numbers[index]
            tags = ", ".join(f"[R{number}]" for number in numbers)
            if tags and step.rule is ProofRule.GIVEN:
                sentence = f"{tags}より, " + sentence
            elif step.rule is ProofRule.INFERENCE:
                sourced_numbers = project_toda45_specialization_citation_numbers(
                    model, index
                )
                if sourced_numbers:
                    source_tags = ", ".join(
                        f"[R{number}]" for number in sourced_numbers
                    )
                    sentence = f"{source_tags}を " + sentence
                else:
                    eta_numbers = (
                        cited_general_ancestor_numbers(step, TodaEtaFamilyGeneralDefinition)
                        if ((isinstance(statement, GeneratorSuspension)
                             and _eta_pair(statement) is not None)
                            or (isinstance(statement, GeneratorImage)
                                and isinstance(statement.map, TodaSuspensionMap)
                                and element_tex(statement.source_generator) is not None
                                and element_tex(statement.target_generator) is not None))
                        else ()
                    )
                    if eta_numbers:
                        source_tags = ", ".join(
                            f"[R{number}]" for number in eta_numbers
                        )
                        sentence = f"{source_tags}より, " + sentence
                    elif not sourced_numbers:
                        unique_source = single_source_ancestor_numbers(step)
                        if unique_source:
                            source_tags = ", ".join(
                                f"[R{number}]" for number in unique_source
                            )
                            sentence = f"{source_tags}より, " + sentence
            from homotopy_groups import TodaSuspensionIsomorphismStatement
            if (isinstance(statement, TodaSuspensionIsomorphismStatement)
                    and step.rule is ProofRule.INFERENCE
                    and any(
                        isinstance(parent.conclusion, GeneratorSuspension)
                        and parent.conclusion.map == statement.map
                        for parent in step.premises
                    )):
                sentence = "これより, " + sentence
            # Cite the actual Proposition 4.4 GIVEN ancestor of a
            # proved injective map; no rule-name or locator guessing.
            from phase165_r14_r6_generic_iso import MapInjective
            from phase165_r52_r27_r5_literature import TodaProp44UniversalStatement
            if step.rule is ProofRule.INFERENCE and isinstance(statement, MapInjective):
                prop44_numbers = cited_general_ancestor_numbers(
                    step, TodaProp44UniversalStatement
                )
                if prop44_numbers:
                    prop44_tags = ", ".join(f"[R{number}]" for number in prop44_numbers)
                    if prop44_tags not in sentence:
                        sentence = f"{prop44_tags}より, " + sentence
            if sentence.endswith("である."):
                sentence = sentence[:-4] + "."
            elif sentence.endswith("が成り立つ."):
                sentence = sentence[:-6] + "."
            lines.extend((sentence, ""))
        elif body_line is not None:
            tags = ", ".join(f"[R{number}]" for number in body_line.citation_numbers)
            if body_line.role == "given":
                prefix = f"{tags}より, " if tags else "前提として, "
            elif body_line.role == "root":
                prefix = f"{tags}を用いて, " if tags else "以上より, "
            else:
                if tags:
                    # Treat a cited inference as a direct reading only when
                    # its actual GIVEN premise owns the very same citation.
                    matching_direct_given = (
                        step.rule is ProofRule.INFERENCE
                        and len(step.premises) == 1
                        and step.premises[0].rule is ProofRule.GIVEN
                        and any(
                            (candidate is step.premises[0] or candidate == step.premises[0])
                            and tuple(model.step_citation_numbers[source_index])
                                == tuple(body_line.citation_numbers)
                            for source_index, candidate in enumerate(model.steps)
                        )
                    )
                    if matching_direct_given:
                        prefix = f"{tags}より, "
                    else:
                        prefix = f"{tags}を用いて, "
                else:
                    sources = direct_given_premise_citation_numbers(step)
                    prefix = (
                        ", ".join(f"[R{number}]" for number in sources) + "より, "
                        if sources else ""
                    )
            statement_latex = body_line.statement_latex
            if isinstance(step.conclusion, TodaProp42ExactnessStatement):
                # An individual certified EHP window is sourced by the
                # actual universal Proposition 4.2 GIVEN proof ancestor.
                if not tags:
                    source_numbers = cited_general_ancestor_numbers(
                        step, TodaProp42GeneralExactnessStatement
                    )
                    if source_numbers:
                        prefix = ", ".join(
                            f"[R{number}]" for number in source_numbers
                        ) + "より, "
                from phase169_r3k_narrative_projection import project_exactness_sentence
                projected = project_exactness_sentence(step, statement_latex)
                if projected is None:
                    statement_latex = statement_latex.replace(r" \text{ is exact}", "")
                    projected = f"${statement_latex}$ は完全."
                lines.append(prefix + projected)
            else:
                from phase169_r3k_narrative_projection import project_proven_map_property
                projected = project_proven_map_property(step, statement_latex)
                lines.append(f"{prefix}{projected}" if projected is not None
                             else f"{prefix}${statement_latex}$.")
            lines.append("")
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
        if scoped and any(i not in body_by_step and model.steps[i].rule is ProofRule.INFERENCE
                          for i in order):
            lines.extend(("（数式表示未対応の中間推論は詳細な証明記録に保持しています。）", ""))
        lines.append("□")
    if order_summary is not None:
        lines = suppress_exact_duplicate_body_lines(lines)
    if group_complete:
        from phase171_r20r13_eta_sentence_layout.projection import (
            format_complete_proof_sentences,
        )
        lines = format_complete_proof_sentences(lines, model)
        from phase177_r17r6r1_suspension_composition_display.projection import (
            project_suspension_composition_display,
        )
        lines, _ = project_suspension_composition_display(lines, model, protected_equalities)
        from phase178_r17r3_common_renderer.projection import (
            project_composite_suspension_lines, project_finite_quotient_order,
            project_typed_suspension_iso_lines,
        )
        lines = project_composite_suspension_lines(lines, model, protected_equalities)
        lines = project_typed_suspension_iso_lines(lines, model, protected_equalities)
        lines = project_finite_quotient_order(lines, model, protected_equalities)
        from phase178_r12r1_suspension_composition_display.projection import (
            project_zero_suspension_composition,
        )
        before_zero_composition = list(lines)
        lines = project_zero_suspension_composition(lines, model, protected_equalities)
        from phase178_r12r2_zero_composition_elision.projection import project_zero_composition_elision
        lines, _ = project_zero_composition_elision(before_zero_composition, lines, model, protected_equalities)
        from phase179_r6r1_common_renderer_refinement.projection import project_zero_reason_lines
        lines = project_zero_reason_lines(lines, model, protected_equalities)
        from phase179_r18r2_concise_nonzero_renderer.projection import (
            project_concise_nonzero_chain,
        )
        lines = project_concise_nonzero_chain(lines, model)
        from phase179_r25_concise_full_order_renderer.projection import (
            project_concise_full_order_chain,
        )
        lines = project_concise_full_order_chain(lines, model)
        from phase179_r29_common_direct_sum_renderer.projection import (
            project_cited_direct_sum,
        )
        lines = project_cited_direct_sum(lines, model)
    return "\n".join(lines).rstrip() + "\n"
