"""Present certified cardinality and generator order; never create proof facts.

The projection checks the existing canonical ProofStep ancestry and delegates
mathematical consistency to the inference constructors already in production.
It does not load a saved proof, source assertion or database result.
"""
from __future__ import annotations

from expression import Multiple
from homotopy_groups import FiniteCyclicGroup, TodaPrimaryGroup
from phase165_r12_r2_quotient_rules import CyclicStructureStatement
from phase168_r2_8_3_generator_identity.identity import same_registered_group_presentation
from phase168_r3_27_typed_statement_projection import group_tex
from phase168_r3_3_proof_narrative_model import root_ancestor_step_indices
from phase171_r2j_r4_r6_middle_cardinality.source import (
    FiniteGroupCardinality, cardinality_from_short_exact,
)
from phase171_r2j_r4_r7_nonzero_nu_order.source import (
    FiniteElementOrder, NonZeroGroupElement, nonzero_double_from_equality,
    nonzero_cyclic_generator_image, order_four_from_nonzero_double,
)
from phase171_r2j_r4_r8_cyclic_structure.source import cyclic_group_from_generator_order
from proof import ProofRule, Relation, RelationType
from toda_human_readable_renderer import render_toda_expression_latex


def _verified_order_four_summary_parts(model):
    """Describe an order-four proof only when its complete certified chain exists.

    Every required fact must already occur as an INFERENCE in the actual root
    ancestry. In particular, a displayed double relation alone is insufficient.
    """
    index = getattr(model, "root_index", None)
    steps = getattr(model, "steps", None)
    if (type(index) is not int or not isinstance(steps, tuple)
            or not 0 <= index < len(steps)):
        return None
    root = steps[index]
    claim = root.conclusion
    if (root.rule is not ProofRule.INFERENCE
            or not isinstance(claim, Relation)
            or claim.relation_type is not RelationType.EQUALITY
            or not isinstance(claim.lhs, TodaPrimaryGroup)
            or not isinstance(claim.rhs, FiniteCyclicGroup)
            or type(claim.rhs.order) is not int or claim.rhs.order != 4):
        return None
    structure_step = None
    if len(root.premises) == 2:
        cardinality_step, order_step = root.premises
    elif len(root.premises) == 1:
        # The canonical First Successful path may prove CyclicStructureStatement
        # before projecting the final typed Relation. Both routes are checked.
        structure_step = root.premises[0]
        structure = structure_step.conclusion
        if (structure_step.rule is not ProofRule.INFERENCE
                or not isinstance(structure, CyclicStructureStatement)
                or structure.group != claim.lhs
                or structure.order != claim.rhs.order
                or len(structure_step.premises) != 2):
            return None
        cardinality_step, order_step = structure_step.premises
        if (structure.generator != order_step.conclusion.element
                and not same_registered_group_presentation(
                    FiniteCyclicGroup(4, structure.generator),
                    FiniteCyclicGroup(4, order_step.conclusion.element),
                )):
            return None
    else:
        return None
    cardinality, order = cardinality_step.conclusion, order_step.conclusion
    if (cardinality_step.rule is not ProofRule.INFERENCE
            or order_step.rule is not ProofRule.INFERENCE
            or not isinstance(cardinality, FiniteGroupCardinality)
            or not isinstance(order, FiniteElementOrder)
            or cyclic_group_from_generator_order(
                cardinality, order, requested=claim,
            ) != claim):
        return None
    if len(cardinality_step.premises) != 3 or len(order_step.premises) != 2:
        return None
    left_step, sequence_step, right_step = cardinality_step.premises
    left, sequence, right = (
        left_step.conclusion, sequence_step.conclusion, right_step.conclusion
    )
    if (sequence_step.rule is not ProofRule.INFERENCE
            or cardinality_from_short_exact(left, sequence, right) != cardinality
            or not isinstance(left, Relation) or not isinstance(right, Relation)
            or not isinstance(left.rhs, FiniteCyclicGroup)
            or not isinstance(right.rhs, FiniteCyclicGroup)
            or len(order_step.premises) != 2
            or order_step.premises[0] is not cardinality_step):
        return None
    double_step = order_step.premises[1]
    double = double_step.conclusion
    if (double_step.rule is not ProofRule.INFERENCE
            or not isinstance(double, NonZeroGroupElement)
            or order_four_from_nonzero_double(cardinality, double) != order
            or len(double_step.premises) != 2):
        return None
    equation_step, image_step = double_step.premises
    equation, image_nonzero = equation_step.conclusion, image_step.conclusion
    if (equation_step.rule is not ProofRule.INFERENCE
            or image_step.rule is not ProofRule.INFERENCE
            or not isinstance(image_nonzero, NonZeroGroupElement)
            or nonzero_double_from_equality(equation, image_nonzero) != double
            or len(image_step.premises) != 2):
        return None
    source_step, injective_step = image_step.premises
    if (injective_step.rule is not ProofRule.INFERENCE
            or nonzero_cyclic_generator_image(
                source_step.conclusion, injective_step.conclusion,
                image_nonzero.element,
            ) != image_nonzero
            or not isinstance(double.element, Multiple)
            or double.element.coefficient != 2):
        return None
    # No extra premise may be manufactured by a renderer.  These steps must
    # already be in the supplied, root-scoped narrative model.
    try:
        scope = root_ancestor_step_indices(steps, index)
    except ValueError:
        return None
    ancestors = tuple(steps[position] for position in scope)
    required = (root, cardinality_step, order_step,
                left_step, sequence_step, right_step, double_step,
                equation_step, image_step, source_step, injective_step)
    if structure_step is not None:
        required += (structure_step,)
    if any(not any(step is node or step == node for node in ancestors)
           for step in required):
        return None
    middle_tex = group_tex(claim.lhs)
    source_tex = group_tex(sequence.source_group)
    target_tex = group_tex(sequence.target_group)
    element = render_toda_expression_latex(order.element)
    double_lhs = render_toda_expression_latex(equation.lhs)
    double_rhs = render_toda_expression_latex(equation.rhs)
    if any(value is None for value in (middle_tex, source_tex, target_tex, element)):
        return None
    if not double_lhs or not double_rhs:
        return None
    left_size, right_size = left.rhs.order, right.rhs.order
    return (
        (rf"$0\longrightarrow {source_tex}\xrightarrow{{E}}{middle_tex}"
         rf"\xrightarrow{{H}}{target_tex}\longrightarrow 0$ は短完全列.", (sequence_step,)),
        (rf"$|{middle_tex}|={left_size}\cdot{right_size}=4$.", (cardinality_step,)),
        (rf"単射性により, ${double_lhs}={double_rhs}\neq0$.", (image_step, double_step)),
        (rf"よって $\operatorname{{ord}}({element})=4$.", (order_step,)),
    )


