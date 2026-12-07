"""Concise presentation of a proved integer-multiple suspension equality chain."""
from expression import Multiple, Suspension
from phase165_r52_partial_proof import ProofSearchStatus
from phase165_r14_r6_generic_iso import GeneratorImage
from phase168_r3_3_proof_narrative_model import narrative_graph_context, root_ancestor_step_indices
from phase168_r3_27_typed_statement_projection import typed_sentence
from phase169_r10d2_general_family_definition.family_citation import (
    CitedStableFamilyDefinition, StableFamilyMemberDefinition,
)
from phase174_r3_r5_finite_cyclic_extension.rule import finite_index_two_cyclic_conclusion
from phase176_r3r55_equality_display_isolated.projection import is_transitivity
from phase177_r5_general_suspension_equality_isolated.rule import IMAGE_RULE, suspension_image_input
from phase179_r18_common_finite_order_renderer.projection import replayable_inference
from proof import ProofRule, Relation, RelationType
from web_group_proof_common import _group_proof_statement_latex


def equation(step):
    value = step.conclusion
    if type(value) is not Relation or value.relation_type is not RelationType.EQUALITY:
        return None
    latex, fallback = _group_proof_statement_latex(value)
    if fallback is not None or not latex or latex.count('=') != 1:
        return None
    return latex


def branch(step):
    """Return the actual ancestry by identity, rejecting circular edges."""
    seen, active, result = set(), set(), []

    def visit(node):
        key = id(node)
        if key in active:
            return False
        if key in seen:
            return True
        active.add(key)
        if not all(visit(parent) for parent in node.premises):
            return False
        active.remove(key)
        seen.add(key)
        result.append(node)
        return True

    return tuple(result) if visit(step) else ()


def source_number(model, node):
    found = [i for i, s in enumerate(model.steps) if s is node]
    if len(found) != 1 or node.rule is not ProofRule.GIVEN or node.premises:
        return None
    i = found[0]
    numbers = model.step_citation_numbers[i]
    if len(numbers) != 1:
        return None
    number = numbers[0]
    owners = [c for c in model.citations if c.number == number and i in c.step_indices]
    return number if len(owners) == 1 else None


def chain_inputs(model, cyclic, scope):
    """Match the typed chain without consulting any rendered equation."""
    if (cyclic.inference_rule is None
            or cyclic.inference_rule.name != 'finite cyclic extension by an index-two injective image'
            or len(cyclic.premises) != 3
            or not replayable_inference(cyclic.conclusion, cyclic)
            or finite_index_two_cyclic_conclusion(*(p.conclusion for p in cyclic.premises)) != cyclic.conclusion):
        return None
    named = cyclic.premises[2]
    if (named.inference_rule is None or named.inference_rule.name != 'equality transitivity'
            or len(named.premises) != 2):
        return None
    alias, literal = named.premises
    a, b, c = named.conclusion, alias.conclusion, literal.conclusion
    if (not is_transitivity(a, b, c)
            or type(a.lhs) is not Multiple or type(c.lhs) is not Multiple
            or type(a.lhs.coefficient) is not int or a.lhs.coefficient != c.lhs.coefficient
            or type(c.lhs.expression) is not Suspension):
        return None
    context = narrative_graph_context(model)
    if context is None:
        return None
    _, _, consumers, locate = context
    nodes = branch(named)
    indices = {locate(node) for node in nodes}
    consumer = locate(cyclic)
    if (not nodes or None in indices or not indices <= scope or consumer is None
            or any(consumers[i] - indices - {consumer} for i in indices)):
        return None
    given = [s for s in nodes if s.rule is ProofRule.GIVEN]
    family = [s for s in given if type(s.conclusion) is CitedStableFamilyDefinition]
    if len(given) != 2 or len(family) != 1 or not any(s is literal for s in given):
        return None
    family = family[0]
    numbers = (source_number(model, literal), source_number(model, family))
    if None in numbers or len(set(numbers)) != 2:
        return None
    allowed_rules = {'equality transitivity', 'equality symmetry', 'equality preserved under multiple',
                     IMAGE_RULE, 'specialize cited stable-family definition',
                     'consecutive cited stable-family instances imply generator image'}
    for s in nodes:
        if s.rule is ProofRule.GIVEN:
            continue
        if (s.inference_rule is None or s.inference_rule.name not in allowed_rules
                or not replayable_inference(s.conclusion, s)):
            return None
    images = [s for s in nodes if type(s.conclusion) is GeneratorImage]
    multiples = [s for s in nodes if s.inference_rule is not None
                 and s.inference_rule.name == 'equality preserved under multiple']
    equalities = [s for s in nodes if s.inference_rule is not None and s.inference_rule.name == IMAGE_RULE]
    if len(images) != 1 or len(multiples) != 1 or len(equalities) != 1:
        return None
    image, mult, eq = images[0], multiples[0], equalities[0]
    if (suspension_image_input(eq.conclusion) != image.conclusion
            or image.conclusion.source_generator != c.lhs.expression.expression
            or image.conclusion.target_generator != a.lhs.expression
            or len(mult.premises) != 1
            or mult.conclusion not in (b, Relation(b.rhs, b.lhs))):
        return None
    return named, literal, family, image, nodes, tuple(sorted(numbers))


