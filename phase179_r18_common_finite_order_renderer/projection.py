"""Render typed finite-order claims and checked reasons without changing proofs.

Formatting a statement does not certify it. The common Model distinguishes
GIVEN, INFERENCE and unresolved goals. Explanatory reasons only consume the
actual parents of an existing replayable inference; no provider is called.
"""
from expression import Expression, HomotopyElement, MapApplication, Suspension
from homotopy_groups import TodaPrimaryGroup, TodaSuspensionMap, TodaHopfInvariantMap
from map_facts import EHP_E_MAP
from phase171_r2j_r4_r5_short_exact_sequence.source import EHPShortExactSequence
from phase171_r2j_r4_r6_middle_cardinality.source import (
    FiniteGroupCardinality, cardinality_from_short_exact,
)
from phase171_r2j_r4_r7_nonzero_nu_order.source import (
    FiniteElementOrder, NonZeroGroupElement, nonzero_cyclic_generator_image,
    nonzero_double_from_equality, order_four_from_nonzero_double,
)
from phase179_r14_cited_short_exact_cardinality_isolated.rule import RULE_NAME as CITED_CARDINALITY
from phase179_r16_cited_short_exact_nonzero_isolated.rule import (
    DOUBLE_RULE, IMAGE_RULE, image_from_equality, valid_image,
)
from proof import ProofRule, ProofStep, apply_inference_match, find_inference_matches_for_rule
from toda_human_readable_renderer import render_toda_expression_latex

CARDINALITY_RULES = (
    'finite middle-group cardinality from short exact sequence', CITED_CARDINALITY,
)
IMAGE_RULES = ('injective map preserves nonzero finite-cyclic generator', IMAGE_RULE)
DOUBLE_RULES = ('typed equality transfers nonzeroness to double', DOUBLE_RULE)
ORDER_RULE = 'finite order-four group and nonzero double imply order-four element'


def finite_group_tex(group):
    """Use the common typed group formatter, not presentation names."""
    from phase168_r3_27_typed_statement_projection import group_tex

    if (type(group) is not TodaPrimaryGroup or type(group.group_dimension) is not int
            or type(group.sphere_dimension) is not int or group.sphere_dimension < 1
            or group.group_dimension < 1):
        return None
    return group_tex(group)


def finite_element_tex(element):
    """Use the common expression formatter; E(x) and Ex share display notation
    for atomic typed generators only. Keep parentheses for composite images.
    """
    if not isinstance(element, Expression):
        return None
    if (type(element) is MapApplication and element.map == EHP_E_MAP
            and type(element.expression) is HomotopyElement):
        element = Suspension(element.expression)
    try:
        return render_toda_expression_latex(element) or None
    except (TypeError, ValueError, AttributeError):
        return None


def short_exact_latex(statement):
    """Render the literal five terms and the two typed maps, not a new claim."""
    if type(statement) is not EHPShortExactSequence:
        return None
    a, b, c = statement.source_group, statement.middle_group, statement.target_group
    left, middle, right = (finite_group_tex(group) for group in (a, b, c))
    if any(value is None for value in (left, middle, right)):
        return None
    if (type(statement.injection) is not TodaSuspensionMap
            or type(statement.projection) is not TodaHopfInvariantMap
            or statement.injection != TodaSuspensionMap(a, b)
            or statement.projection != TodaHopfInvariantMap(b, c)
            or a.sphere_dimension < 2
            or b != TodaPrimaryGroup(a.group_dimension + 1, a.sphere_dimension + 1)
            or c != TodaPrimaryGroup(b.group_dimension, 2 * b.sphere_dimension - 1)):
        return None
    return (rf'0\longrightarrow {left}\xrightarrow{{E}}{middle}'
            rf'\xrightarrow{{H}}{right}\longrightarrow 0')


