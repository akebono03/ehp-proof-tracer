"""Audit exact narrative-only delta and restore reviewed files on failure."""
from __future__ import annotations

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback

from phase179_r25_concise_full_order_renderer.apply import (
    NAMES, ROOT, PACKAGE, blob, normalize, plan, write_full_code,
)

HEAD = 'e39eea3030bbc6622a2565b35d939ecfbac29e7c'
PINS = {
    'phase168_r3_5_model_renderer.py': '48e1926387a6eaf2dc360110de95ac4a46117dd2',
    'phase168_r3_27_typed_statement_projection.py': 'cd291a43228d2d719e1ed50fa483d3507a8de709',
    'phase168_r3_3_proof_narrative_model.py': '6a298aae5f7cbc8ec1be5b02a931b6b7a72e9d52',
    'web_group_proof_common.py': 'f5fc1ce5b79eaeb30ffdb3b62bf36e94c4a7f5cc',
    'toda_conclusion_latex_renderer.py': 'c76ca7781c0a3b725e8a114ca6dc4f1e1ca2e862',
    'phase168_r3_12_body_binding.py': 'ad8797c141216e410e81bafae284507f7797c3e4',
    'phase179_r18_common_finite_order_renderer/projection.py': '8c2859ae53084a17035d6a04783a0a93e58e4dd3',
    'phase179_r18_common_finite_order_renderer/tests/test_display.py': 'dc719f6753a18298973df4b56b2861f69cb73eef',
    'phase179_r18r2_concise_nonzero_renderer/projection.py': '957d76ab2a269f573dbf170340117a6ca118c797',
    'phase179_r18r2_concise_nonzero_renderer/tests/test_display.py': 'a44e7fa5158f910c253aa6f38ce403dd59ec5872',
    'phase179_r20_finite_cyclic_image_order_isolated/rule.py': 'ebef43463f6d97b44686ce93b29a37b869672552',
    'phase179_r21_element_order_transfer_isolated/rule.py': 'b521fffac4630513a3d543c9caec07d798e28bf1',
    'phase179_r22_double_element_order_isolated/rule.py': '0747aff5588625d089e88159b2d5ce4fa346b75f',
    'phase179_r24_finite_cyclic_full_order_public/tests/test_public.py': '746a412d04e7d7aef8c69fa4c63daf6b25d504df',
    'phase179_r24_finite_cyclic_full_order_public/provider.py': 'c4b9dcbef5d271ccef60b50ceafafc0d4bc30c16',
    'phase179_r24_finite_cyclic_full_order_public/historical.py': 'd49db34eb0d596a73afe6e6a3008b2f0e4b32a4d',
    'phase165_r52_r9_shared_math.py': '96be04c87bb8ff0b12daf57c0b27e855a30a66cd',
    'phase179_r17_cited_short_exact_nonzero_public/tests/test_public.py': 'aa9d2033606a8224639218eb56620170ed58c4f0',
    'phase179_r6r1_common_renderer_refinement/tests/test_display.py': '4b410b4ea6cd4459e979f968dfb082d7e702d9f7',
    'phase179_r3r1_hopf_reference_display/tests/test_display.py': '45434bffec72ad2b86c727d439c301a09c3c73bd',
    'phase171_r20r12_verified_cyclic_narrative/tests/test_projection.py': '512e67c66f5a36a30b40b06d974f537fd08ca6f7',
}
TESTS = (
    PACKAGE+'/tests/test_display.py',
    'phase179_r18r2_concise_nonzero_renderer/tests/test_display.py',
    'phase179_r18_common_finite_order_renderer/tests/test_display.py',
    'phase179_r24_finite_cyclic_full_order_public/tests/test_public.py',
    'phase179_r17_cited_short_exact_nonzero_public/tests/test_public.py',
    'phase171_r20r12_verified_cyclic_narrative/tests/test_projection.py',
    'phase179_r3r1_hopf_reference_display/tests/test_display.py',
    'phase179_r6r1_common_renderer_refinement/tests/test_display.py',
)
CASES = ('n7_complete', 'n6_complete', 'n5_complete', 'n7_historical', 'n6_historical')


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def gt(*args):
    return git(*args).decode('utf-8').strip()


