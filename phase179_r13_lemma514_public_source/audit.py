"""R13: install the source connection, run focused tests, measure the actual Web frontier."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback

from .apply import ROOT, PACKAGE, HEAD, require, git, planned_changes, apply_changes

TESTS = (
    PACKAGE.name+'/tests/test_apply.py',
    PACKAGE.name+'/tests/test_public.py',
    'phase179_r12_lemma514_source_isolated/tests/test_source_contract.py',
    'phase179_r12_lemma514_source_isolated/tests/test_source.py',
    'phase179_r11_lemma513_public_completion/tests/test_public.py',
)


def emit(key, value):
    print('PHASE179_R13_'+key+'='+str(value),flush=True)


def snapshot():
    return (git('status','--porcelain','-z'),git('diff','--binary','HEAD'),git('diff','--cached','--binary'))


def store(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def run_focused(folder):
    results=[]
    for i,path in enumerate(TESTS,1):
        emit('TEST_GROUP',path)
        log=folder/('focused_%02d.txt'%i)
        command=[sys.executable,'-B','-m','phase176_r3r46r1_prior_group_availability.pytest_runner',path]
        with log.open('w',encoding='utf-8') as stream:
            proc=subprocess.run(command,cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,timeout=240)
        print(log.read_text(encoding='utf-8',errors='replace'),flush=True)
        results.append({'path':path,'exit_code':proc.returncode,'log':str(log)})
        require(proc.returncode==0,'FOCUSED_PYTEST_FAILED:'+path)
    return results


def measure(folder):
    from phase176_r3r46r1_prior_group_availability.pytest_runner import canonical_hopf_modules
    canonical_hopf_modules()
    from phase179_r1_source_first_audit.audit import observe
    from phase179_r12_lemma514_source_isolated.source import ASSERTION_IDS
    from .historical import without_lemma514_public_source
    with without_lemma514_public_source():
        prior5=observe(5,7)
        prior6=observe(6,7)
    store(folder/'n5_k7_before.json',prior5)
    store(folder/'n6_k7_before.json',prior6)
    current5=observe(5,7)
    store(folder/'n5_k7_after.json',current5)
    keys=('status','web_key','trust_verified','open_goal_count','target_given_count',
          'proven_step_count','conclusion','tree','references','model_citation_count','rendered_lines')
    require(all(prior5[k]==current5[k] for k in keys),'R11_PROOF_OR_DISPLAY_CHANGED')
    require(current5['status']=='complete' and current5['trust_verified'] and current5['open_goal_count']==current5['target_given_count']==0,'R11_PROOF_NOT_VERIFIED')
    require(current5['proven_step_count']==13 and current5['model_citation_count']==6,'R11_PROOF_COUNTS_CHANGED')
    emit('R11_PROOF_AND_DISPLAY','UNCHANGED')
    current6=observe(6,7)
    store(folder/'n6_k7_after.json',current6)
    def selected(row, key):
        return [s for s in row[key]['selected'] if s['assertion_id'].endswith(ASSERTION_IDS)]
    for key in ('source_inventory_original','source_inventory_screened'):
        require(not selected(prior6,key),'BASELINE_SOURCE_LEAK:'+key)
        rows=selected(current6,key)
        require(len(rows)==6 and all(r['locator']=='Lemma 5.14' and r['position']==10400 and r['origin']=='FIXED_STATEMENT' and len(r['given'])==1 for r in rows),'PUBLIC_SOURCE_NOT_AVAILABLE:'+key)
        require(not current6[key]['target_given'],'TARGET_GIVEN_PRESENT:'+key)
    require(current6['target_given_count']==0,'TARGET_GIVEN_PRESENT')
    emit('PUBLIC_SCREENED_GIVEN_COUNT',6)
    for phase,row in (('BEFORE',prior6),('AFTER',current6)):
        for key in ('status','web_key','trust_verified','open_goal_count','target_given_count','proven_step_count','model_citation_count'):
            emit('N6_K7_'+phase+'_'+key.upper(),row[key])
    for frontier in current6['frontier']:
        emit('FRONTIER',json.dumps(frontier,ensure_ascii=False))
    return {'r11':'UNCHANGED','n6_before':{k:prior6[k] for k in keys[:6]},
            'n6_after':{k:current6[k] for k in keys[:6]},'screened_given_count':6}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run',action='store_true')
    args=parser.parse_args()
    base=Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir())/'EHPProofTracerAudit'/PACKAGE.name
    base.mkdir(parents=True,exist_ok=True)
    folder=Path(tempfile.mkdtemp(prefix='attempt_',dir=base))
    report={'gate':'FAIL_PHASE179_R13','head':HEAD,'dry_run':args.dry_run,'full_pytest':'NOT_RUN','new_rules':0,'provider_changed':False}
    try:
        before=snapshot()
        changes=planned_changes()
        for path in PACKAGE.rglob('*.py'):
            compile(path.read_bytes(),str(path),'exec')
        require(all((ROOT/p).is_file() for p in TESTS),'TEST_FILE_MISSING')
        emit('SOURCE_PINS','VERIFIED')
        emit('CHANGED_FILE_COUNT',sum(old!=new for old,new in changes.values()))
        if args.dry_run:
            require(snapshot()==before,'DRYRUN_CHANGED_REPOSITORY')
            report['gate']='PASS_PHASE179_R13_DRYRUN'
        else:
            apply_changes(changes)
            patched=snapshot()
            report['focused']=run_focused(folder)
            report['measurement']=measure(folder)
            require(snapshot()==patched,'AUDIT_CHANGED_REPOSITORY')
            require(all(old==new for old,new in planned_changes().values()),'PATCH_CHANGED_DURING_AUDIT')
            git('diff','--check')
            report['gate']='PASS_PHASE179_R13_LEMMA514_PUBLIC_SOURCE'
    except Exception as exc:
        report.update(gate='FAIL_PHASE179_R13',error=repr(exc),traceback=traceback.format_exc())
        emit('ERROR',repr(exc))
    store(folder/'report.json',report)
    emit('REPORT',folder/'report.json')
    if report['gate']=='PASS_PHASE179_R13_LEMMA514_PUBLIC_SOURCE':
        emit('PUBLIC_NEW_GIVEN_COUNT',6)
        emit('TARGET_GROUP_GIVEN_COUNT',0)
        emit('NEW_RULES',0)
        emit('PROVIDER_CHANGED','NO')
    emit('FULL_PYTEST','NOT_RUN')
    emit('GATE',report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__=='__main__':
    raise SystemExit(main())