def finite_statement_latex(statement):
    """One shared formatter for Reference, ProofStep and open-goal displays."""
    if type(statement) is EHPShortExactSequence:
        return short_exact_latex(statement)
    if type(statement) not in (FiniteGroupCardinality, NonZeroGroupElement, FiniteElementOrder):
        return None
    group = finite_group_tex(statement.group)
    if group is None:
        return None
    if type(statement) in (FiniteGroupCardinality, FiniteElementOrder):
        if type(statement.order) is not int or statement.order < 1:
            return None
    if type(statement) is FiniteGroupCardinality:
        return f'|{group}|={statement.order}'
    element = finite_element_tex(statement.element)
    if element is None:
        return None
    if type(statement) is NonZeroGroupElement:
        return rf'{element}\neq0'
    return rf'\operatorname{{ord}}({element})={statement.order}'


def replayable_inference(statement, step):
    """Check that the actual premise tuple replays the named inference.

    This is a local display guard, not a replacement for the Web trust gate.
    """
    if (not isinstance(step, ProofStep) or step.rule is not ProofRule.INFERENCE
            or step.conclusion != statement or step.inference_rule is None
            or not step.premises
            or any(not isinstance(parent, ProofStep) for parent in step.premises)):
        return False
    try:
        return any(
            len(match.premises) == len(step.premises)
            and all(a is b for a, b in zip(match.premises, step.premises))
            and apply_inference_match(match).conclusion == statement
            for match in find_inference_matches_for_rule(step.inference_rule, step.premises)
        )
    except (TypeError, ValueError, AttributeError, IndexError, KeyError):
        return False


def finite_statement_sentence(statement, step):
    """Project known claim types; enrich only from their real checked parents."""
    latex = finite_statement_latex(statement)
    if latex is None:
        return None
    if type(statement) is EHPShortExactSequence:
        return f'${latex}$ は短完全列.'
    plain = f'${latex}$.'
    if not replayable_inference(statement, step):
        return plain
    name = step.inference_rule.name
    parents = tuple(parent.conclusion for parent in step.premises)
    if (type(statement) is FiniteGroupCardinality and name in CARDINALITY_RULES
            and len(parents) == 3 and cardinality_from_short_exact(*parents) == statement):
        left, sequence, right = parents
        if short_exact_latex(sequence) is not None:
            group = finite_group_tex(statement.group)
            return (rf'短完全列より, $|{group}|={left.rhs.order}'
                    rf'\cdot{right.rhs.order}={statement.order}$.')
    if type(statement) is NonZeroGroupElement and len(parents) == 2:
        first, second = parents
        if name in IMAGE_RULES:
            valid = (valid_image(statement, first, second) if name == IMAGE_RULE
                     else nonzero_cyclic_generator_image(first, second, statement.element) == statement)
            if valid:
                return f'生成元は非零であり, 単射性より, ${latex}$.'
        if name in DOUBLE_RULES and type(second) is NonZeroGroupElement:
            valid = (image_from_equality(statement, first) == second
                     if name == DOUBLE_RULE else nonzero_double_from_equality(first, second) == statement)
            if valid:
                lhs = finite_element_tex(statement.element)
                rhs = finite_element_tex(second.element)
                if lhs is not None and rhs is not None:
                    return rf'これより, ${lhs}={rhs}\neq0$.'
    if (type(statement) is FiniteElementOrder and name == ORDER_RULE
            and len(parents) == 2 and order_four_from_nonzero_double(*parents) == statement):
        return (f'元の位数は群の位数を割り, 二倍元が非零なので, ${latex}$.')
    return plain


def legacy_summary_covered_ids(model, order_summary):
    """The old verified summary already covers these exact ancestor objects.

    Only use the legacy summary after its original full-chain checker returned
    a paragraph. Unrelated nodes of the same types must not be hidden.
    """
    if order_summary is None:
        return frozenset()
    root = model.steps[model.root_index]
    structure = root.premises[0] if len(root.premises) == 1 else root
    cardinality, order = structure.premises
    sequence = cardinality.premises[1]
    double = order.premises[1]
    image = double.premises[1]
    return frozenset(id(step) for step in (cardinality, sequence, order, double, image))
