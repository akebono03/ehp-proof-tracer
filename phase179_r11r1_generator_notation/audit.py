"""Observe the real R11 Web proof before/after the display-only change."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from unittest.mock import patch

from phase179_r11r1_generator_notation.apply import ROOT, git


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def observe():
    import phase165_r52_r3_web_adapter as adapter
    import phase168_r3_41p13_trust_boundary as trust
    from phase165_r12_r2_quotient_rules import KernelMultipleStatement
    from phase165_r52_partial_proof import make_partial_proof_result, ProofSearchStatus
    from phase168_r3_27_typed_statement_projection import typed_sentence
    from phase168_r3_4_link_bridge import build_linked_proof_narrative_model
    from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
    from phase179_r1_source_first_audit.audit import observe as observe_r1
    from phase179_r8_signed_multiple_kernel_isolated.rule import RULE_NAME
    from proof import ProofRule
    from toda_conclusion_latex_renderer import render_repository_conclusion_latex
    from web_group_proof_common import _group_proof_statement_latex

    views, checks = [], []
    real_web = adapter.build_partial_web_group_proof_view
    real_verify = trust.verify_proof_tree_for_narrative

    def observed_web(result, **kwargs):
        view = real_web(result, **kwargs)
        views.append((result, kwargs.get('narrative_model'), view))
        return view

    def observed_verify(result, bridge, **kwargs):
        counts = real_verify(result, bridge, **kwargs)
        checks.append((result, bridge, counts))
        return counts

    with patch.object(adapter, 'build_partial_web_group_proof_view', observed_web), \
         patch.object(trust, 'verify_proof_tree_for_narrative', observed_verify):
        data = observe_r1(5, 7)
    require(len(views) == len(checks) == 1, 'R11_OBSERVATION_COUNT')
    result, model, view = views[0]
    require(checks[0][0] is result and model is not None, 'R11_CONTEXT_IDENTITY')
    bridge = checks[0][1]
    expected = {'status': 'complete', 'web_key': 'generic-complete-proof',
                'trust_verified': True, 'open_goal_count': 0, 'target_given_count': 0,
                'proven_step_count': 13, 'model_citation_count': 6}
    for key, value in expected.items():
        require(data[key] == value, 'R11_CONTRACT_CHANGED:' + key)
    steps = result.proven_steps
    kernels = [s for s in steps if type(s.conclusion) is KernelMultipleStatement
               and s.rule is ProofRule.INFERENCE and s.inference_rule is not None
               and s.inference_rule.name == RULE_NAME and s.conclusion.multiple == 4]
    require(len(kernels) == 1, 'R11_R8_KERNEL_MISSING_OR_AMBIGUOUS')
    kernel = kernels[0]
    direct = render_repository_conclusion_latex(kernel.conclusion)
    trace = _group_proof_statement_latex(kernel.conclusion)
    require(trace == (direct, None), 'TRACE_RENDERER_MISMATCH')
    require(typed_sentence(kernel.conclusion, kernel) == '$' + direct + '$.', 'NARRATIVE_RENDERER_MISMATCH')
    require(typed_sentence(kernel.conclusion, None) == '$' + direct + '$.', 'REFERENCE_FALLBACK_MISMATCH')
    math_values = [value for line in view.rendered_lines
                   for value in (line.statement_latex, *(s.value for s in line.segments
                       if s.kind in ('inline_math', 'display_math')))
                   if isinstance(value, str)]
    require(any(direct in value for value in math_values), 'WEB_KERNEL_NOT_VISIBLE')
    complete = render_model_backed_narrative_markdown(result, model)
    require(direct in complete, 'COMPLETE_KERNEL_NOT_VISIBLE')
    cut = next(i for i, step in enumerate(steps) if step is kernel) + 1
    prefix = steps[:cut]
    root = result.conclusion
    require(not any(s.conclusion == root for s in prefix), 'PARTIAL_PREFIX_CONTAINS_ROOT')
    partial = make_partial_proof_result(n=5, k=7, status=ProofSearchStatus.PARTIAL,
                                        proven_steps=prefix, open_goals=(root,))
    partial_model = build_linked_proof_narrative_model(partial, bridge)
    partial_text = render_model_backed_narrative_markdown(partial, partial_model)
    require(direct in partial_text, 'PARTIAL_PREFIX_KERNEL_NOT_VISIBLE')
    proof = {key: data[key] for key in (*expected, 'conclusion', 'tree', 'references')}
    report = {'proof': proof, 'direct': direct, 'complete': complete,
              'partial_prefix': partial_text, 'partial_prefix_step_count': len(prefix),
              'citation_rows': [{'number': c.number, 'step_indices': list(c.step_indices),
                                'assertion_ids': list(c.assertion_ids),
                                'statement_bodies': list(c.statement_bodies)} for c in model.citations],
              'head': git('rev-parse', 'HEAD')}
    return json.loads(json.dumps(report, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--stage', choices=('before', 'after'), required=True)
    parser.add_argument('--folder', type=Path, required=True)
    args = parser.parse_args()
    args.folder.mkdir(parents=True, exist_ok=True)
    report = observe()
    before_path = args.folder / 'before.json'
    old = r'\ker(\Delta:\pi_{12}^{9}\to \pi_{10}^{4})=\langle 4\nu_{9}\rangle'
    new = r'\ker(\Delta:\pi_{12}^{9}\to \pi_{10}^{4})=\{4\nu_{9}\}'
    if args.stage == 'before':
        require(report['direct'] in (old, new), 'UNEXPECTED_BASELINE_KERNEL')
        before_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print('PHASE179_R11R1_BASELINE=VERIFIED')
        return 0
    baseline = json.loads(before_path.read_text(encoding='utf-8'))
    require(report['direct'] == new, 'BRACE_KERNEL_MISSING')
    require(report['head'] == baseline['head'], 'HEAD_CHANGED_DURING_AUDIT')
    for key in ('proof', 'citation_rows', 'partial_prefix_step_count'):
        require(report[key] == baseline[key], 'PROOF_OR_SOURCE_CHANGED:' + key)
    # The R11 proof does not use the older five-inference lift explainer.
    # Its only permitted textual change is the reviewed kernel notation.
    for key in ('complete', 'partial_prefix'):
        require(report[key] == baseline[key].replace(old, new), 'UNEXPECTED_RENDER_CHANGE:' + key)
    (args.folder / 'after.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for key, value in report['proof'].items():
        if key not in ('tree', 'references', 'conclusion'):
            print('PHASE179_R11R1_' + key.upper() + '=' + str(value))
    print('PHASE179_R11R1_KERNEL_LATEX=' + report['direct'])
    print('PHASE179_R11R1_PROOF_TREE=UNCHANGED')
    print('PHASE179_R11R1_CITATIONS=UNCHANGED')
    print('PHASE179_R11R1_COMPLETE_PARTIAL_TRACE_REFERENCE_FALLBACK=VERIFIED')
    print('PHASE179_R11R1_GATE=PASS_COMMON_RENDERER_GENERATOR_NOTATION')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