def verified_order_four_summary(model) -> str | None:
    """Keep the original text-only presentation of the certified order proof."""
    parts = _verified_order_four_summary_parts(model)
    return None if parts is None else " ".join(text for text, _ in parts)


def verified_order_four_summary_partition(model):
    """Return the four certified sentences and their exact recorded step keys.

    The text and its members originate in the same verified summary, rather
    than from an independent text match. Ownership requires the stronger
    identity-based completed graph and replay of every represented inference.
    """
    from phase168_r3_3_proof_narrative_model import narrative_graph_context
    from phase179_r18_common_finite_order_renderer.projection import (
        legacy_summary_covered_ids, replayable_inference,
    )

    try:
        context = narrative_graph_context(model)
        if context is None or type(model.root_index) is not int:
            return None
        scope, _, _, locate = context
        parts = _verified_order_four_summary_parts(model)
        if parts is None:
            return None
        result = []
        seen = set()
        for text, steps in parts:
            indices = []
            for step in steps:
                index = locate(step)
                if (type(index) is not int or index not in scope or index in seen
                        or model.steps[index] is not step
                        or step.rule is not ProofRule.INFERENCE
                        or model.step_citation_numbers[index]
                        or any(index in cite.step_indices for cite in model.citations)
                        or not replayable_inference(step.conclusion, step)):
                    return None
                seen.add(index)
                indices.append(index)
            result.append((text, tuple(indices)))
        summary = " ".join(text for text, _ in result)
        if (len(result) != 4 or len(seen) != 5
                or frozenset(id(model.steps[i]) for i in seen)
                != legacy_summary_covered_ids(model, summary)):
            return None
        return tuple(result)
    except (TypeError, ValueError, AttributeError, IndexError, KeyError):
        return None