def emit(key, value):
    print('PHASE179_R25_' + key + '=' + str(value), flush=True)


def store(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def snapshot():
    return (git('status', '--porcelain', '-z'), git('diff', '--binary', 'HEAD'),
            git('diff', '--cached', '--binary'))


def preflight():
    require(Path(gt('rev-parse', '--show-toplevel')).resolve() == ROOT, 'WRONG_ROOT')
    require(gt('branch', '--show-current') == 'develop', 'DEVELOP_REQUIRED')
    require(gt('rev-parse', 'HEAD') == gt('rev-parse', 'origin/develop') == HEAD,
            'REVIEWED_HEAD_REQUIRED:' + HEAD)
    require(not git('status', '--porcelain', '--untracked-files=no'), 'TRACKED_WORKTREE_NOT_CLEAN')
    require(not os.environ.get('PYTEST_ADDOPTS', '').strip(), 'PYTEST_ADDOPTS_REQUIRES_REVIEW')
    untracked = [os.fsdecode(p) for p in git('ls-files', '--others', '--exclude-standard', '-z').split(b'\0') if p]
    require(all(p.startswith(PACKAGE + '/') for p in untracked), 'UNRELATED_UNTRACKED_FILES')
    for path, pin in PINS.items():
        committed = git('show', 'HEAD:' + path)
        require(blob(committed) == pin, 'COMMITTED_BLOB_CHANGED:' + path)
        require(normalize((ROOT / path).read_bytes()) == normalize(committed), 'WORKTREE_BLOB_CHANGED:' + path)
    require(all((ROOT / path).is_file() for path in TESTS), 'FOCUSED_TEST_MISSING')
    for path in (ROOT / PACKAGE).rglob('*.py'):
        compile(path.read_bytes(), str(path), 'exec')
    git('diff', '--check')
    emit('HEAD', HEAD)
    emit('SOURCE_PINS', 'VERIFIED')
    emit('REVISION', 'R25R1_COMMON_EQUALITY_FORMATTER')


def run_focused(folder):
    records = []
    for index, path in enumerate(TESTS, 1):
        emit('TEST_GROUP', path)
        log = folder / ('focused_%02d.txt' % index)
        with log.open('w', encoding='utf-8') as stream:
            proc = subprocess.run([sys.executable, '-B', '-m',
                'phase176_r3r46r1_prior_group_availability.pytest_runner', path],
                cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT, timeout=600)
        print(log.read_text(encoding='utf-8', errors='replace'), flush=True)
        records.append({'test': path, 'exit_code': proc.returncode, 'log': str(log)})
        require(proc.returncode == 0, 'FOCUSED_PYTEST_FAILED:' + path)
    return records


def worker(case, output):
    from phase176_r3r46r1_prior_group_availability.pytest_runner import canonical_hopf_modules
    canonical_hopf_modules()
    from phase179_r17_cited_short_exact_nonzero_public.historical import without_r16_public_connection
    from phase179_r24_finite_cyclic_full_order_public.historical import without_r24_public_connection
    from phase179_r17_cited_short_exact_nonzero_public.tests.test_public import verify_completed_ancestry
    from phase179_r24_finite_cyclic_full_order_public.tests.test_public import verify_n7_public
    from phase179_r18_common_finite_order_renderer.tests.test_display import capture_model, citation_identity, math_values, proof_regions
    from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown

    counts = None
    if case == 'n7_historical':
        with without_r24_public_connection():
            row, context, result, model, view = capture_model(7,7)
        require(row['status']=='search_failed' and row['open_goal_count']==3
                and row['proven_step_count']==0 and not row['trust_verified'], 'R19_FRONTIER_CHANGED')
    elif case == 'n6_historical':
        with without_r24_public_connection(), without_r16_public_connection():
            row, context, result, model, view = capture_model(6,7)
        require(row['status']=='partial' and row['open_goal_count']==5
                and row['proven_step_count']==4 and not row['trust_verified'], 'R15_FRONTIER_CHANGED')
    else:
        n = int(case[1])
        row, context, result, model, view = capture_model(n,7)
        require(row['status']=='complete' and row['trust_verified'] and row['open_goal_count']==0,
                'COMPLETE_PROOF_CHANGED:'+case)
        if n in (6,7):
            counts = (verify_n7_public if n==7 else verify_completed_ancestry)(row,context,result)
            require(counts['root_ancestry_count']==11 and counts['given_count']==4
                    and counts['inference_count']==7 and row['model_citation_count']==4,
                    'ROOT_COUNTS_CHANGED:'+case)
    require(row['target_given_count']==0,'TARGET_GIVEN_PRESENT')
    data = {
        'search': row, 'root_counts': counts,
        'citation_identity': citation_identity(model),
        'step_citation_numbers': model.step_citation_numbers,
        'citation_bodies': tuple(c.statement_bodies for c in model.citations),
        'markdown': render_model_backed_narrative_markdown(result,model),
        'math_values': math_values(view.rendered_lines),
        'view_conclusion': view.conclusion_latex,
        'view_steps': [(s.depth,s.statement_latex,s.fallback_type_name,s.rule_name,s.role_name)
                       for s in view.steps],
    }
    if case == 'n7_complete':
        reference, body = proof_regions(view)
        data['reference_lines'] = [str(line) for line in reference]
        data['body_math'] = math_values(body)
    store(output,data)
    return 0


def observe(folder,label):
    rows = {}
    for case in CASES:
        path = folder/(label+'_'+case+'.json')
        emit('OBSERVE',label+':'+case)
        subprocess.run([sys.executable,'-B','-m',PACKAGE+'.audit','--worker',case,
                        '--output',str(path)],cwd=ROOT,check=True,timeout=300)
        rows[case] = json.loads(path.read_text(encoding='utf-8'))
    return rows


def checked_old_block(lines, original):
    """Verify the exact body anchor and retain diagnostic text on failure."""
    require(lines.count('証明') == 1, 'OLD_PROOF_BOUNDARY_MISSING')
    boundary = lines.index('証明')
    matches = [i for i in range(boundary+1, len(lines)) if lines[i] == original[0]]
    if len(matches) != 1:
        emit('EXPECTED_EQUALITY_LINE', repr(original[0]))
        for line in lines[boundary+1:]:
            if line:
                emit('OBSERVED_OLD_BODY_LINE', repr(line))
        raise RuntimeError('OLD_EQUALITY_LINE_MISSING_OR_AMBIGUOUS')
    pos = matches[0]
    if lines[pos:pos+len(original)] != original:
        emit('EXPECTED_OLD_BLOCK', repr(original))
        emit('OBSERVED_OLD_BLOCK', repr(lines[pos:pos+len(original)]))
        raise RuntimeError('OLD_BLOCK_CHANGED')
    return pos


def verify_delta(before,after):
    from phase179_r25_concise_full_order_renderer.tests.test_display import expected_block
    for case in CASES:
        old,new = before[case],after[case]
        a,b = old['search'],new['search']
        require(set(a)==set(b),'SEARCH_KEYS_CHANGED:'+case)
        for key in a:
            if key != 'rendered_lines':
                require(a[key]==b[key],'SEARCH_CHANGED:'+case+':'+key)
        for key in ('root_counts','citation_identity','step_citation_numbers','citation_bodies',
                    'view_conclusion','view_steps'):
            require(old[key]==new[key],'MODEL_OR_TREE_CHANGED:'+case+':'+key)
        if case != 'n7_complete':
            require(old==new,'UNRELATED_RENDERER_CHANGED:'+case)
            continue
        require(old['reference_lines']==new['reference_lines'],'REFERENCE_LINES_CHANGED')
        require(Counter(old['math_values'])==Counter(new['math_values'])
                and Counter(old['body_math'])==Counter(new['body_math']), 'MATH_SEGMENTS_CHANGED')
        original,replacement = expected_block()
        lines = old['markdown'].splitlines()
        pos = checked_old_block(lines, original)
        require(new['markdown'].splitlines()==lines[:pos]+replacement+lines[pos+len(original):],
                'UNEXPECTED_NARRATIVE_DELTA')
    emit('PROOF_TREES_AND_SEARCH_ORDER','UNCHANGED')
    emit('CITATION_IDENTITIES_AND_NUMBERS','UNCHANGED')
    emit('MATH_SEGMENTS_MULTISET','UNCHANGED')
    emit('N5_N6_RENDERER','UNCHANGED')
    emit('HISTORICAL_PARTIAL_RENDERER','UNCHANGED')
    emit('N7_THREE_SENTENCES','VERIFIED')
    row = after['n7_complete']['search']
    for key in ('status','web_key','trust_verified','open_goal_count','target_given_count','model_citation_count'):
        emit('N7_'+key.upper(),row[key])
    emit('N7_ROOT_STEPS',after['n7_complete']['root_counts']['root_ancestry_count'])
    print(after['n7_complete']['markdown'],flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run',action='store_true')
    parser.add_argument('--worker',choices=CASES)
    parser.add_argument('--output',type=Path)
    args = parser.parse_args()
    if args.worker is not None:
        require(args.output is not None,'OUTPUT_REQUIRED')
        return worker(args.worker,args.output)
    base = Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir())/'EHPProofTracerAudit'/PACKAGE
    base.mkdir(parents=True,exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix='attempt_',dir=base))
    report = {'gate':'FAIL_PHASE179_R25','head':HEAD,'dry_run':args.dry_run,'full_pytest':'NOT_RUN'}
    changes,applied = {},[]
    try:
        initial = snapshot()
        preflight()
        changes = plan()
        require(set(changes)==set(NAMES),'CHANGE_SCOPE_MISMATCH')
        write_full_code(changes,folder)
        emit('FULL_CODE',folder/'CODE_FULL_JA.md')
        if args.dry_run:
            require(snapshot()==initial,'DRYRUN_CHANGED_REPOSITORY')
            report['gate']='PASS_PHASE179_R25_DRYRUN'
        else:
            # Check the actual pre-change n=7 body before editing tracked files.
            before = observe(folder,'before')
            report['before'] = before
            from phase179_r25_concise_full_order_renderer.tests.test_display import expected_block
            original, _ = expected_block()
            checked_old_block(before['n7_complete']['markdown'].splitlines(), original)
            emit('OLD_BLOCK', 'VERIFIED')
            for path,(raw,updated) in changes.items():
                require((ROOT/path).read_bytes()==raw,'WORKTREE_CHANGED_BEFORE_APPLY:'+path)
                applied.append(path)
                (ROOT/path).write_bytes(updated)
            git('diff','--check')
            after = observe(folder,'after')
            report['after'] = after
            verify_delta(before,after)
            report['focused'] = run_focused(folder)
            require(set(gt('diff','--name-only','HEAD').splitlines())==set(NAMES),'UNEXPECTED_TRACKED_CHANGE')
            require(not git('diff','--cached','--binary'),'UNEXPECTED_STAGING')
            require(all((ROOT/p).read_bytes()==new for p,(_,new) in changes.items()),'APPLIED_BYTES_CHANGED')
            git('diff','--check')
            report['gate']='PASS_PHASE179_R25_CONCISE_FULL_ORDER_RENDERER'
        emit('TRACKED_FILES_CHANGED',0 if args.dry_run else len(changes))
        emit('PRODUCTION_FILES_CHANGED',0 if args.dry_run else 1)
        emit('HISTORICAL_TEST_FILES_CHANGED',0 if args.dry_run else 1)
        emit('NEW_MATH_RULES',0)
        emit('NEW_GIVEN_COUNT',0)
        emit('NEW_PUBLIC_RULES',0)
    except Exception as exc:
        report.update(gate='FAIL_PHASE179_R25',error=repr(exc),traceback=traceback.format_exc())
        emit('ERROR',repr(exc))
        restored = []
        for path in reversed(applied):
            raw,updated = changes[path]
            if (ROOT/path).read_bytes()==updated:
                (ROOT/path).write_bytes(raw)
                restored.append(path)
            else:
                emit('MANUAL_REVIEW_REQUIRED',path)
        report['restored']=restored
        emit('ROLLBACK_FILES',len(restored))
    store(folder/'report.json',report)
    emit('REPORT',folder/'report.json')
    emit('FULL_PYTEST','NOT_RUN')
    emit('GATE',report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__=='__main__':
    raise SystemExit(main())
