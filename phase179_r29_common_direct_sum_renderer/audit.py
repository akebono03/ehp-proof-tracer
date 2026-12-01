"""Apply the R29 renderer only to the pinned R28 commit; rollback on failure."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback
import xml.etree.ElementTree as ET

from .apply import ROOT,PACKAGE,NAMES,HISTORICAL,normalize,plan,write_full_code

HEAD='5fee54d827eca04ad15de76f85649886f9e8c35a'
TESTS=(PACKAGE+'/tests/test_display.py',
       'phase179_r28_cited_direct_sum_public/tests/test_public.py',
       'phase179_r27_cited_direct_sum_isolated/tests/test_rule.py',
       'phase179_r25_concise_full_order_renderer/tests/test_display.py',
       'phase173_r4_r12_common_narrative/tests/test_projection.py')
CHECKED=('phase179_r27_cited_direct_sum_isolated/rule.py',
         'phase168_r3_41p13_trust_boundary/verification.py',
         'phase168_r3_3_proof_narrative_model.py',
         'phase168_r3_37c_reference_projection.py',
         'phase165_r52_r9_shared_math.py','data/sphere.csv',
         'sources/toda/Toda_04_2.tex','sources/toda/Toda_05_2.tex')


def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT)


def gt(*args):
    return git(*args).decode('utf-8').strip()


def require(condition,message):
    if not condition:
        raise RuntimeError(message)


def emit(key,value):
    print('PHASE179_R29_'+key+'='+str(value),flush=True)


def snapshot():
    return git('status','--porcelain','-z'),git('diff','--binary','HEAD'),git('diff','--cached','--binary')


def preflight():
    require(Path(gt('rev-parse','--show-toplevel')).resolve()==ROOT,'WRONG_ROOT')
    require(gt('branch','--show-current')=='develop','DEVELOP_REQUIRED')
    require(gt('rev-parse','HEAD')==gt('rev-parse','origin/develop')==HEAD,'REVIEWED_HEAD_REQUIRED:'+HEAD)
    require(not git('status','--porcelain','--untracked-files=no'),'TRACKED_WORKTREE_NOT_CLEAN')
    require(not os.environ.get('PYTEST_ADDOPTS','').strip(),'PYTEST_ADDOPTS_REQUIRES_REVIEW')
    untracked=[os.fsdecode(p) for p in git('ls-files','--others','--exclude-standard','-z').split(b'\0') if p]
    require(all(p.startswith(PACKAGE+'/') for p in untracked),'UNRELATED_UNTRACKED_FILES')
    for path in CHECKED+NAMES:
        require(normalize((ROOT/path).read_bytes())==normalize(git('show','HEAD:'+path)),'WORKTREE_CHANGED:'+path)
    for path in (ROOT/PACKAGE).rglob('*.py'):
        compile(path.read_bytes(),str(path),'exec')
    require(all((ROOT/path).is_file() for path in TESTS),'FOCUSED_TEST_MISSING')
    git('diff','--check')


def measure(folder):
    from phase176_r3r46r1_prior_group_availability.pytest_runner import canonical_hopf_modules
    canonical_hopf_modules()
    from .tests.test_display import capture, verify_display
    row,context,result,model,view = capture(8,7)
    output=verify_display(row,context,result,model,view)
    for key in ('status','web_key','trust_verified','open_goal_count','target_given_count','model_citation_count'):
        emit('N8_'+key.upper(),row[key])
    emit('N8_ROOT_STEPS',5)
    emit('N8_DIRECT_SUM_DISPLAY','VERIFIED')
    (folder/'n8_public.json').write_text(json.dumps(row,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (folder/'n8_narrative.md').write_text(output,encoding='utf-8')


def verify_historical_baseline(folder):
    """Run the untouched historical suite; allow precisely the reported old assertion failure."""
    xml = folder/'historical_baseline.xml'
    log = folder/'historical_baseline.txt'
    code = (
        'import sys; '
        'from phase176_r3r46r1_prior_group_availability.pytest_runner import canonical_hopf_modules; '
        'canonical_hopf_modules(); import pytest; '
        'raise SystemExit(pytest.main(["-q", "-p", "no:cacheprovider", "--import-mode=importlib", '
        'sys.argv[1], "--junitxml="+sys.argv[2]]))'
    )
    emit('HISTORICAL_BASELINE_TEST_GROUP',HISTORICAL)
    with log.open('w',encoding='utf-8') as stream:
        proc=subprocess.run([sys.executable,'-B','-c',code,HISTORICAL,str(xml)],
                            cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,timeout=600)
    print(log.read_text(encoding='utf-8',errors='replace'),flush=True)
    require(proc.returncode==1 and xml.is_file(),'HISTORICAL_BASELINE_NOT_EXPECTED_FAILURE')
    cases=ET.parse(xml).getroot().findall('.//testcase')
    bad=[c for c in cases if c.find('failure') is not None]
    require(len(cases)==7 and len(bad)==1 and not any(c.find('error') is not None or
            c.find('skipped') is not None for c in cases),'HISTORICAL_BASELINE_UNEXPECTED_COUNTS')
    failure=bad[0].find('failure')
    require(bad[0].get('name')=='test_common_projector_uses_proven_model_sources[11]'
            and "assert 'Proposition 4.4' in" in (failure.get('message','')+' '+(failure.text or '')),
            'HISTORICAL_BASELINE_DIFFERENT_FAILURE')
    emit('HISTORICAL_BASELINE','VERIFIED_6_PASS_1_EXPECTED_FAIL_BEFORE_R29')
    return {'test':HISTORICAL,'passed':6,'expected_failure':bad[0].get('name'),'log':str(log)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run',action='store_true')
    parser.add_argument('--measure',type=Path)
    args=parser.parse_args()
    if args.measure is not None:
        measure(args.measure)
        return 0
    base=Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir())/'EHPProofTracerAudit'/PACKAGE
    base.mkdir(parents=True,exist_ok=True)
    folder=Path(tempfile.mkdtemp(prefix='attempt_',dir=base))
    report={'head':HEAD,'gate':'FAIL_PHASE179_R29','full_pytest':'NOT_RUN'}
    changes={}
    applied=False
    try:
        before=snapshot()
        preflight()
        changes=plan()
        require(set(changes)==set(NAMES),'CHANGE_SCOPE_MISMATCH')
        write_full_code(changes,folder)
        emit('FULL_CHANGED_FUNCTIONS',folder/'CHANGED_FUNCTIONS_FULL_JA.md')
        if args.dry_run:
            require(snapshot()==before,'DRYRUN_CHANGED_REPOSITORY')
            report['gate']='PASS_PHASE179_R29_DRYRUN'
        else:
            report['historical_baseline']=verify_historical_baseline(folder)
            require(snapshot()==before,'BASELINE_CHANGED_REPOSITORY')
            applied=True
            for path,(_,updated) in changes.items():
                (ROOT/path).write_bytes(updated)
            subprocess.run([sys.executable,'-B','-m',PACKAGE+'.audit','--measure',str(folder)],cwd=ROOT,check=True,timeout=600)
            for i,path in enumerate(TESTS,1):
                emit('TEST_GROUP',path)
                log=folder/f'focused_{i:02d}.txt'
                with log.open('w',encoding='utf-8') as stream:
                    proc=subprocess.run([sys.executable,'-B','-m','phase176_r3r46r1_prior_group_availability.pytest_runner',path],cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,timeout=600)
                print(log.read_text(encoding='utf-8',errors='replace'),flush=True)
                require(proc.returncode==0,'FOCUSED_PYTEST_FAILED:'+path)
            require(set(gt('diff','--name-only','HEAD').splitlines())==set(NAMES),'CHANGE_SCOPE_MISMATCH')
            require(not git('diff','--cached','--binary'),'UNEXPECTED_STAGING')
            require(all((ROOT/path).read_bytes()==updated for path,(_,updated) in changes.items()),'APPLIED_BYTES_CHANGED')
            git('diff','--check')
            report['gate']='PASS_PHASE179_R29_COMMON_DIRECT_SUM_RENDERER'
        emit('PRODUCTION_FILES_CHANGED',0 if args.dry_run else 1)
        emit('HISTORICAL_TEST_FILES_CHANGED',0 if args.dry_run else 1)
        emit('NEW_MATH_RULES',0)
        emit('NEW_GIVEN_COUNT',0)
        emit('NEW_PUBLIC_PROPOSERS',0)
    except Exception as exc:
        report.update(error=repr(exc),traceback=traceback.format_exc())
        emit('ERROR',repr(exc))
        if applied:
            for path,(original,_) in changes.items():
                (ROOT/path).write_bytes(original)
            report['rolled_back']=snapshot()==before
            emit('ROLLBACK','VERIFIED' if report['rolled_back'] else 'REQUIRES_REVIEW')
    (folder/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    emit('REPORT',folder/'report.json')
    emit('FULL_PYTEST','NOT_RUN')
    emit('GATE',report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__=='__main__':
    raise SystemExit(main())
