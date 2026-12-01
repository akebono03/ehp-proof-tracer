"""Apply only reviewed common-renderer changes, with a committed baseline guard."""
import argparse
import ast
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
HEAD = '8064d40837448a8cfa9c68597edd217e3fc8d9d9'
LAYOUT = 'phase171_r20r13_eta_sentence_layout/projection.py'
CYCLIC = 'phase174_r3_r6_r3_common_narrative/projection.py'
PINS = {
    LAYOUT: '58768a115c7a89cb524a07f5f441178b9fc10154',
    CYCLIC: '82bafa9794d8273875fc90f968f2fa8ecbc7b233',
    'phase168_r3_5_model_renderer.py': 'fc06f916574cf5b75b41c6710c30d58357deec66',
    'phase177_r6_general_suspension_public/provider.py': 'e4facbab76f9c747ded8bbfa89da6dd490bc95a8',
    'phase179_r31_multiple_equality_public/tests/test_public.py': '3b015b5597458961204e6ac63a013ec6f0f08620',
    'phase174_r3_r6_r3_common_narrative/tests/test_projection.py': 'bf1dbf8e4f5fdf4f035901f9addb218262e37aca',
}
OLD_LAYOUT = '''def format_complete_proof_sentences(lines: list[str], model) -> list[str]:
    """Keep the original tree/citations; alter only completed narrative prose."""
    from phase174_r3_r7_r70_verified_narrative_projection.projection import (
        project_verified_general_narrative,
    )
    from phase175_r3r11_cited_hopf_narrative.projection import (
        project_verified_source_and_hopf_summary,
    )
    combined = project_verified_general_narrative(
        combine_adjacent_verified_eta_sentences(lines, model), model,
    )
    cited = project_verified_source_and_hopf_summary(combined, model)
    formatted = split_completed_proof_sentences(cited)
    from phase176_r3r56_cited_source_display_isolated.projection import (
        project_cited_sources,
    )
    markdown = "\\n".join(formatted)
    projected = project_cited_sources(markdown, model)
    from phase176_r3r57_composite_hopf_display_isolated.projection import (
        project_composite_hopf_chain,
    )
    compressed, _ = project_composite_hopf_chain(projected, model)
    from phase176_r3r58_finite_cyclic_lift_display_isolated.projection import (
        project_finite_cyclic_lift,
    )
    explained, _ = project_finite_cyclic_lift(compressed, model)
    from phase176_r3r59r3_definitional_suspension_elision_isolated.projection import (
        project_definitional_suspension_elision,
    )
    elided, _ = project_definitional_suspension_elision(explained, model)
    from phase176_r3r60r1_citation_premise_elision_isolated.projection import (
        project_citation_premise_elision,
    )
    simplified, _ = project_citation_premise_elision(elided, model)
    return formatted if simplified == markdown else simplified.split("\\n")'''
NEW_LAYOUT = OLD_LAYOUT.replace('    return formatted if simplified == markdown else simplified.split("\\n")', '''    from phase179_r33_common_equality_chain_renderer.projection import (
        project_multiple_suspension_chain,
    )
    result = formatted if simplified == markdown else simplified.split("\\n")
    return project_multiple_suspension_chain(result, model)''')
OLD_CYCLIC = r'''def project_verified_cyclic_extension_reason(statement: object, step: object) -> str | None:
    """Explain |B| and the generator using exactly the three proved premises.

    This deliberately does not repeat B=Z/(2m){b}: the separately certified
    final group relation remains the only displayed conclusion of that form.
    """
    if (
        not isinstance(statement, CyclicStructureStatement)
        or not isinstance(step, ProofStep)
        or step.rule is not ProofRule.INFERENCE
        or step.conclusion != statement
        or len(step.premises) != 3
    ):
        return None
    index_step, prior_step, double_step = step.premises
    if (
        index_step.rule is not ProofRule.INFERENCE
        or double_step.rule is not ProofRule.INFERENCE
        or prior_step.rule not in (ProofRule.GIVEN, ProofRule.INFERENCE)
        or not isinstance(index_step.conclusion, Toda48IndexTwoDoubleSuspensionStatement)
        or toda48_delta_goal(index_step.conclusion) is None
        or finite_index_two_cyclic_conclusion(
            index_step.conclusion, prior_step.conclusion, double_step.conclusion
        ) != statement
    ):
        return None
    from phase168_r3_27_typed_statement_projection import element_tex, group_tex

    source = group_tex(index_step.conclusion.map.source_group)
    target = group_tex(statement.group)
    if source is None or target is None:
        return None
    size = prior_step.conclusion.rhs.order
    order = statement.order
    index = index_step.conclusion.quotient_order
    if type(size) is not int or type(index) is not int or order != index * size:
        return None
    generator = element_tex(statement.generator)
    reason = (
        rf"位数 ${size}$ の巡回群 ${source}$ が単射 $E^2$ により "
        rf"${target}$ に指数 ${index}$ で入り, 証明済みの二倍関係が "
        rf"その生成元を与える. よって "
        rf"$|{target}|={index}\cdot {size}={order}$."
    )
    if generator is not None:
        reason += rf" また, ${generator}$ は位数 ${order}$ を持ち, この群を生成する."
    return reason'''
