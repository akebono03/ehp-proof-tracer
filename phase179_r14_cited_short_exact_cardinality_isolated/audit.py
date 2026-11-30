"""Read-only R14 preflight, isolated tests, and unchanged public frontier audit."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path(__file__).resolve().parent.name
HEAD = '8beada5fcdf4336a9a5745e0bedd261743a6afb5'
PINS = {
    'sources/toda/Toda_05_2.tex':'579661138928499ba04a51327f686d9b971b5314',
    'phase163_r4_r94_output/manifest.json':'8f6fc9bdcb28e7eb038d2a01cedcbbbcc2bc2457',
    'phase165_r52_r9_shared_math.py':'d8777b8462a6cf94ec8f3eb6b468c183fc7a246d',
    'phase165_r3_recursive_search.py':'34c63d520eb102d0d1e6340148f9b7a1dd9eaace',
    'phase171_r2j_r4_r5_short_exact_sequence/source.py':'6d3fea495910e836568d76309dcc91dc463ee001',
    'phase171_r2j_r4_r6_middle_cardinality/source.py':'5df4d3e247d1e3f9a578dd4fc9e7434c3d3f62eb',
    'phase171_r2j_r4_r9_r8_public_cardinality/source.py':'679e871a3fc4a554f55d900621d3849b92645e9e',
    'phase171_r2j_r4_r6_middle_cardinality/tests/test_audit.py':'d9ffa7934e6c13259fbade74812b8c321c9264b4',
    'phase171_r2j_r4_r9_r8_public_cardinality/tests/test_audit.py':'ce889cb80d3e0ed05fdef0b721b56713d7662b84',
    'phase169_r10e4_ordered_db_prior/db_prior.py':'2ff19f92e10608f210fdb5fd3718f9ef9c71d91d',
    'phase169_r10e2_unpositioned_citation/source_first.py':'b91b97a74d65b843fa8f9c19ffd082f684e461a7',
    'phase174_r3_r7_r35_isolated_cyclic_delta_kernel/rule.py':'fac88c852cd4c18e8d013e3dc12ab95ad57d7b03',
    'phase175_r4r10_cited_58_prop25_public/source.py':'b5162bdaac25e4578973816290207379734229f6',
    'phase176_r3r48_cited_finite_delta_kernel/rule.py':'86cc4a468ffd4601337bbef589a37fa46b449263',
    'phase177_r15_finite_cyclic_delta_injective_public/provider.py':'d22833c2ee5ad7c54c7690436e608e225c61a6e0',
    'phase178_r7_finite_group_cardinality_public/provider.py':'51b616d49ffed46d0589406a7e3856fed45c29b4',
    'phase179_r12_lemma514_source_isolated/source.py':'474bc8e3a23b3fa7b1bd3a8843a9f86549b6748c',
    'phase179_r13_lemma514_public_source/tests/test_public.py':'30bc8336a3e62b82c9bc121cd79b356a7968273d',
    'phase179_r11_lemma513_public_completion/tests/test_public.py':'f147907c27e4c96042a8cf11719a80baf77cb764',
    'phase179_r1_source_first_audit/audit.py':'8bc6a616e466803836623fd20b5a5a9f4b9ae201',
    'phase178_r1_k6_source_first_audit/audit.py':'4990d6ab37de46860a375d4d7a17207ed2daeb05',
    'phase176_r3r46r1_prior_group_availability/pytest_runner.py':'d1837d266f4a288dacc7ccbfa70671f537600b76',
    'data/sphere.csv':'b7e98a4469e0dcf2c5ea16691a7225951fd36395',
    'data/HyoujiGen.csv':'26f33db0c83ba7f151433583fe861598399cbe6a',
}
TESTS = (
    PACKAGE+'/tests/test_source_contract.py',
    PACKAGE+'/tests/test_source_and_rule.py',
    'phase179_r13_lemma514_public_source/tests/test_public.py',
    'phase179_r11_lemma513_public_completion/tests/test_public.py',
)


def require(condition,message):
    if not condition:
        raise RuntimeError(message)


def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT)


def gt(*args):
    return os.fsdecode(git(*args)).strip()


def emit(key,value):
    print('PHASE179_R14_'+key+'='+str(value),flush=True)


def snapshot():
    return (git('status','--porcelain','-z'),git('diff','--binary','HEAD'),
            git('diff','--cached','--binary'))


def store(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def preflight():
    require(Path(gt('rev-parse','--show-toplevel')).resolve()==ROOT,'WRONG_ROOT')
    require(gt('branch','--show-current')=='develop','DEVELOP_REQUIRED')
    require(gt('rev-parse','HEAD')==gt('rev-parse','origin/develop')==HEAD,'REVIEWED_HEAD_REQUIRED:'+HEAD)
    require(not git('status','--porcelain','--untracked-files=no'),'TRACKED_WORKTREE_NOT_CLEAN')
    require(not os.environ.get('PYTEST_ADDOPTS','').strip(),'PYTEST_ADDOPTS_REQUIRES_REVIEW')
    untracked = [os.fsdecode(p) for p in git('ls-files','--others','--exclude-standard','-z').split(b'\0') if p]
    require(all(p.startswith(PACKAGE+'/') for p in untracked),'UNRELATED_UNTRACKED_FILES')
    from phase175_r4r10_cited_58_prop25_public.source import git_blob_sha
    for path,pin in PINS.items():
        raw=(ROOT/path).read_bytes()
        lf=raw.replace(b'\r\n',b'\n')
        require(gt('rev-parse','HEAD:'+path)==pin and pin in
                {git_blob_sha(v) for v in (raw,lf,lf.replace(b'\n',b'\r\n'))},'SOURCE_PIN_CHANGED:'+path)
    for path in (ROOT/PACKAGE).rglob('*.py'):
        compile(path.read_bytes(),str(path),'exec')
    require(all((ROOT/p).is_file() for p in TESTS),'TEST_MISSING')
    git('diff','--check')
    from phase176_r3r46r1_prior_group_availability.pytest_runner import canonical_hopf_modules
    canonical_hopf_modules()
    from .source import ASSERTION_IDS, CHAPTER, build_cited_514_source
    from .source_contract import REFERENCE_ID, verify_clause
    bridge=build_cited_514_source()
    ref=bridge.registry.reference(REFERENCE_ID)
    line,_=verify_clause((ROOT/CHAPTER).read_text(encoding='utf-8-sig'))
    require(line==1777 and ref.publication_position==10300,'SOURCE_IDENTITY_CHANGED')
    require(tuple(l.assertion_id for l in bridge.proof_links)==ASSERTION_IDS,'SOURCE_LEAF_INVENTORY_CHANGED')
    emit('SOURCE_PINS','VERIFIED')
    emit('EQUATION_LINE',line)
    emit('PUBLICATION_POSITION',ref.publication_position)
    return {'equation_line':line,'publication_position':ref.publication_position,'given_count':len(bridge.proof_links)}


def run_focused(folder):
    results=[]
    for i,test in enumerate(TESTS,1):
        emit('TEST_GROUP',test)
        command=[sys.executable,'-B','-m','phase176_r3r46r1_prior_group_availability.pytest_runner',test]
        log=folder/('focused_%02d.txt'%i)
        with log.open('w',encoding='utf-8') as stream:
            proc=subprocess.run(command,cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,timeout=240)
        print(log.read_text(encoding='utf-8',errors='replace'),flush=True)
        results.append({'path':test,'exit_code':proc.returncode,'log':str(log)})
        require(proc.returncode==0,'FOCUSED_PYTEST_FAILED:'+test)
    return results


def observe_public(folder):
    """Verify that this isolated package has not changed the R13 Web frontier."""
    from phase179_r1_source_first_audit.audit import observe
    row=observe(6,7)
    store(folder/'n6_k7_public.json',row)
    require(row['status']=='search_failed' and row['web_key']=='generic-partial-proof'
            and row['open_goal_count']==4 and row['proven_step_count']==0
            and row['target_given_count']==0 and not row['trust_verified'],'R13_PUBLIC_FRONTIER_CHANGED')
    frontier=[f for f in row['frontier'] if f['goal']['type']=='FiniteGroupCardinality']
    require(len(frontier)==1 and frontier[0]['observed_options']
            and all(not v['options'] for v in frontier[0]['observed_options']), 'R13_CARDINALITY_FRONTIER_CHANGED')
    emit('PUBLIC_FRONTIER','UNCHANGED')
    return {'status':row['status'],'open_goal_count':row['open_goal_count'],
            'cardinality_options':0,'target_given_count':row['target_given_count']}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run',action='store_true')
    args=parser.parse_args()
    base=Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir())/'EHPProofTracerAudit'/PACKAGE
    base.mkdir(parents=True,exist_ok=True)
    folder=Path(tempfile.mkdtemp(prefix='attempt_',dir=base))
    report={'gate':'FAIL_PHASE179_R14','head':HEAD,'dry_run':args.dry_run,
            'full_pytest':'NOT_RUN','public_provider_changed':False,'isolated_admission_routes':1}
    try:
        before=snapshot()
        report['source']=preflight()
        if args.dry_run:
            report['gate']='PASS_PHASE179_R14_DRYRUN'
        else:
            report['focused']=run_focused(folder)
            report['public_frontier']=observe_public(folder)
            report['gate']='PASS_PHASE179_R14_CITED_SHORT_EXACT_CARDINALITY_ISOLATED'
        require(snapshot()==before,'AUDIT_CHANGED_REPOSITORY')
        git('diff','--check')
    except Exception as exc:
        report.update(gate='FAIL_PHASE179_R14',error=repr(exc),traceback=traceback.format_exc())
        emit('ERROR',repr(exc))
    store(folder/'report.json',report)
    emit('REPORT',folder/'report.json')
    if report['gate']=='PASS_PHASE179_R14_CITED_SHORT_EXACT_CARDINALITY_ISOLATED':
        emit('ISOLATED_SEQUENCE_GIVEN_COUNT',2)
        emit('ISOLATED_CARDINALITY_N6',4)
        emit('ISOLATED_CARDINALITY_N7',8)
        emit('PUBLIC_NEW_GIVEN_COUNT',0)
        emit('TARGET_GROUP_GIVEN_COUNT',0)
        emit('CARDINALITY_GIVEN_COUNT',0)
        emit('PUBLIC_PROVIDER_CHANGED','NO')
    emit('FULL_PYTEST','NOT_RUN')
    emit('GATE',report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__=='__main__':
    raise SystemExit(main())
