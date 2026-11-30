"""Project the actual cited full-order chain into three narrative sentences."""
from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_3_proof_narrative_model import root_ancestor_step_indices
from phase168_r3_27_typed_statement_projection import map_property_sentence
from phase171_r2j_r4_r7_nonzero_nu_order.source import FiniteElementOrder
from phase179_r16_cited_short_exact_nonzero_isolated.rule import (
    INJECTION_RULE, injection_from_sequence,
)
from phase179_r18_common_finite_order_renderer.projection import (
    finite_statement_latex, finite_statement_sentence,
    replayable_inference,
)
from phase179_r20_finite_cyclic_image_order_isolated.rule import (
    RULE_NAME as IMAGE_RULE, finite_cyclic_image_order,
)
from phase179_r21_element_order_transfer_isolated.rule import (
    RULE_NAME as DOUBLE_RULE, element_order_transfer,
)
from phase179_r22_double_element_order_isolated.rule import (
    RULE_NAME as ORDER_RULE, full_order_from_double,
)
from proof import ProofRule, Relation, RelationType
from web_group_proof_common import _group_proof_statement_latex


def project_concise_full_order_chain(lines, model):
    """Only reorder the cited equality within a checked adjacent proof block.

    The actual root ancestry, cited source ownership and replayed premises
    must agree. Neither the search result nor citation metadata is changed.
    """
    if (model.status is not ProofSearchStatus.COMPLETE or model.open_goals
            or model.root_index is None or lines.count('証明') != 1):
        return lines
    try:
        scope = root_ancestor_step_indices(model.steps, model.root_index)
    except (ValueError, IndexError, TypeError):
        return lines
    boundary = lines.index('証明')
    output = list(lines)

    def index_of(step):
        found = [i for i in scope if model.steps[i] is step]
        return found[0] if len(found) == 1 else None

    def checked(step, name, count):
        return (index_of(step) is not None and step.rule is ProofRule.INFERENCE
                and step.inference_rule is not None and step.inference_rule.name == name
                and len(step.premises) == count
                and replayable_inference(step.conclusion, step))

    def source_tags(step):
        index = index_of(step)
        if index is None or step.rule is not ProofRule.GIVEN or step.premises:
            return None
        numbers = model.step_citation_numbers[index]
        if not numbers or any(not any(c.number == n and index in c.step_indices
                                     for c in model.citations) for n in numbers):
            return None
        return ', '.join(f'[R{n}]' for n in numbers)

    def position(sentence):
        found = [i for i in range(boundary+1, len(output)) if output[i] == sentence]
        return found[0] if len(found) == 1 else None

    for i in sorted(scope):
        order = model.steps[i]
        if type(order.conclusion) is not FiniteElementOrder or not checked(order, ORDER_RULE, 2):
            continue
        card, double = order.premises
        if type(double.conclusion) is not FiniteElementOrder or not checked(double, DOUBLE_RULE, 2):
            continue
        eq, image = double.premises
        if type(image.conclusion) is not FiniteElementOrder or not checked(image, IMAGE_RULE, 2):
            continue
        prior, injection = image.premises
        if not checked(injection, INJECTION_RULE, 1):
            continue
        seq, = injection.premises
        if any(index_of(s) is None for s in (card, prior, seq, eq)):
            continue
        if (not replayable_inference(card.conclusion, card) or len(card.premises) != 3
                or card.premises[0] is not prior or card.premises[1] is not seq
                or type(eq.conclusion) is not Relation
                or eq.conclusion.relation_type is not RelationType.EQUALITY
                or injection_from_sequence(seq.conclusion) != injection.conclusion
                or finite_cyclic_image_order(prior.conclusion, injection.conclusion,
                                             image.conclusion.element) != image.conclusion
                or element_order_transfer(eq.conclusion, image.conclusion) != double.conclusion
                or full_order_from_double(card.conclusion, double.conclusion) != order.conclusion):
            continue
        seq_tags, eq_tags = source_tags(seq), source_tags(eq)
        if seq_tags is None or eq_tags is None or source_tags(prior) is None:
            continue
        if any(model.step_citation_numbers[index_of(s)] for s in (injection, image, double, order)):
            continue
        # Moving the equality past the image calculation is safe only if no
        # other accepted inference consumes the equality or the injection.
        if any(any(p is eq for p in model.steps[j].premises) and model.steps[j] is not double
               for j in scope):
            continue
        if any(any(p is injection for p in model.steps[j].premises) and model.steps[j] is not image
               for j in scope):
            continue
        map_sentence = map_property_sentence(injection.conclusion, injection)
        if map_sentence is None or not map_sentence.endswith(' は単射.'):
            continue
        # Use the same typed Relation formatter as NarrativeBodyLine.
        # In particular, preserve the repository formatter's spaces around =.
        equality_tex, fallback = _group_proof_statement_latex(eq.conclusion)
        if fallback is not None or equality_tex is None:
            continue
        image_tex, double_tex, order_tex = (finite_statement_latex(s.conclusion)
                                            for s in (image, double, order))
        card_line = finite_statement_sentence(card.conclusion, card)
        if any(s is None for s in (image_tex, double_tex, order_tex, card_line)):
            continue
        eq_line = f'{eq_tags}より, ${equality_tex}$.'
        map_line = seq_tags+'より, '+map_sentence
        old = (eq_line, map_line, f'${image_tex}$.', f'${double_tex}$.', f'${order_tex}$.')
        positions = tuple(position(s) for s in old)
        card_pos = position(card_line)
        if any(p is None for p in positions) or card_pos is None:
            continue
        if not card_pos < positions[0] or tuple(sorted(positions)) != positions:
            continue
        if len(set(positions)) != 5 or any(output[p] for a,b in zip(positions, positions[1:])
                                            for p in range(a+1,b)):
            continue
        output[positions[0]:positions[-1]+1] = [
            map_line[:-1] + f'なので, ${image_tex}$.', '',
            eq_line[:-1] + f' なので, ${double_tex}$.', '',
            f'よって, ${order_tex}$.',
        ]
    return output