def suppress_exact_duplicate_body_lines(lines: list[str], *, owners=None) -> list[str]:
    """Drop repeated body formulas and update retained row owners, if supplied.

    References and distinct citations are unchanged. A removed occurrence
    loses its owner; ownership is never transferred to an equal-valued row.
    The supplied dictionary is updated only after computing the entire result.
    """
    if not isinstance(lines, list) or not all(isinstance(line, str) for line in lines):
        raise TypeError("lines must be a list of strings")
    if owners is not None and not isinstance(owners, dict):
        raise TypeError("owners must be a dictionary")
    from phase178_r17r3_common_renderer.projection import ProjectionRows

    output = ProjectionRows(lines)
    seen = set()
    removed = []
    in_body = False
    for pos, line in enumerate(lines):
        if line in ("証明", "## 証明"):
            in_body = True
        if in_body and "$" in line and "=" in line:
            if line in seen:
                removed.append(pos)
            seen.add(line)
    for pos in reversed(removed):
        output.replace(pos, pos+1, [], [])
    return list(output) if owners is None else output.synchronize(lines, owners)


def _plan_redundant_cyclic_conclusion(lines, model, *, owners=None):
    """Keep the final cyclic relation after its already certified order summary.

    Only the uncited, exclusively root-consumed typed structure is eligible.
    The summary, final relation, source blocks and proof objects remain intact.
    """
    from phase171_r2j_r4_r9_r9_public_cyclic_structure.source import (
        finite_cyclic_structure_from_full_order_rule,
    )
    from phase171_r20r13_eta_sentence_layout.projection import _split_outside_math_at_period
    from phase183_r5b4d5_post_split_suppression import (
        CYCLIC_REASON, PostSplitSuppressionPlan, direct_owner_position,
    )
    from phase178_r17r3_common_renderer.projection import graph_context
    from phase179_r18_common_finite_order_renderer.projection import replayable_inference
    from proof import apply_inference_match, find_inference_matches_for_rule
    from web_group_proof_common import _group_proof_statement_latex

    if lines.count('□') != 1 or any(line.strip() for line in lines[lines.index('□') + 1:]):
        return ()
    context = graph_context(lines, model, with_dependencies=True)
    if context is None:
        return ()
    scope, parents, boundary, consumers, _, _ = context
    steps, numbers = model.steps, model.step_citation_numbers
    root_index = model.root_index
    root = steps[root_index]
    if len(parents[root_index]) != 1 or numbers[root_index]:
        return ()
    index, = parents[root_index]
    step = steps[index]
    claim, structure = root.conclusion, step.conclusion
    if (index not in scope or numbers[index]
            or root.rule is not ProofRule.INFERENCE or step.rule is not ProofRule.INFERENCE
            or root.inference_rule is None or step.inference_rule is None
            or root.inference_rule.literature_reference is not None
            or step.inference_rule.literature_reference is not None
            or type(claim) is not Relation or claim.relation_type is not RelationType.EQUALITY
            or type(claim.lhs) is not TodaPrimaryGroup or type(claim.rhs) is not FiniteCyclicGroup
            or type(structure) is not CyclicStructureStatement
            or structure.group != claim.lhs or structure.order != claim.rhs.order
            or len(parents[index]) != 2
            or consumers[index] != {root_index}
            or any(index in c.step_indices or root_index in c.step_indices for c in model.citations)):
        return ()
    card, order = step.premises
    if (type(card.conclusion) is not FiniteGroupCardinality
            or type(order.conclusion) is not FiniteElementOrder
            or card.rule is not ProofRule.INFERENCE or order.rule is not ProofRule.INFERENCE):
        return ()
    try:
        canonical = finite_cyclic_structure_from_full_order_rule(structure)
        if (step.inference_rule.name != canonical.name
                or cyclic_group_from_generator_order(card.conclusion, order.conclusion, requested=claim) != claim
                or not all(replayable_inference(s.conclusion, s) for s in (step, root, card, order))
                or not any(len(m.premises) == len(step.premises)
                           and all(a is b for a, b in zip(m.premises, step.premises))
                           and apply_inference_match(m).conclusion == structure
                           for m in find_inference_matches_for_rule(canonical, step.premises))):
            return ()
        summary = verified_order_four_summary(model)
        intermediate, problem = _group_proof_statement_latex(structure)
        final, final_problem = _group_proof_statement_latex(claim)
    except (TypeError, ValueError, AttributeError, IndexError, KeyError):
        return ()
    if not summary or not intermediate or problem is not None or final_problem is not None or intermediate != final:
        return ()
    # The checked legacy summary is displayed directly before the root. Its
    # exact sentences (not a loose formula match) establish the output order.
    earlier = '$' + intermediate + '$.'
    last = '以上より, $' + final + '$.'
    expected = [earlier, *_split_outside_math_at_period(summary), last, '□']
    rows = [(p, line) for p, line in enumerate(lines) if boundary < p and line.strip()]
    if (len(rows) < len(expected) or [line for _, line in rows[-len(expected):]] != expected
            or sum(line == earlier for _, line in rows) != 1
            or sum(line == last for _, line in rows) != 1):
        return ()
    pos = rows[-len(expected)][0]
    # Check that no other typed structure or group relation could own the
    # intermediate sentence. The root itself is represented by the last line.
    for j in scope - {index, root_index}:
        value = steps[j].conclusion
        if isinstance(value, CyclicStructureStatement) or (isinstance(value, Relation)
                and isinstance(value.lhs, TodaPrimaryGroup) and isinstance(value.rhs, FiniteCyclicGroup)):
            latex, fallback = _group_proof_statement_latex(value)
            if fallback is None and latex == intermediate:
                return ()
    root_pos = rows[-2][0]
    if owners is not None:
        from phase178_r17r3_common_renderer.projection import group_emission_owners

        if (direct_owner_position(lines, owners, index) != pos
                or direct_owner_position(lines, owners, root_index) != root_pos):
            return None
        # Verify the exact step partition of all four summary rows, not only
        # their displayed text. A same-text row cannot grant a new owner.
        try:
            groups = group_emission_owners(owners, lines)
            parts = verified_order_four_summary_partition(model)
            if parts is None or len(parts) != 4:
                return None
            summary_positions = [p for p, _ in rows[-6:-2]]
            if any(groups.get(p) != (text, members)
                   for p, (text, members) in zip(summary_positions, parts)):
                return None
        except (TypeError, ValueError, IndexError, KeyError, AttributeError):
            return None
    return (PostSplitSuppressionPlan(index, root_index, pos, root_pos, CYCLIC_REASON),)

def project_redundant_cyclic_conclusion(lines: list[str], model) -> list[str]:
    """Historical text-only API; preserve the existing typed selection."""
    from phase178_r12r2_zero_composition_elision.projection import remove_owned_paragraphs

    plans = _plan_redundant_cyclic_conclusion(lines, model)
    if not plans:
        return lines
    return remove_owned_paragraphs(lines, lines.index('証明'),
                                   [plan.input_position for plan in plans])


def project_owned_redundant_cyclic_conclusion(lines, model, owners):
    """Suppress the repeated cyclic claim only with its exact root and summary."""
    from phase183_r5b4d5_post_split_suppression import apply_owned_post_split_suppression

    if not isinstance(owners, dict) or not owners:
        return None
    try:
        plans = _plan_redundant_cyclic_conclusion(lines, model, owners=owners)
    except (TypeError, ValueError, IndexError, KeyError, AttributeError):
        return None
    if plans is None:
        return None
    return apply_owned_post_split_suppression(lines, model, owners, plans)