def _chain_display(named, literal, image, numbers):
    """Format the already matched chain; text is not mathematical evidence."""
    named_math, literal_math = equation(named), equation(literal)
    if not named_math or not literal_math or not equation(named.premises[0]):
        return None
    image_sentence = typed_sentence(image.conclusion, image)
    if image_sentence is None:
        return None
    left, right = (s.strip() for s in named_math.split('='))
    middle = literal_math.split('=')[0].strip()
    tags = ', '.join(f'[R{n}]' for n in numbers)
    return named_math, literal_math, image_sentence, f'{tags}より, ${left} = {middle} = {right}$.'

def project_multiple_suspension_chain_steps(model, order, body_by_step,
                                            suppressed=frozenset(), protected=frozenset()):
    """Plan an exclusive contiguous typed chain before rendering its body.

    Only display indices change. The original citation records and ProofSteps
    remain intact. Refuse competing projections, interrupted branches, and
    unrecognized visible intermediate statements; the legacy API can handle
    a case not accepted by this conservative pre-emission plan.
    """
    context = narrative_graph_context(model)
    if context is None or type(model.root_index) is not int:
        return frozenset(), {}
    scope, _, _, locate = context
    order = tuple(order)
    positions = {i: p for p, i in enumerate(order)}
    if len(positions) != len(order) or not positions.keys() <= scope:
        return frozenset(), {}
    protected = set(protected) | {model.root_index} | set(model.root_indices) | set(model.hypothesis_indices)
    visible = set(order) - set(suppressed)
    for i in sorted(scope):
        data = chain_inputs(model, model.steps[i], scope)
        if data is None:
            continue
        named, literal, family, image, nodes, numbers = data
        indices = {locate(node) for node in nodes}
        n, l, g = (locate(node) for node in (named, literal, image))
        if (None in indices or not indices <= positions.keys()
                or not {n, l, g} <= visible or indices & protected
                or not positions[l] < positions[g] < positions[n]):
            continue
        span = set(order[positions[l]:positions[n] + 1])
        if span & protected or (span & visible) - indices:
            continue
        # An omitted cited step must be covered by the actual two sources.
        if any(not set(model.step_citation_numbers[j]) <= set(numbers) for j in indices):
            continue
        # Family declarations/instances with no body projection need not be
        # emitted. Other retained branch nodes must be the certified equations
        # inside the interval or the single image witness.
        for j in indices & visible - {n, l, g}:
            step = model.steps[j]
            if (type(step.conclusion) in (CitedStableFamilyDefinition, StableFamilyMemberDefinition)
                    and j not in body_by_step and typed_sentence(step.conclusion, step) is None):
                continue
            if j not in span or step.rule is not ProofRule.INFERENCE or not equation(step):
                break
        else:
            # A distinct proof outside this branch must not be confused with
            # its displayed equalities or image, even if their typed values agree.
            branch_values = tuple(model.steps[j].conclusion for j in indices & visible
                                  if j in span and j != locate(family))
            if any(any(model.steps[j].conclusion == value for value in branch_values)
                   for j in visible - indices):
                continue
            display = _chain_display(named, literal, image, numbers)
            if display is None:
                continue
            return frozenset((indices & span & visible) - {n}), {n: display[3]}
    return frozenset(), {}

def normalized(line):
    return ''.join(line.split())


def project_multiple_suspension_chain(lines, model):
    """Apply a typed chain only when its existing body block is display-safe."""
    context = narrative_graph_context(model)
    if context is None or type(model.root_index) is not int:
        return lines
    scope, _, _, _ = context
    output = '\n'.join(lines).split('\n')
    if output.count('証明') != 1 or output.count('□') != 1:
        return lines
    begin, end = output.index('証明'), output.index('□')
    for i in sorted(scope):
        data = chain_inputs(model, model.steps[i], scope)
        if data is None:
            continue
        named, literal, family, image, nodes, numbers = data
        display = _chain_display(named, literal, image, numbers)
        if display is None:
            continue
        named_math, literal_math, image_sentence, sentence = display
        lit_number, family_number = source_number(model, literal), source_number(model, family)
        lit_line = f'[R{lit_number}]より, ${literal_math}$.'
        image_line = f'[R{family_number}]より, {image_sentence}'
        named_line = f'${named_math}$.'
        required = tuple(normalized(s) for s in (lit_line, image_line, named_line))
        positions = [[p for p in range(begin+1,end) if normalized(output[p]) == text] for text in required]
        if any(len(p) != 1 for p in positions):
            continue
        start, image_pos, stop = (p[0] for p in positions)
        if not start < image_pos < stop:
            continue
        allowed = set(required)
        for node in nodes:
            math = equation(node)
            if math is not None and node.rule is ProofRule.INFERENCE:
                allowed.add(normalized(f'${math}$.'))
        visible = [normalized(s) for s in output[start:stop+1] if s.strip()]
        if any(s not in allowed for s in visible) or len(visible) != len(set(visible)):
            continue
        # Refuse if a branch equality is also printed outside this block.
        if any(normalized(output[p]) in allowed for p in range(begin+1,end) if not start <= p <= stop):
            continue
        output[start:stop+1] = [sentence]
        return output
    return lines
