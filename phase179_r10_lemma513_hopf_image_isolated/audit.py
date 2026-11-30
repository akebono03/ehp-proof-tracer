"""Read-only R10 registration audit with focused regression tests."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback

from phase178_r1_k6_source_first_audit import audit as common

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path(__file__).resolve().parent.name
HEAD = '7711c7d95ccf93fae2c4500fc17cc3797c1ef592'
PINS = {
    'sources/toda/Toda_05_2.tex':'579661138928499ba04a51327f686d9b971b5314',
    'phase163_r4_r94_output/manifest.json':'8f6fc9bdcb28e7eb038d2a01cedcbbbcc2bc2457',
    'phase165_r52_r9_shared_math.py':'be8e3f65be553799e0cf6ef86900f80145d6c552',
    'phase165_r3_recursive_search.py':'34c63d520eb102d0d1e6340148f9b7a1dd9eaace',
    'phase165_r52_r16_web_citation_gate.py':'d1138c0450f234b6da761902ed7358b6038a19c8',
    'phase166_r3b_publication_order_binding/phase166_r3b_publication_order_binding.py':'c1d96554b6b6e73c6fdd406a9da32d606a4280f9',
    'phase166_r3c_publication_order.py':'a752d913b5851f74de502c77a3dc93295d1e2012',
    'phase169_r10e2_unpositioned_citation/source_first.py':'b91b97a74d65b843fa8f9c19ffd082f684e461a7',
    'phase175_r4r10_cited_58_prop25_public/source.py':'b5162bdaac25e4578973816290207379734229f6',
    'phase176_r3r43r1_finite_cyclic_subgroup_lift_isolated/rule.py':'a2021644163c56cf20ff1899190f3f0330bd8275',
    'phase176_r3r43r1_finite_cyclic_subgroup_lift_isolated/tests/test_finite_cyclic_subgroup_lift.py':'70134b683729dd02b4dbeb998be41722f87180ba',
    'phase176_r3r48_cited_finite_delta_kernel/rule.py':'86cc4a468ffd4601337bbef589a37fa46b449263',
    'phase178_r16_toda513_isolated/source.py':'8253f312efdf7bf8d3ee0c18b4984193a0bf55e1',
    'phase178_r16_toda513_isolated/tests/test_source_contract.py':'2454846a7f0e98d58de38c95ac17d292f9c1e6b2',
    'phase179_r9_signed_multiple_kernel_public/tests/test_public.py':'a6a31071997b7ae11dd6ed3057f20f86f87fc071',
    'phase178_r1_k6_source_first_audit/audit.py':'4990d6ab37de46860a375d4d7a17207ed2daeb05',
    'toda_literature_statement_boundary.py':'72232c16224c78070ee5e3736a652706c8608c40',
    'unified_statement_registry.py':'be220ca9f95f20ef243ec295457912cd5ea99d0b',
    'data/sphere.csv':'b7e98a4469e0dcf2c5ea16691a7225951fd36395',
}
TESTS = (
    PACKAGE+'/tests/test_source.py',
    'phase176_r3r43r1_finite_cyclic_subgroup_lift_isolated/tests/test_finite_cyclic_subgroup_lift.py',
    'phase178_r16_toda513_isolated/tests/test_source_contract.py',
    'phase179_r9_signed_multiple_kernel_public/tests/test_public.py::test_actual_public_search_proves_kernel_only',
)
MARKERS = (
    'ISOLATED_GIVEN_COUNT=1','EXACT_TYPED_HOPF_IMAGE=VERIFIED',
    'SCREENED_EXACT_LOOKUP=VERIFIED','PUBLIC_SOURCE_COUNT=0',
    'EXISTING_LIFT_CITED_GIVEN=REJECTED_AS_EXPECTED',
)


def emit(key,value):
    print('PHASE179_R10_'+key+'='+str(value),flush=True)


def preflight():
    gt, require = common.git_text, common.require
    require(Path(gt('rev-parse','--show-toplevel')).resolve()==ROOT,'WRONG_ROOT')
    require(gt('branch','--show-current')=='develop','DEVELOP_REQUIRED')
    require(gt('rev-parse','HEAD')==gt('rev-parse','origin/develop')==HEAD,'REVIEWED_HEAD_REQUIRED:'+HEAD)
    require(not common.git('status','--porcelain','--untracked-files=no'),'TRACKED_WORKTREE_NOT_CLEAN')
    require(not os.environ.get('PYTEST_ADDOPTS','').strip(),'PYTEST_ADDOPTS_REQUIRES_REVIEW')
    for path,pin in PINS.items():
        require(gt('rev-parse','HEAD:'+path)==pin and common.blob_matches(ROOT/path,pin),'SOURCE_PIN_CHANGED:'+path)
    common.git('diff','--check')
    require(all((ROOT/p.split('::',1)[0]).is_file() for p in TESTS),'TEST_MISSING')
    for path in (ROOT/PACKAGE).rglob('*.py'):
        compile(path.read_bytes(),str(path),'exec')
    from .source import build_cited_lemma513_source, ASSERTION_ID
    from .source_contract import verify_clause
    bridge = build_cited_lemma513_source()
    link, = bridge.proof_links
    reference = bridge.registry.reference(bridge.registry.assertion(ASSERTION_ID).reference_id)
    line,_ = verify_clause((ROOT/'sources/toda/Toda_05_2.tex').read_text(encoding='utf-8-sig'))
    require(line==1717 and reference.publication_position==10200 and link.assertion_id==ASSERTION_ID,'SOURCE_IDENTITY_CHANGED')
    return {'lemma_line':line,'publication_position':reference.publication_position}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run',action='store_true')
    args=parser.parse_args()
    base=Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir())/'EHPProofTracerAudit'/PACKAGE
    base.mkdir(parents=True,exist_ok=True)
    folder=Path(tempfile.mkdtemp(prefix='attempt_',dir=base))
    report={'gate':'FAIL_PHASE179_R10','head':HEAD,'dry_run':args.dry_run,
            'new_rules':0,'isolated_given':1,'public_new_given':0,'full_pytest':'NOT_RUN'}
    try:
        before=common.snapshot()
        report['source']=preflight()
        emit('HEAD',HEAD)
        emit('LEMMA_LINE',report['source']['lemma_line'])
        emit('PUBLICATION_POSITION',report['source']['publication_position'])
        if args.dry_run:
            report['gate']='PASS_PHASE179_R10_DRYRUN'
        else:
            cmd=[sys.executable,'-B','-m','pytest','-q','-s','--import-mode=importlib','-p','no:cacheprovider',*TESTS]
            report['focused_command']=cmd
            with (folder/'focused_pytest.txt').open('w',encoding='utf-8') as log:
                proc=subprocess.run(cmd,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=240)
            output=(folder/'focused_pytest.txt').read_text(encoding='utf-8',errors='replace')
            print(output,flush=True)
            common.require(proc.returncode==0,'FOCUSED_PYTEST_FAILED')
            for marker in MARKERS:
                common.require('PHASE179_R10_'+marker in output,'MISSING_TEST_MARKER:'+marker)
            common.require('PHASE179_R9_PUBLIC_KERNEL=VERIFIED' in output and 'PHASE179_R9_HOPF_IMAGE=OPEN' in output,'PUBLIC_FRONTIER_CHANGED')
            report['public_frontier']='UNCHANGED'
            emit('PUBLIC_FRONTIER','UNCHANGED')
            report['gate']='PASS_PHASE179_R10_LEMMA513_HOPF_IMAGE_ISOLATED'
        common.require(common.snapshot()==before,'AUDIT_CHANGED_WORKTREE_OR_INDEX')
        common.git('diff','--check')
    except Exception as exc:
        report.update(gate='FAIL_PHASE179_R10',error=repr(exc),traceback=traceback.format_exc())
        emit('ERROR',repr(exc))
    common.store(folder/'report.json',report)
    emit('REPORT',folder/'report.json')
    emit('NEW_RULES',0)
    emit('ISOLATED_NEW_GIVEN',1)
    emit('PUBLIC_NEW_GIVEN',0)
    emit('TARGET_GROUP_GIVEN',0)
    emit('PROVIDER_CHANGED','NO')
    emit('FULL_PYTEST','NOT_RUN')
    emit('GATE',report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__=='__main__':
    raise SystemExit(main())
