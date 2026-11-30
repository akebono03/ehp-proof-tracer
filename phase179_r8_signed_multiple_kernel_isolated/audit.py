"""Read-only R8 audit: isolated rule replay and unchanged public frontier."""
from __future__ import annotations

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
HEAD = '3ec54d13e9c173c574f788ab9b72af7317be02b0'
PINS = {
    'phase165_r52_r9_shared_math.py': '12da77deb35b850ac5b5c7d43ab5af52d1fad6dc',
    'phase165_r55_nk_only_goal.py': 'e436879f578148fe5c30f5a34974bea3425108b2',
    'phase176_r3r48_cited_finite_delta_kernel/rule.py': '86cc4a468ffd4601337bbef589a37fa46b449263',
    'phase176_r3r48_cited_finite_delta_kernel/provider.py': '93c39c235ea1d1fd3b6b29e6440ea3027ab22b64',
    'phase176_r3r48_cited_finite_delta_kernel/tests/test_rule.py': '70a8369b3550f4d71db06088e5fe39756142f5bf',
    'phase174_r3_r7_r32_lower_delta_kernel_audit/kernel_contract.py': 'c2357859b00ed0b446bac7a060a6d0c134fc7de5',
    'phase174_r3_r7_r35_isolated_cyclic_delta_kernel/rule.py': 'fac88c852cd4c18e8d013e3dc12ab95ad57d7b03',
    'phase169_r10e4_ordered_db_prior/db_prior.py': '2ff19f92e10608f210fdb5fd3718f9ef9c71d91d',
    'phase178_r16_toda513_isolated/source.py': '8253f312efdf7bf8d3ee0c18b4984193a0bf55e1',
    'phase178_r16_toda513_isolated/source_contract.py': '8e6aa8beac6bc3c5f490f64b262aaa83d33a829b',
    'phase178_r16r2_toda513_public/tests/test_public.py': '899921187c460276f3089bd3b2a80621a06139b3',
    'phase178_r17_finite_cyclic_quotient_isolated/rule.py': 'd743fda8b347910fe0d7ab6873d35f68973bcbf4',
    'phase178_r17_finite_cyclic_quotient_isolated/tests/test_rule.py': 'abd744232ca7c4de0656d13105d3fd5e1e5bf238',
    'phase179_r7_finite_cyclic_source_first_audit/audit.py': 'fabb76036bb7323c27ee1667e415e587a4b716c9',
    'phase179_r7_finite_cyclic_source_first_audit/tests/test_audit.py': '40da5abe7e5d5277c4d21d620006b8786d89ee20',
    'phase178_r1_k6_source_first_audit/audit.py': '4990d6ab37de46860a375d4d7a17207ed2daeb05',
    'phase179_r1_source_first_audit/audit.py': '8bc6a616e466803836623fd20b5a5a9f4b9ae201',
    'phase165_r12_r2_quotient_rules.py': '2b3e8e0449382e9245ee22f08501e9cede0a5b59',
    'phase165_r12_r5_structure_bridge.py': '4067bf1b2cc4114359c2d1a104d17ba874122060',
    'expression.py': '7f7cd97468cd753643369f54774ee9892968c345',
    'homotopy_groups.py': '883faf1b4a067485c9127f14dbb575aaa195960e',
    'proof.py': '2eb683053eaf7146bd89afbc581a386af08b8060',
    'toda_rules.py': '77f4159644f10eff65a79f6e528cf7b471c6ddc9',
    'data/sphere.csv': 'b7e98a4469e0dcf2c5ea16691a7225951fd36395',
    'sources/toda/Toda_05_2.tex': '579661138928499ba04a51327f686d9b971b5314',
}
TESTS = (
    PACKAGE + '/tests/test_rule.py',
    'phase176_r3r48_cited_finite_delta_kernel/tests/test_rule.py::test_generic_typed_inputs',
    'phase176_r3r48_cited_finite_delta_kernel/tests/test_rule.py::test_public_candidate_and_verified_ancestry',
    'phase178_r16r2_toda513_public/tests/test_public.py::test_derived_group_screen_and_exact_lookup',
    'phase178_r17_finite_cyclic_quotient_isolated/tests/test_rule.py::test_general_quotient_replays',
    'phase179_r7_finite_cyclic_source_first_audit/tests/test_audit.py',
)


