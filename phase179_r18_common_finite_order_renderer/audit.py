"""Apply only R18 display hooks; compare real public search before/after."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback

from .apply import HEAD, NAMES, PACKAGE, ROOT, git, gt, plan, require, verify_pins, write_full_code

TESTS = (
    PACKAGE+'/tests/test_apply.py',
    PACKAGE+'/tests/test_display.py',
    'phase171_r20r12_verified_cyclic_narrative/tests/test_projection.py',
    'phase179_r3r1_hopf_reference_display/tests/test_display.py',
    'phase179_r6r1_common_renderer_refinement/tests/test_display.py',
    'phase179_r11_lemma513_public_completion/tests/test_public.py',
    'phase179_r17_cited_short_exact_nonzero_public/tests/test_public.py',
)
CASES = ('n6_complete', 'n6_historical_partial', 'n5_regression')


def emit(key, value):
    print('PHASE179_R18_'+key+'='+str(value), flush=True)


def store(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


def preflight():
    require(Path(gt('rev-parse', '--show-toplevel')).resolve() == ROOT, 'WRONG_ROOT')
    require(gt('branch','--show-current') == 'develop', 'DEVELOP_REQUIRED')
    require(gt('rev-parse','HEAD') == gt('rev-parse','origin/develop') == HEAD,
            'REVIEWED_R17_HEAD_REQUIRED:'+HEAD)
    require(not git('status','--porcelain','--untracked-files=no'), 'TRACKED_WORKTREE_NOT_CLEAN')
    require(not os.environ.get('PYTEST_ADDOPTS','').strip(), 'PYTEST_ADDOPTS_REQUIRES_REVIEW')
    untracked = [os.fsdecode(p) for p in git('ls-files','--others','--exclude-standard','-z').split(b'\0') if p]
    require(all(p.startswith(PACKAGE+'/') for p in untracked), 'UNRELATED_UNTRACKED_FILES')
    verify_pins()
    for path in (ROOT/PACKAGE).rglob('*.py'):
        compile(path.read_bytes(), str(path), 'exec')
    require(all((ROOT/p).is_file() for p in TESTS), 'FOCUSED_TEST_MISSING')
    git('diff','--check')
    emit('HEAD',HEAD)
    emit('SOURCE_PINS','VERIFIED')


def worker(case, output):
    from phase176_r3r46r1_prior_group_availability.pytest_runner import canonical_hopf_modules
    canonical_hopf_modules()
    from phase179_r17_cited_short_exact_nonzero_public.historical import without_r16_public_connection
    from phase179_r17_cited_short_exact_nonzero_public.tests.test_public import verify_completed_ancestry
    from .tests.test_display import capture_model, citation_identity, math_values
    from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown

    if case == 'n6_historical_partial':
        with without_r16_public_connection():
            row, context, result, model, view = capture_model(6, 7)
        require(row['status']=='partial' and row['open_goal_count']==5
                and row['proven_step_count']==4 and not row['trust_verified'], 'HISTORICAL_FRONTIER_CHANGED')
        counts = None
    else:
        n = 6 if case == 'n6_complete' else 5
        row, context, result, model, view = capture_model(n, 7)
        require(row['status']=='complete' and row['trust_verified'] and row['open_goal_count']==0,
                'COMPLETE_PROOF_CHANGED:'+case)
        counts = verify_completed_ancestry(row, context, result) if n == 6 else None
        if counts is not None:
            require(counts['root_ancestry_count']==11 and counts['given_count']==4
                    and counts['inference_count']==7, 'R17_ROOT_COUNTS_CHANGED')
    require(row['target_given_count']==0,'TARGET_GIVEN_PRESENT')
    data = {
        'search': row, 'root_counts': counts,
        'citation_identity': citation_identity(model),
        'step_citation_numbers': model.step_citation_numbers,
        'citation_bodies': tuple(c.statement_bodies for c in model.citations),
        'markdown': render_model_backed_narrative_markdown(result, model),
        'math_values': math_values(view.rendered_lines),
        'view_conclusion': view.conclusion_latex,
        'view_steps': [(s.depth,s.statement_latex,s.fallback_type_name,s.rule_name,s.role_name)
                       for s in view.steps],
    }
    store(output, data)
    return 0


def observe(folder, label):
    rows = {}
    for case in CASES:
        path = folder/(label+'_'+case+'.json')
        emit('OBSERVE',label+':'+case)
        command = [sys.executable,'-B','-m',PACKAGE+'.audit','--worker',case,'--output',str(path)]
        subprocess.run(command,cwd=ROOT,check=True,timeout=300)
        rows[case] = json.loads(path.read_text(encoding='utf-8'))
    return rows


def verify_delta(before, after):
    for case in CASES:
        old, new = before[case], after[case]
        a, b = old['search'], new['search']
        require(set(a)==set(b),'SEARCH_KEYS_CHANGED:'+case)
        for key in a:
            if key != 'rendered_lines':
                require(a[key]==b[key], 'SEARCH_CHANGED:'+case+':'+key)
        for key in ('root_counts','citation_identity','step_citation_numbers','view_conclusion'):
            require(old[key]==new[key],'MODEL_IDENTITY_CHANGED:'+case+':'+key)
        # Trace statements may gain TeX; the number, roles and rules may not change.
        require(len(old['view_steps'])==len(new['view_steps']), 'VIEW_STEP_COUNT_CHANGED:'+case)
        for prior, current in zip(old['view_steps'],new['view_steps']):
            require(prior[0]==current[0] and prior[3:]==current[3:], 'VIEW_STEP_ROLE_CHANGED:'+case)
            if prior[2] not in ('EHPShortExactSequence','FiniteGroupCardinality','NonZeroGroupElement','FiniteElementOrder'):
                require(prior==current,'UNRELATED_VIEW_STEP_CHANGED:'+case)
        if case == 'n5_regression':
            require(old==new,'R11_RENDERER_REGRESSION')
        else:
            require(old['markdown']!=new['markdown'],'EXPECTED_DISPLAY_CHANGE_MISSING:'+case)
    emit('PROOF_TREES_AND_SEARCH_ORDER','UNCHANGED')
    emit('CITATION_IDENTITIES_AND_NUMBERS','UNCHANGED')
    emit('R11_PROOF_AND_RENDERER','UNCHANGED')
    row = after['n6_complete']['search']
    for key in ('status','web_key','trust_verified','open_goal_count','target_given_count',
                'proven_step_count','model_citation_count'):
        emit(key.upper(),row[key])
    for line in row['rendered_lines']:
        emit('WEB_LINE',line)
    print(after['n6_complete']['markdown'],flush=True)
    print(after['n6_historical_partial']['markdown'],flush=True)


def run_focused(folder):
    records=[]
    for index,path in enumerate(TESTS,1):
        emit('TEST_GROUP',path)
        command=[sys.executable,'-B','-m','phase176_r3r46r1_prior_group_availability.pytest_runner',path]
        log=folder/('focused_%02d.txt'%index)
        with log.open('w',encoding='utf-8') as stream:
            proc=subprocess.run(command,cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,timeout=300)
        print(log.read_text(encoding='utf-8',errors='replace'),flush=True)
        records.append({'test':path,'exit_code':proc.returncode,'log':str(log)})
        require(proc.returncode==0,'FOCUSED_PYTEST_FAILED:'+path)
    return records


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run',action='store_true')
    parser.add_argument('--worker',choices=CASES)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    if args.worker is not None:
        require(args.output is not None,'OUTPUT_REQUIRED')
        return worker(args.worker,args.output)
    base=Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir())/'EHPProofTracerAudit'/PACKAGE
    base.mkdir(parents=True,exist_ok=True)
    folder=Path(tempfile.mkdtemp(prefix='attempt_',dir=base))
    report={'gate':'FAIL_PHASE179_R18','dry_run':args.dry_run,'head':HEAD,'full_pytest':'NOT_RUN'}
    changes={}
    applied=[]
    try:
        preflight()
        changes=plan()
        write_full_code(changes,folder)
        emit('FULL_CODE',folder/'CODE_FULL_JA.md')
        emit('FULL_REPLACEMENTS',folder/'full')
        if args.dry_run:
            report['gate']='PASS_PHASE179_R18_DRYRUN'
        else:
            before=observe(folder,'before')
            for path,(raw,updated) in changes.items():
                require((ROOT/path).read_bytes()==raw,'WORKTREE_CHANGED_BEFORE_APPLY:'+path)
                applied.append(path)
                (ROOT/path).write_bytes(updated)
            git('diff','--check')
            report['focused']=run_focused(folder)
            after=observe(folder,'after')
            verify_delta(before,after)
            report['search_before']=before
            report['search_after']=after
            require(set(gt('diff','--name-only').splitlines())==set(NAMES),'UNEXPECTED_TRACKED_CHANGE')
            require(not git('diff','--cached','--name-only'),'UNEXPECTED_STAGED_CHANGE')
            require(all((ROOT/path).read_bytes()==updated for path,(_,updated) in changes.items()),'VALIDATION_CHANGED_FILES')
            git('diff','--check')
            report['gate']='PASS_PHASE179_R18_COMMON_FINITE_ORDER_RENDERER'
            emit('SHORT_EXACT_REFERENCE_AND_BODY','VERIFIED')
            emit('CARDINALITY_NONZERO_ORDER_DISPLAY','VERIFIED')
            emit('PARTIAL_GOAL_MATH','VERIFIED')
            emit('NEW_MATH_RULES',0)
            emit('NEW_GIVEN_COUNT',0)
    except Exception as exc:
        report.update(gate='FAIL_PHASE179_R18',error=repr(exc),traceback=traceback.format_exc())
        emit('ERROR',repr(exc))
        restored=[]
        for path in reversed(applied):
            raw,updated=changes[path]
            if (ROOT/path).read_bytes()==updated:
                (ROOT/path).write_bytes(raw)
                restored.append(path)
            else:
                emit('MANUAL_REVIEW_REQUIRED',path)
        report['restored']=restored
    store(folder/'report.json',report)
    emit('REPORT',folder/'report.json')
    emit('FULL_PYTEST','NOT_RUN')
    emit('GATE',report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__=='__main__':
    raise SystemExit(main())
