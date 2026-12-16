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
from phase183_r5b4d5_pre_emission_ownership import PreEmissionTransfer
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


def group_cited_equation_rows(lines, rows, *, owners=None):
    """Combine adjacent certified rows and synchronize their single-row owners."""
    from phase178_r17r3_common_renderer.projection import ProjectionRows

    edits = []
    index = 0
    while index < len(lines):
        first = rows.get(index)
        if first is None:
            index += 1
            continue
        tag, first_math = first
        terms = [first_math]
        cursor = index + 1
        while cursor < len(lines):
            next_index = cursor
            while next_index < len(lines) and lines[next_index] == "":
                next_index += 1
            if next_index >= len(lines):
                break
            candidate = rows.get(next_index)
            if candidate is None or candidate[0] != tag:
                break
            terms.append(candidate[1])
            cursor = next_index + 1
        if len(terms) < 2:
            index += 1
            continue
        edits.append((index, cursor, tag + "$" + r",\quad ".join(terms) + "$."))
        index = cursor
    if not edits:
        return list(lines) if owners is None else lines
    result = ProjectionRows(lines)
    for start, stop, text in reversed(edits):
        result.replace(start, stop, [text], [None])
    return list(result) if owners is None else result.synchronize(lines, owners)


def _substitution_rows(lines, model, owners, begin, end, literal, image, result, domain, numbers, scope):
    """Bind a verified substitution interval to the actual emitted occurrences."""
    from homotopy_groups import TodaSuspensionMap
    from phase165_r14_r14_diagonal_and_prop42 import GeneratorSuspension
    from phase176_r3r56_cited_source_display_isolated.projection import _citation_body_position
    from phase178_r17r3_common_renderer.projection import group_emission_owners

    steps = model.steps
    first, last = equation(steps[literal]), equation(steps[result])
    if not first or not last:
        return None
    source, definition = numbers
    start = _citation_body_position(lines, literal, {f'[R{source}]より, ${first}$.'}, begin, end, owners)
    stop = _citation_body_position(lines, result, {f'${last}$.'}, begin, end, owners)
    if start is None or stop is None or start >= stop:
        return None
    displayed = {p for p in range(start+1, stop) if lines[p].strip()}
    if owners is not None:
        try:
            groups = group_emission_owners(owners, lines)
        except ValueError:
            return None
        interval = {p: members for p, (_, members) in groups.items() if start <= p <= stop}
        if set(interval) != displayed | {start, stop} or any(len(members) != 1 for members in interval.values()):
            return None
    witnesses = {}
    visible = {lines[p] for p in displayed}
    for j in scope:
        step = steps[j]
        value = step.conclusion
        if (step.rule is not ProofRule.INFERENCE
                or not isinstance(value, (GeneratorSuspension, GeneratorImage))
                or not isinstance(value.map, TodaSuspensionMap)):
            continue
        sentence = typed_sentence(value, step)
        if sentence is None:
            continue
        text = f'[R{definition}]より, {sentence}'
        if text not in visible:
            continue
        # Text can veto an ambiguous edit, never grant ownership of a row.
        if j not in domain:
            return None
        pos = _citation_body_position(lines, j, {text}, begin, end, owners)
        if pos in displayed:
            if not replayable_inference(value, step):
                return None
            witnesses[j] = pos
    if image not in witnesses or set(witnesses.values()) != displayed:
        return None
    return start, stop, set(witnesses), last


def project_cited_substitution(lines, model, owners, *, legacy=False):
    """Compress a replayed typed substitution after emission, before equation grouping."""
    from phase165_r12_r20_eta_definition import TodaEtaFamilyGeneralDefinition
    from phase171_r2j_r4_r3_double_image_bridge.source import typed_double_image_conclusion
    from phase178_r17r3_common_renderer.projection import (
        ProjectionRows, graph_context, group_emission_owners,
    )

    if not isinstance(getattr(model, 'citations', None), tuple) or lines.count('□') != 1:
        return lines
    if not legacy:
        try:
            group_emission_owners(owners, lines)
        except ValueError:
            return lines
    context = graph_context(lines, model, with_dependencies=True)
    if context is None:
        return lines
    scope, parents, begin, consumers, _, _ = context
    steps, end = model.steps, lines.index('□')
    for i in sorted(scope):
        step = steps[i]
        if (i == model.root_index or step.rule is not ProofRule.INFERENCE or len(parents[i]) != 2
                or getattr(step.inference_rule, 'name', None)
                != 'substitute independently proved typed suspension image into cited equality'):
            continue
        literal, image = parents[i]
        source = source_number(model, steps[literal])
        if (source is None or steps[image].rule is not ProofRule.INFERENCE
                or typed_double_image_conclusion(steps[literal].conclusion, steps[image].conclusion) != step.conclusion
                or not replayable_inference(step.conclusion, step)
                or not replayable_inference(steps[image].conclusion, steps[image])):
            continue
        domain = root_ancestor_step_indices(steps, image, allow_equal=False)
        leaves = [steps[j] for j in domain if steps[j].rule is ProofRule.GIVEN]
        definitions = {source_number(model, leaf) for leaf in leaves}
        if (len(definitions) != 1 or None in definitions or source in definitions
                or any(type(leaf.conclusion) is not TodaEtaFamilyGeneralDefinition for leaf in leaves)):
            continue
        definition, = definitions
        numbers = (source, definition)
        indices = domain | {literal, i}
        if any(not set(model.step_citation_numbers[j]) <= set(numbers) for j in indices):
            continue
        plan = _substitution_rows(lines, model, owners, begin, end, literal, image, i, domain, numbers, scope)
        if plan is None:
            continue
        start, stop, witnesses, last = plan
        # Reverse postorder closes all paths at the retained substitution.
        exclusive = {i}
        for j in sorted(indices - {i}, reverse=True):
            if consumers[j] and consumers[j] <= exclusive:
                exclusive.add(j)
        if not (witnesses | {literal}) <= exclusive:
            continue
        tags = ', '.join(f'[R{n}]' for n in sorted(numbers))
        output = ProjectionRows(lines)
        output.replace(start, stop+1, [f'{tags}より, ${last}$.'], [stop])
        return list(output) if legacy else output.synchronize(lines, owners)
    return lines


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

def plan_multiple_suspension_chain_steps(model, order, body_by_step,
                                            suppressed=frozenset(), protected=frozenset()):
    """Return the accepted transfer and sentence for an exclusive typed chain.

    Only display indices change. The original citation records and ProofSteps
    remain intact. Refuse competing projections, interrupted branches, and
    unrecognized visible intermediate statements; rejected plans leave normal prose.
    """
    context = narrative_graph_context(model)
    if context is None or type(model.root_index) is not int:
        return (), {}
    scope, _, _, locate = context
    order = tuple(order)
    positions = {i: p for p, i in enumerate(order)}
    if len(positions) != len(order) or not positions.keys() <= scope:
        return (), {}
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
            members = (indices & span) - {n}
            transfer = PreEmissionTransfer(
                'multiple_suspension', tuple(sorted(members)), n,
                tuple(sorted(members - visible)),
            )
            return (transfer,), {n: display[3]}
    return (), {}


def project_multiple_suspension_chain_steps(model, order, body_by_step,
                                            suppressed=frozenset(), protected=frozenset()):
    """Historical API: return only the newly hidden members and replacement sentences."""
    transfers, sentences = plan_multiple_suspension_chain_steps(
        model, order, body_by_step, suppressed, protected,
    )
    return frozenset(
        index for transfer in transfers for index in transfer.source_indices
        if index not in transfer.already_hidden_indices
    ), sentences
