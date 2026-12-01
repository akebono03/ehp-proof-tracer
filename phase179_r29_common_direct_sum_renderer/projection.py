"""Render the component images of the actual R27 direct-sum proof, not new steps."""
from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_3_proof_narrative_model import root_ancestor_step_indices
from phase168_r3_27_typed_statement_projection import group_tex
from toda_human_readable_renderer import render_toda_public_group_generator_latex
from phase179_r18_common_finite_order_renderer.projection import replayable_inference
from phase179_r27_cited_direct_sum_isolated.rule import (
    RULE_NAME, SOURCE, direct_sum_inputs, direct_sum_conclusion,
)
from proof import ProofRule
from web_group_proof_common import _group_proof_statement_latex

GENERAL_DOMAIN = (r'$\pi_{i-1}^{n-1}\oplus\pi_i^{2n-1}'
                  r'\xrightarrow{\;\cong\;}\pi_i^n')
GENERAL_MAP = r'(\beta,\gamma)\longmapsto E\beta+\alpha\circ\gamma'
GENERAL_LINE = GENERAL_DOMAIN + r',\quad' + GENERAL_MAP + '$.'


def source_number(model, step, scope):
    """Use only the citation association on the identical accepted step."""
    indices = [i for i in scope if model.steps[i] is step]
    if len(indices) != 1:
        return None
    index = indices[0]
    numbers = model.step_citation_numbers[index]
    if len(numbers) != 1:
        return None
    number = numbers[0]
    citations = [c for c in model.citations if c.number == number]
    if len(citations) != 1 or index not in citations[0].step_indices:
        return None
    return number


def projection_inputs(model):
    """Validate the R27 ancestry and its real source ownership, fail closed."""
    if (model.status is not ProofSearchStatus.COMPLETE or model.open_goals
            or model.root_index is None
            or len(model.step_citation_numbers) != len(model.steps)):
        return None
    try:
        scope = root_ancestor_step_indices(model.steps, model.root_index)
        root = model.steps[model.root_index]
        if (root.rule is not ProofRule.INFERENCE or root.inference_rule is None
                or root.inference_rule.name != RULE_NAME or len(root.premises) != 4
                or not replayable_inference(root.conclusion, root)):
            return None
        theorem, lower, diagonal, hopf = root.premises
        if (theorem.rule is not ProofRule.GIVEN or theorem.premises
                or theorem.conclusion != SOURCE or root.conclusion.lhs != model.target
                or direct_sum_conclusion(*(p.conclusion for p in root.premises),
                                         requested=root.conclusion) != root.conclusion):
            return None
        if any(p.rule is not ProofRule.GIVEN or p.premises for p in (lower, diagonal)):
            return None
        if hopf.rule is ProofRule.GIVEN and not hopf.premises:
            hopf_source = hopf
        elif (hopf.rule is ProofRule.INFERENCE and len(hopf.premises) == 1
              and replayable_inference(hopf.conclusion, hopf)
              and hopf.premises[0].rule is ProofRule.GIVEN and not hopf.premises[0].premises):
            hopf_source = hopf.premises[0]
        else:
            return None
        numbers = tuple(source_number(model, p, scope)
                        for p in (theorem, lower, diagonal, hopf_source))
        if None in numbers or len(set(numbers)) != 4:
            return None
        prop = next(c for c in model.citations if c.number == numbers[0])
        if (prop.reference.locator != 'Proposition 4.4'
                or source_number(model, root, scope) != numbers[0]
                or not any(GENERAL_LINE in body.splitlines() for body in prop.statement_bodies)):
            return None
        return root, numbers
    except (TypeError, ValueError, AttributeError, IndexError, KeyError, StopIteration):
        return None


def direct_sum_lines(root, number):
    """Format the specialized map and component images of this verified rule."""
    alpha, beta, _ = direct_sum_inputs(root.conclusion)
    _, lower, diagonal, _ = root.premises
    left, right, target = (group_tex(g) for g in
                           (lower.conclusion.lhs, diagonal.conclusion.lhs, root.conclusion.lhs))
    a, b, identity, suspended = (render_toda_public_group_generator_latex(e) for e in
                                 (alpha, beta, diagonal.conclusion.rhs.generator,
                                  root.conclusion.rhs.summands[1].generator))
    final, fallback = _group_proof_statement_latex(root.conclusion)
    if fallback is not None or not all(isinstance(s,str) and s for s in
                                      (left,right,target,a,b,identity,suspended,final)):
        return None
    return [f'したがって, [R{number}]より次の写像は同型である.', '',
            rf'${left}\oplus{right}\xrightarrow{{\;\cong\;}}{target}$,', '',
            rf'$(\beta,\gamma)\longmapsto E\beta+{a}\circ\gamma$.', '',
            'この同型による生成元の対応は,', '',
            rf'$({b},0)\longmapsto {suspended}$,', '',
            rf'$(0,{identity})\longmapsto {a}$.', '',
            f'よって, ${final}$.']


def project_cited_direct_sum(lines, model):
    """Replace only the exact root sentence and its own reference formula.

    Preserve the model, citation numbers, unrelated lines and pending proofs.
    No proof step is created. Nonmatching or already projected text is unchanged.
    """
    evidence = projection_inputs(model)
    if evidence is None:
        return lines
    root, numbers = evidence
    number = numbers[0]
    final, fallback = _group_proof_statement_latex(root.conclusion)
    if fallback is not None or final is None:
        return lines
    output = '\n'.join(lines).split('\n')
    if output.count('証明') != 1 or output.count('□') != 1:
        return lines
    boundary, end = output.index('証明'), output.index('□')
    root_line = f'[R{number}]を用いて, ${final}$.'
    heading = f'**[R{number}] Proposition 4.4.**'
    if output.count(root_line) != 1 or output.count(heading) != 1:
        return lines
    pos = output.index(root_line)
    ref_start = output.index(heading)
    if not ref_start < boundary < pos < end or any(output[pos+1:end]):
        return lines
    ref_end = next((i for i in range(ref_start+1,boundary)
                    if output[i].startswith('**[R')), boundary)
    refs = [i for i in range(ref_start+1,ref_end) if output[i] == GENERAL_LINE]
    if len(refs) != 1:
        return lines
    try:
        block = direct_sum_lines(root, number)
    except (TypeError, ValueError, AttributeError, IndexError, KeyError):
        return lines
    if block is None:
        return lines
    output[pos:pos+1] = block
    r = refs[0]
    output[r:r+1] = [GENERAL_DOMAIN+'$,', '', '$'+GENERAL_MAP+'$.']
    return output
