"""Apply only the reviewed R15 connection and run isolated focused regression gates."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback

from .apply import HEAD, MERGE, HISTORICAL, PACKAGE, ROOT, SHARED, git, gt, plan, require, verify_pins, write_full_code

TESTS = (
    PACKAGE+'/tests/test_apply.py',
    'phase179_r14_cited_short_exact_cardinality_isolated/tests/test_source_contract.py',
    HISTORICAL,
    'phase179_r13_lemma514_public_source/tests/test_apply.py',
    'phase179_r13_lemma514_public_source/tests/test_public.py',
    'phase179_r11_lemma513_public_completion/tests/test_public.py',
    PACKAGE+'/tests/test_public.py',
)


def emit(key,value):
    print('PHASE179_R15_'+key+'='+str(value),flush=True)


def store(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def preflight():
    require(Path(gt('rev-parse','--show-toplevel')).resolve()==ROOT,'WRONG_ROOT')
    require(gt('branch','--show-current')=='develop','DEVELOP_REQUIRED')
    head=gt('rev-parse','HEAD')
    require(head==gt('rev-parse','origin/develop'),'LOCAL_REMOTE_HEAD_MISMATCH')
    require(head in (HEAD,MERGE),'REVIEWED_R14_HEAD_REQUIRED:'+HEAD)
    require(not git('status','--porcelain','--untracked-files=no'),'TRACKED_WORKTREE_NOT_CLEAN')
    require(not os.environ.get('PYTEST_ADDOPTS','').strip(),'PYTEST_ADDOPTS_REQUIRES_REVIEW')
    untracked=[os.fsdecode(p) for p in git('ls-files','--others','--exclude-standard','-z').split(b'\0') if p]
    require(all(p.startswith(PACKAGE+'/') for p in untracked),'UNRELATED_UNTRACKED_FILES')
    verify_pins()
    require(all((ROOT/p).is_file() for p in TESTS),'FOCUSED_TEST_MISSING')
    for path in (ROOT/PACKAGE).rglob('*.py'):
        compile(path.read_bytes(),str(path),'exec')
    git('diff','--check')
    emit('HEAD',head)
    emit('SOURCE_PINS','VERIFIED')
    return head


def run_focused(folder):
    records=[]
    for i,path in enumerate(TESTS,1):
        emit('TEST_GROUP',path)
        command=[sys.executable,'-B','-m','phase176_r3r46r1_prior_group_availability.pytest_runner',path]
        log=folder/('focused_%02d.txt'%i)
        with log.open('w',encoding='utf-8') as stream:
            proc=subprocess.run(command,cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,timeout=300)
        print(log.read_text(encoding='utf-8',errors='replace'),flush=True)
        records.append({'test':path,'exit_code':proc.returncode,'log':str(log)})
        require(proc.returncode==0,'FOCUSED_PYTEST_FAILED:'+path)
    return records


def observe(folder):
    from phase176_r3r46r1_prior_group_availability.pytest_runner import canonical_hopf_modules
    canonical_hopf_modules()
    from phase179_r1_source_first_audit.audit import observe as public_observe
    from phase179_r15_cited_short_exact_cardinality_public.historical import without_514_public_connection
    from phase179_r14_cited_short_exact_cardinality_isolated.rule import RULE_NAME
    with without_514_public_connection():
        before=public_observe(5,7)
    after=public_observe(5,7)
    store(folder/'r11_before.json',before)
    store(folder/'r11_after.json',after)
    for key in ('status','web_key','trust_verified','open_goal_count','target_given_count',
                'proven_step_count','conclusion','tree','references','model_citation_count','rendered_lines'):
        require(before[key]==after[key],'R11_REGRESSION:'+key)
    require(after['status']=='complete' and after['trust_verified'],'R11_NOT_VERIFIED')
    emit('R11_PROOF_AND_RENDERER','UNCHANGED')
    row=public_observe(6,7)
    store(folder/'n6_k7_public.json',row)
    require(row['status'] in ('partial','complete') and row['target_given_count']==0,'PUBLIC_SEARCH_INVALID')
    nodes=row['tree']['nodes']
    card_nodes=[n for n in nodes if n['conclusion']['type']=='FiniteGroupCardinality'
                and n['inference_rule']==RULE_NAME and n['rule']=='INFERENCE']
    require(len(card_nodes)==1,'CARDINALITY_ANCESTRY_MISSING_OR_AMBIGUOUS')
    card=card_nodes[0]
    require(len(card['premises'])==3,'CARDINALITY_PREMISE_COUNT_CHANGED')
    require(nodes[card['premises'][1]]['conclusion']['type']=='EHPShortExactSequence'
            and nodes[card['premises'][1]]['rule']=='GIVEN','SHORT_EXACT_GIVEN_MISSING')
    require(not any(g['goal']['type']=='FiniteGroupCardinality' and
                    g['goal']==card['conclusion'] for g in row['frontier']),'CARDINALITY_REMAINS_UNRESOLVED')
    emit('CARDINALITY_ANCESTRY','VERIFIED')
    emit('CARDINALITY_N6',4)
    emit('STATUS',row['status'])
    emit('WEB_KEY',row['web_key'])
    emit('TRUST_VERIFIED',row['trust_verified'])
    emit('OPEN_GOAL_COUNT',row['open_goal_count'])
    emit('PROVEN_STEP_COUNT',row['proven_step_count'])
    emit('TARGET_GROUP_GIVEN_COUNT',row['target_given_count'])
    for goal in row['frontier']:
        emit('NEXT_GOAL',json.dumps(goal,ensure_ascii=False))
    return row


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run',action='store_true')
    args=parser.parse_args()
    base=Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir())/'EHPProofTracerAudit'/PACKAGE
    base.mkdir(parents=True,exist_ok=True)
    folder=Path(tempfile.mkdtemp(prefix='attempt_',dir=base))
    report={'gate':'FAIL_PHASE179_R15','dry_run':args.dry_run,'full_pytest':'NOT_RUN','new_math_rules':0}
    changes={}
    applied=[]
    try:
        report['head']=preflight()
        changes=plan()
        write_full_code(changes,folder)
        emit('FULL_CODE',folder/'CODE_FULL_JA.md')
        emit('FULL_REPLACEMENTS',folder/'full')
        if args.dry_run:
            report['gate']='PASS_PHASE179_R15_DRYRUN'
        else:
            for path,(original,updated) in changes.items():
                require((ROOT/path).read_bytes()==original,'WORKTREE_CHANGED_BEFORE_APPLY:'+path)
                applied.append(path)
                (ROOT/path).write_bytes(updated)
            git('diff','--check')
            report['focused']=run_focused(folder)
            report['public_search']=observe(folder)
            require(set(gt('diff','--name-only').splitlines())=={SHARED,HISTORICAL},'UNEXPECTED_TRACKED_CHANGE')
            require(not git('diff','--cached','--name-only'),'UNEXPECTED_STAGED_CHANGE')
            require(all((ROOT/path).read_bytes()==updated for path,(_,updated) in changes.items()),'VALIDATION_CHANGED_FILES')
            git('diff','--check')
            report['gate']='PASS_PHASE179_R15_CITED_SHORT_EXACT_CARDINALITY_PUBLIC'
            emit('PUBLIC_SEQUENCE_GIVEN_COUNT',2)
            emit('PUBLICATION_POSITION',10300)
            emit('CARDINALITY_GIVEN_COUNT',0)
            emit('NEW_MATH_RULES',0)
    except Exception as exc:
        report.update(gate='FAIL_PHASE179_R15',error=repr(exc),traceback=traceback.format_exc())
        emit('ERROR',repr(exc))
        # Only restore our own exact outputs. Never overwrite a concurrent edit.
        restored=[]
        for path in reversed(applied):
            original,updated=changes[path]
            if (ROOT/path).read_bytes()==updated:
                (ROOT/path).write_bytes(original)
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
