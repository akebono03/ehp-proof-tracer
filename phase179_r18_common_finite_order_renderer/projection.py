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


def finite_statement_sentence(statement, step, *, bound_latex=None):
    """Project typed finite claims; when bound, require the canonical formula."""
    latex = finite_statement_latex(statement)
    if latex is None or (bound_latex is not None and latex != bound_latex):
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


def _plan_redundant_group_order_lines(lines, model, *, owners=None):
    """Hide only a standalone cardinality already shown by its proved presentation.

    The existing typed rule must replay; every removed paragraph must have a
    unique owner and a preceding visible presentation of the actual premise.
    The proof graph, Reference, and all calculation/reason sentences survive.
    """
    from phase168_r3_27_typed_statement_projection import typed_sentence
    from phase178_r6_finite_group_cardinality_isolated.rule import (
        RULE_NAME, cardinality_inputs, expand_finite_cardinality_from_presentation,
    )
    from phase183_r5b4d5_post_split_suppression import (
        CARDINALITY_REASON, PostSplitSuppressionPlan, direct_owner_position,
    )
    from phase178_r17r3_common_renderer.projection import graph_context
    from phase177_r17r4r1_prop25_suspension_elision.projection import replayed
    from web_group_proof_common import _group_proof_statement_latex

    context = graph_context(lines, model, with_dependencies=True)
    if context is None or lines.count('□') != 1:
        return None
    scope, parents, boundary, _, citations, inherited_refs = context
    end = lines.index('□')
    if boundary >= end:
        return None
    steps, numbers = model.steps, model.step_citation_numbers
    if any(i not in citations[n].step_indices
           for i, ns in enumerate(numbers) for n in ns):
        return None

    def matching_positions(sentences, refs, *, presentation=False):
        """Resolve exact formatted sentences and only their real source tags."""
        allowed = {f'[R{n}]': n for n in refs}
        hits = []
        for pos in range(boundary + 1, end):
            line = lines[pos]
            for sentence in sentences:
                if line == sentence:
                    hits.append((pos, ()))
                    break
                if presentation and line in ('これより, ' + sentence, '以上より, ' + sentence):
                    hits.append((pos, ()))
                    break
                suffix = 'より, ' + sentence
                if not line.endswith(suffix):
                    continue
                prefix = line[:-len(suffix)]
                tokens = prefix.split(', ')
                if (tokens and len(tokens) == len(set(tokens))
                        and all(token in allowed for token in tokens)):
                    hits.append((pos, tuple(allowed[token] for token in tokens)))
                    break
        return hits

    plans = []
    for i in sorted(scope):
        step = steps[i]
        statement = step.conclusion
        if (i == model.root_index or type(statement) is not FiniteGroupCardinality
                or numbers[i] or step.rule is not ProofRule.INFERENCE
                or step.inference_rule is None or step.inference_rule.name != RULE_NAME
                or step.inference_rule.literature_reference is not None or len(parents[i]) != 1):
            continue
        p, = parents[i]
        premise = steps[p]
        if (p not in scope or premise.rule not in (ProofRule.GIVEN, ProofRule.INFERENCE)
                or cardinality_inputs(statement, premise.conclusion) != (premise.conclusion,)
                or not replayable_inference(statement, step)):
            continue
        # Recheck the existing canonical rule as well as the actual rule.
        options = expand_finite_cardinality_from_presentation(statement, premise.conclusion)
        if (len(options) != 1 or options[0].subgoals != (premise.conclusion,)
                or not any(apply_inference_match(match).conclusion == statement
                           and len(match.premises) == 1 and match.premises[0] is premise
                           for match in find_inference_matches_for_rule(options[0].rule, (premise,)))):
            continue
        if premise.rule is ProofRule.INFERENCE and not replayed(premise):
            continue
        if premise.rule is ProofRule.GIVEN and (premise.premises or not numbers[p]):
            continue
        refs = inherited_refs[i]
        if not refs or refs != inherited_refs[p]:
            continue
        latex = finite_statement_latex(statement)
        plain = '$' + latex + '$.' if latex else None
        if not plain or finite_statement_sentence(statement, step) != plain:
            continue
        # A second node with the same typed cardinality could own this line.
        if any(j != i and type(s.conclusion) is FiniteGroupCardinality
               and finite_statement_latex(s.conclusion) == latex for j, s in enumerate(steps)):
            continue
        hits = matching_positions((plain,), refs)
        if len(hits) != 1:
            continue
        (pos, order_tags), = hits
        # Accept the existing common formatter's literal presentation only;
        # do not identify a group by a substring or by a generator name.
        group_latex, fallback = _group_proof_statement_latex(premise.conclusion)
        if group_latex is None or fallback is not None:
            continue
        group_formula = '$' + group_latex + '$'
        group_sentences = {group_formula + '.'}
        typed = typed_sentence(premise.conclusion, premise)
        if typed and group_formula in typed:
            group_sentences.add(typed)
        # The body must show this exact typed group equality before the order.
        earlier = [(j, ns) for j, ns in matching_positions(group_sentences, refs, presentation=True)
                   if j < pos]
        if len(earlier) != 1:
            continue
        # If the order carried source tags, preserve those tags on the group
        # presentation itself rather than silently losing a body attribution.
        if not set(order_tags) <= set(earlier[0][1]):
            continue
        if any(not any(line.startswith(f'**[R{n}] ') for line in lines[:boundary]) for n in refs):
            continue
        if pos + 1 >= end or lines[pos + 1] != '':
            continue
        # Typed indices select the actual occurrences. The historical exact
        # text/provenance checks above remain vetoes, not an ownership source.
        if owners is not None and (
                direct_owner_position(lines, owners, i) != pos
                or direct_owner_position(lines, owners, p) != earlier[0][0]):
            return None
        plans.append(PostSplitSuppressionPlan(i, p, pos, earlier[0][0], CARDINALITY_REASON))
    return tuple(plans)