def emit(key, value):
    print('PHASE179_R8_' + key + '=' + str(value), flush=True)


def preflight():
    gt, require = common.git_text, common.require
    require(Path(gt('rev-parse','--show-toplevel')).resolve() == ROOT, 'WRONG_ROOT')
    require(gt('branch','--show-current') == 'develop', 'DEVELOP_REQUIRED')
    require(gt('rev-parse','HEAD') == gt('rev-parse','origin/develop') == HEAD,
            'REVIEWED_HEAD_REQUIRED:' + HEAD)
    require(not common.git('status','--porcelain','--untracked-files=no'), 'TRACKED_WORKTREE_NOT_CLEAN')
    require(not os.environ.get('PYTEST_ADDOPTS','').strip(), 'PYTEST_ADDOPTS_REQUIRES_REVIEW')
    for path,pin in PINS.items():
        require(gt('rev-parse','HEAD:'+path) == pin and common.blob_matches(ROOT/path,pin),
                'SOURCE_PIN_CHANGED:'+path)
    common.git('diff','--check')
    require(all((ROOT/p.split('::',1)[0]).is_file() for p in TESTS),'TEST_MISSING')
    for p in (ROOT/PACKAGE).rglob('*.py'):
        compile(p.read_bytes(),str(p),'exec')
    from phase178_r16_toda513_isolated.source_contract import verify_clause
    return verify_clause((ROOT/'sources/toda/Toda_05_2.tex').read_text(encoding='utf-8-sig'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run',action='store_true')
    args = parser.parse_args()
    base = Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir())/'EHPProofTracerAudit'/PACKAGE
    base.mkdir(parents=True,exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix='attempt_',dir=base))
    report = {'gate':'FAIL_PHASE179_R8','head':HEAD,'dry_run':args.dry_run,
              'new_rules':1,'new_given':0,'provider_changed':False,'full_pytest':'NOT_RUN'}
    try:
        before = common.snapshot()
        report['equation_513_line'] = preflight()
        emit('HEAD',HEAD)
        emit('EQUATION_513_LINE',report['equation_513_line'])
        if args.dry_run:
            report['gate'] = 'PASS_PHASE179_R8_DRYRUN'
        else:
            cmd = [sys.executable,'-B','-m','pytest','-q','-s','--import-mode=importlib',
                   '-p','no:cacheprovider',*TESTS]
            report['focused_command'] = cmd
            with (folder/'focused_pytest.txt').open('w',encoding='utf-8') as log:
                proc = subprocess.run(cmd,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=240)
            output = (folder/'focused_pytest.txt').read_text(encoding='utf-8',errors='replace')
            print(output,flush=True)
            common.require(proc.returncode == 0,'FOCUSED_PYTEST_FAILED')
            for marker in ('ISOLATED_KERNEL=VERIFIED','KERNEL_MULTIPLE=4','KERNEL_ORDER=2',
                           'VERIFIED_PRIORS=2','CITED_SIGNED_IMAGE=VERIFIED','PUBLIC_KERNEL_CANDIDATE_COUNT=0'):
                common.require('PHASE179_R8_'+marker in output,'MISSING_TEST_MARKER:'+marker)
            report['gate'] = 'PASS_PHASE179_R8_SIGNED_MULTIPLE_KERNEL_ISOLATED'
            report['isolated_kernel'] = 'VERIFIED'
            report['public_frontier'] = 'UNCHANGED'
            emit('PUBLIC_FRONTIER','UNCHANGED')
        common.require(common.snapshot() == before,'AUDIT_CHANGED_WORKTREE_OR_INDEX')
        common.git('diff','--check')
    except Exception as exc:
        report.update(gate='FAIL_PHASE179_R8',error=repr(exc),traceback=traceback.format_exc())
        emit('ERROR',repr(exc))
    common.store(folder/'report.json',report)
    emit('REPORT',folder/'report.json')
    emit('NEW_RULES',1)
    emit('NEW_GIVEN',0)
    emit('PROVIDER_CHANGED','NO')
    emit('FULL_PYTEST','NOT_RUN')
    emit('GATE',report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__ == '__main__':
    raise SystemExit(main())
