"""Condense only a replayed, adjacent cited nonzero/order chain in Narrative."""
from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_3_proof_narrative_model import root_ancestor_step_indices
from phase168_r3_27_typed_statement_projection import map_property_sentence
from phase171_r2j_r4_r7_nonzero_nu_order.source import FiniteElementOrder
from phase179_r16_cited_short_exact_nonzero_isolated.rule import (
    INJECTION_RULE, IMAGE_RULE, DOUBLE_RULE,
)
from phase179_r18_common_finite_order_renderer.projection import (
    ORDER_RULE, finite_statement_latex, finite_statement_sentence,
    replayable_inference,
)
from proof import ProofRule


def project_concise_nonzero_chain(lines, model):
    """Keep the displayed equations and citation, replacing only four adjacent lines.

    The complete model must contain the exact inference ancestry. No group
    coordinates, generator names or source numbers are hard-coded.
    """
    if (model.status is not ProofSearchStatus.COMPLETE or model.open_goals
            or model.root_index is None or lines.count('証明') != 1):
        return lines
    try:
        scope = root_ancestor_step_indices(model.steps, model.root_index)
    except ValueError:
        return lines
    boundary = lines.index('証明')
    output = list(lines)

    def index_of(step):
        found = [i for i in scope if model.steps[i] is step]
        return found[0] if len(found) == 1 else None

    def checked(step, rule):
        return (index_of(step) is not None and step.rule is ProofRule.INFERENCE
                and step.inference_rule is not None and step.inference_rule.name == rule
                and replayable_inference(step.conclusion, step))

    def unique_body_position(sentence):
        found = [i for i in range(boundary+1, len(output)) if output[i] == sentence]
        return found[0] if len(found) == 1 else None

    for i in sorted(scope):
        order = model.steps[i]
        if (type(order.conclusion) is not FiniteElementOrder
                or not checked(order, ORDER_RULE) or len(order.premises) != 2):
            continue
        card, double = order.premises
        if not checked(double, DOUBLE_RULE) or len(double.premises) != 2:
            continue
        eq, image = double.premises
        if not checked(image, IMAGE_RULE) or len(image.premises) != 2:
            continue
        prior, injection = image.premises
        if not checked(injection, INJECTION_RULE) or len(injection.premises) != 1:
            continue
        seq, = injection.premises
        if any(index_of(s) is None for s in (card, eq, prior, seq)):
            continue
        if (seq.rule is not ProofRule.GIVEN or eq.rule is not ProofRule.GIVEN
                or not replayable_inference(card.conclusion, card)):
            continue
        # Preserve the injection's real direct source attribution.
        seq_index = index_of(seq)
        numbers = model.step_citation_numbers[seq_index]
        if not numbers or any(not any(c.number == n and seq_index in c.step_indices
                                     for c in model.citations) for n in numbers):
            continue
        # Do not discard any separately cited inference.
        if any(model.step_citation_numbers[index_of(s)] for s in (injection, image, double, order)):
            continue
        tags = ', '.join(f'[R{n}]' for n in numbers)
        map_sentence = map_property_sentence(injection.conclusion, injection)
        if map_sentence is None or not map_sentence.endswith(' は単射.'):
            continue
        map_line = tags+'より, '+map_sentence
        image_line = finite_statement_sentence(image.conclusion, image)
        double_line = finite_statement_sentence(double.conclusion, double)
        order_line = finite_statement_sentence(order.conclusion, order)
        card_line = finite_statement_sentence(card.conclusion, card)
        image_tex = finite_statement_latex(image.conclusion)
        order_tex = finite_statement_latex(order.conclusion)
        if any(s is None for s in (image_line, double_line, order_line, card_line, image_tex, order_tex)):
            continue
        old = (map_line, image_line, double_line, order_line)
        positions = tuple(unique_body_position(s) for s in old)
        card_pos = unique_body_position(card_line)
        if any(p is None for p in positions) or card_pos is None:
            continue
        if not card_pos < positions[0] or tuple(sorted(positions)) != positions:
            continue
        if len(set(positions)) != 4 or any(
                output[p] for a,b in zip(positions, positions[1:]) for p in range(a+1,b)):
            continue
        # The entire block remains in its original dependency order. Its two
        # mathematical segments on the merged line are unchanged.
        merged = map_line[:-1] + f'なので, ${image_tex}$.'
        output[positions[0]:positions[-1]+1] = [
            merged, '', double_line, '', f'よって, ${order_tex}$.',
        ]
    return output