def project_redundant_group_order_lines(lines, model):
    """Historical text-only API; preserve the existing typed selection."""
    from phase178_r12r2_zero_composition_elision.projection import remove_owned_paragraphs

    plans = _plan_redundant_group_order_lines(lines, model)
    if plans is None:
        return lines
    return remove_owned_paragraphs(lines, lines.index('証明'),
                                   [plan.input_position for plan in plans])


def project_owned_redundant_group_order_lines(lines, model, owners):
    """Suppress a checked standalone order only with its exact retained premise."""
    from phase183_r5b4d5_post_split_suppression import apply_owned_post_split_suppression

    if not isinstance(owners, dict) or not owners:
        return None
    try:
        plans = _plan_redundant_group_order_lines(lines, model, owners=owners)
    except (TypeError, ValueError, IndexError, KeyError, AttributeError):
        return None
    if plans is None:
        return None
    return apply_owned_post_split_suppression(lines, model, owners, plans)


def _project_finite_order_chains(lines, model, *, owners=None, kind=None):
    """Project checked finite-order chains; ownership is mandatory in production.

    Historical adapters retain their exact-line entry contract. The mathematical
    rule families share traversal, replay, citation and interval validation.
    """
    from phase168_r3_3_proof_narrative_model import narrative_graph_context
    from phase168_r3_27_typed_statement_projection import map_property_sentence
    from phase179_r16_cited_short_exact_nonzero_isolated.rule import (
        INJECTION_RULE, injection_from_sequence,
    )
    from phase179_r20_finite_cyclic_image_order_isolated.rule import (
        RULE_NAME as FULL_IMAGE, finite_cyclic_image_order,
    )
    from phase179_r21_element_order_transfer_isolated.rule import (
        RULE_NAME as FULL_DOUBLE, element_order_transfer,
    )
    from phase179_r22_double_element_order_isolated.rule import (
        RULE_NAME as FULL_ORDER, full_order_from_double,
    )
    from proof import Relation, RelationType
    from web_group_proof_common import _group_proof_statement_latex

    if model.root_index is None or lines.count('証明') != 1:
        return lines
    try:
        context = narrative_graph_context(model)
    except (TypeError, ValueError, AttributeError, IndexError, KeyError):
        return lines
    if context is None:
        return lines
    scope, parents, consumers, _ = context
    steps, numbers = model.steps, model.step_citation_numbers
    boundary = lines.index('証明')

    def checked(index, name, count):
        step = steps[index]
        return (index in scope and step.rule is ProofRule.INFERENCE
                and step.inference_rule is not None and step.inference_rule.name == name
                and len(parents[index]) == count
                and replayable_inference(step.conclusion, step))

    def source_tags(index, *, require_leaf):
        if (index not in scope or steps[index].rule is not ProofRule.GIVEN
                or (require_leaf and parents[index]) or not numbers[index]
                or any(not any(c.number == n and index in c.step_indices
                               for c in model.citations) for n in numbers[index])):
            return None
        return ', '.join(f'[R{n}]' for n in numbers[index])

    def position(index, sentence):
        if sentence is None:
            return None
        if owners is not None:
            owner = owners.get(index)
            if type(owner) is not tuple or len(owner) != 2:
                return None
            pos, text = owner
            if (type(pos) is not int or not boundary < pos < len(lines)
                    or lines[pos] != text or text != sentence
                    or any(j != index and value[0] == pos for j, value in owners.items())
                    or lines[boundary+1:].count(sentence) != 1):
                return None
            return pos
        found = [i for i in range(boundary+1, len(lines)) if lines[i] == sentence]
        return found[0] if len(found) == 1 else None

    plans = []
    for order in sorted(scope):
        step = steps[order]
        if type(step.conclusion) is not FiniteElementOrder or step.inference_rule is None:
            continue
        full = step.inference_rule.name == FULL_ORDER
        family = 'full_order' if full else 'nonzero'
        if kind is not None and kind != family:
            continue
        order_rule, double_rule, image_rule = (
            (FULL_ORDER, FULL_DOUBLE, FULL_IMAGE) if full else (ORDER_RULE, DOUBLE_RULE, IMAGE_RULE)
        )
        if not checked(order, order_rule, 2):
            continue
        card, double = parents[order]
        if not checked(double, double_rule, 2):
            continue
        eq, image = parents[double]
        if not checked(image, image_rule, 2):
            continue
        prior, injection = parents[image]
        if not checked(injection, INJECTION_RULE, 1):
            continue
        seq, = parents[injection]
        if (steps[eq].rule is not ProofRule.GIVEN
                or not replayable_inference(steps[card].conclusion, steps[card])
                or any(numbers[i] for i in (injection, image, double, order))):
            continue
        seq_tags = source_tags(seq, require_leaf=full)
        if seq_tags is None:
            continue
        if full:
            # These conditions are specific to transferring a full element order.
            if (type(steps[double].conclusion) is not FiniteElementOrder
                    or type(steps[image].conclusion) is not FiniteElementOrder
                    or len(parents[card]) != 3 or parents[card][:2] != (prior, seq)
                    or type(steps[eq].conclusion) is not Relation
                    or steps[eq].conclusion.relation_type is not RelationType.EQUALITY
                    or injection_from_sequence(steps[seq].conclusion) != steps[injection].conclusion
                    or finite_cyclic_image_order(steps[prior].conclusion, steps[injection].conclusion,
                                                 steps[image].conclusion.element) != steps[image].conclusion
                    or element_order_transfer(steps[eq].conclusion, steps[image].conclusion) != steps[double].conclusion
                    or full_order_from_double(steps[card].conclusion, steps[double].conclusion) != step.conclusion
                    or consumers[eq] != {double} or consumers[injection] != {image}):
                continue
            eq_tags = source_tags(eq, require_leaf=True)
            if eq_tags is None or source_tags(prior, require_leaf=True) is None:
                continue
            equality_tex, fallback = _group_proof_statement_latex(steps[eq].conclusion)
            if fallback is not None or equality_tex is None:
                continue
            eq_line = f'{eq_tags}より, ${equality_tex}$.'
        map_sentence = map_property_sentence(steps[injection].conclusion, steps[injection])
        if map_sentence is None or not map_sentence.endswith(' は単射.'):
            continue
        map_line = seq_tags + 'より, ' + map_sentence
        image_tex, order_tex = (finite_statement_latex(steps[i].conclusion) for i in (image, order))
        card_line = finite_statement_sentence(steps[card].conclusion, steps[card])
        if image_tex is None or order_tex is None or card_line is None:
            continue
        if full:
            double_tex = finite_statement_latex(steps[double].conclusion)
            if double_tex is None:
                continue
            old = ((eq, eq_line), (injection, map_line), (image, f'${image_tex}$.'),
                   (double, f'${double_tex}$.'), (order, f'${order_tex}$.'))
            middle = eq_line[:-1] + f' なので, ${double_tex}$.'
        else:
            image_line, double_line, order_line = (finite_statement_sentence(steps[i].conclusion, steps[i])
                                                   for i in (image, double, order))
            if any(s is None for s in (image_line, double_line, order_line)):
                continue
            old = ((injection, map_line), (image, image_line), (double, double_line), (order, order_line))
            middle = double_line
        positions = tuple(position(i, sentence) for i, sentence in old)
        card_pos = position(card, card_line)
        if card_pos is None or any(p is None for p in positions):
            continue
        if (not card_pos < positions[0] or tuple(sorted(set(positions))) != positions
                or any(lines[p] for a, b in zip(positions, positions[1:]) for p in range(a+1, b))):
            continue
        block = [map_line[:-1] + f'なので, ${image_tex}$.', '', middle, '', f'よって, ${order_tex}$.']
        # Each composite sentence retains the exact input occurrences it
        # represents. In the full-order family the cited equality is moved
        # into the second sentence, not duplicated or assigned to the image.
        origins = [tuple(positions[-4:-2]), None,
                   (positions[0], positions[-2]) if full else positions[-2],
                   None, positions[-1]]
        plans.append((positions[0], positions[-1], block, origins))
    ordered = sorted(plans, key=lambda p: p[0])
    if any(a[1] >= b[0] for a, b in zip(ordered, ordered[1:])):
        return lines
    from phase178_r17r3_common_renderer.projection import ProjectionRows

    output = ProjectionRows(lines)
    for first, last, block, origins in reversed(ordered):
        output.replace(first, last+1, block, origins)
    return output if owners is not None else list(output)


def project_owned_finite_order_chains(lines, model, owners):
    """Use actual retained common-emission owners; never fall back to text search."""
    from phase178_r17r3_common_renderer.projection import group_emission_owners

    try:
        group_emission_owners(owners, lines)
    except ValueError:
        return lines
    return _project_finite_order_chains(lines, model, owners=owners)