NEW_CYCLIC = OLD_CYCLIC.replace(r'''    reason = (
        rf"位数 ${size}$ の巡回群 ${source}$ が単射 $E^2$ により "
        rf"${target}$ に指数 ${index}$ で入り, 証明済みの二倍関係が "
        rf"その生成元を与える. よって "
        rf"$|{target}|={index}\cdot {size}={order}$."
    )''',r'''    reason = rf"よって $|{target}|={index}\cdot {size}={order}$."''')


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def gt(*args):
    return git(*args).decode('utf-8').strip()


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def norm(raw):
    return raw.replace(b'\r\n', b'\n')


def plan():
    require(gt('branch','--show-current') == 'develop', 'DEVELOP_REQUIRED')
    head = gt('rev-parse','HEAD')
    require(head == gt('rev-parse','origin/develop'), 'REMOTE_HEAD_MISMATCH')
    require(subprocess.run(['git','merge-base','--is-ancestor',HEAD,head],cwd=ROOT).returncode == 0,
            'R33_BASE_NOT_ANCESTOR')
    require(not git('diff','--cached','--name-only'), 'STAGED_CHANGES_PRESENT')
    # Permit only the preceding R32 audit files if the user already committed R32.
    def preceding(path):
        return (path == 'phase179_r30_stable_family_equality_audit/tests/test_audit.py'
                or path.startswith('phase179_r32_final_verified_proof_audit/')
                or path == '.pytest_cache/v/cache/nodeids')
    for path in gt('diff','--name-only',HEAD,head).splitlines():
        require(preceding(path), 'UNREVIEWED_COMMITTED_CHANGE: '+path)
    for path in gt('diff','--name-only','HEAD').splitlines():
        require(preceding(path) or path in (LAYOUT,CYCLIC), 'UNRELATED_TRACKED_CHANGE: '+path)
    result = []
    for path, pin in PINS.items():
        require(gt('rev-parse','HEAD:'+path) == pin, 'PIN_MISMATCH: '+path)
        base = norm(git('show','HEAD:'+path))
        actual = (ROOT/path).read_bytes()
        if path not in (LAYOUT,CYCLIC):
            require(norm(actual) == base, 'WORKTREE_MISMATCH: '+path)
            continue
        old, new = (OLD_LAYOUT,NEW_LAYOUT) if path == LAYOUT else (OLD_CYCLIC,NEW_CYCLIC)
        require(old != new and base.decode('utf-8').count(old)==1, 'ANCHOR_MISMATCH: '+path)
        updated = base.decode('utf-8').replace(old,new,1)
        ast.parse(updated)
        require(norm(actual) in (base,updated.encode('utf-8')), 'WORKTREE_MISMATCH: '+path)
        result.append((ROOT/path,updated,b'\r\n' in actual))
    return result


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--dry-run',action='store_true')
    args=parser.parse_args()
    changes=plan()
    for path,updated,crlf in changes:
        if not args.dry_run:
            path.write_bytes((updated.replace('\n','\r\n') if crlf else updated).encode('utf-8'))
        print('R33_CHANGE='+str(path.relative_to(ROOT)))
    print('R33_SOURCE_PINS=VERIFIED')
    print('R33_NEW_MATH_RULES=0')
    print('R33_NEW_GIVEN_COUNT=0')
    print('R33_NEW_PUBLIC_SEARCH_RULES=0')


if __name__=='__main__':
    main()
