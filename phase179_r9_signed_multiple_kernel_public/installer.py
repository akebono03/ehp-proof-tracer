"""Pinned Phase 179 R9 public connection and focused regression audit."""
from __future__ import annotations

import argparse
import ast
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback

from phase178_r1_k6_source_first_audit import audit as common

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path(__file__).resolve().parent.name
HEAD = '85c17db249eea27a979d3622e1c4df152ed518c9'
SHARED = 'phase165_r52_r9_shared_math.py'
R7_TEST = 'phase179_r7_finite_cyclic_source_first_audit/tests/test_audit.py'
R8_TEST = 'phase179_r8_signed_multiple_kernel_isolated/tests/test_rule.py'
TARGETS = (SHARED, R7_TEST, R8_TEST)
PINS = {
    SHARED: '12da77deb35b850ac5b5c7d43ab5af52d1fad6dc',
    R7_TEST: '40da5abe7e5d5277c4d21d620006b8786d89ee20',
    R8_TEST: 'a787a4c4b6f40535aa0c9f3b039f6503df880a18',
    'phase179_r8_signed_multiple_kernel_isolated/rule.py': 'd2cdc68142b8c60848e40200c32072b6c2a048ce',
    'phase179_r7_finite_cyclic_source_first_audit/audit.py': 'fabb76036bb7323c27ee1667e415e587a4b716c9',
    'phase179_r1_source_first_audit/audit.py': '8bc6a616e466803836623fd20b5a5a9f4b9ae201',
    'phase178_r1_k6_source_first_audit/audit.py': '4990d6ab37de46860a375d4d7a17207ed2daeb05',
    'phase177_r15_finite_cyclic_delta_injective_public/provider.py': 'd22833c2ee5ad7c54c7690436e608e225c61a6e0',
    'phase177_r14_finite_cyclic_delta_injective_isolated/rule.py': 'fba57005273dfdf795501df5f71b3822f4ecddfe',
    'phase176_r3r48_cited_finite_delta_kernel/rule.py': '86cc4a468ffd4601337bbef589a37fa46b449263',
    'phase176_r3r48_cited_finite_delta_kernel/provider.py': '93c39c235ea1d1fd3b6b29e6440ea3027ab22b64',
    'phase176_r3r48_cited_finite_delta_kernel/tests/test_rule.py': '70a8369b3550f4d71db06088e5fe39756142f5bf',
    'phase174_r3_r7_r32_lower_delta_kernel_audit/kernel_contract.py': 'c2357859b00ed0b446bac7a060a6d0c134fc7de5',
    'phase169_r10e4_ordered_db_prior/db_prior.py': '2ff19f92e10608f210fdb5fd3718f9ef9c71d91d',
    'phase178_r16_toda513_isolated/source.py': '8253f312efdf7bf8d3ee0c18b4984193a0bf55e1',
    'phase178_r16r2_toda513_public/tests/test_public.py': '899921187c460276f3089bd3b2a80621a06139b3',
    'phase178_r17_finite_cyclic_quotient_isolated/rule.py': 'd743fda8b347910fe0d7ab6873d35f68973bcbf4',
    'phase178_r17_finite_cyclic_quotient_isolated/tests/test_rule.py': 'abd744232ca7c4de0656d13105d3fd5e1e5bf238',
    'phase179_r6_zero_domain_image_public_connection/tests/test_public_connection.py': '57e1a84853b19955f8b56593358572b1bc41b140',
    'phase165_r55_nk_only_goal.py': 'e436879f578148fe5c30f5a34974bea3425108b2',
    'phase165_r3_recursive_search.py': '34c63d520eb102d0d1e6340148f9b7a1dd9eaace',
    'phase165_r57_r11_proof_order_gate.py': '1ad9dfe8bb3da061cbee0dbd7a11c196f3f50604',
    'data/sphere.csv': 'b7e98a4469e0dcf2c5ea16691a7225951fd36395',
    'sources/toda/Toda_05_2.tex': '579661138928499ba04a51327f686d9b971b5314',
}
TESTS = (
    PACKAGE + '/tests/test_public.py',
    R8_TEST,
    R7_TEST,
    'phase176_r3r48_cited_finite_delta_kernel/tests/test_rule.py::test_generic_typed_inputs',
    'phase176_r3r48_cited_finite_delta_kernel/tests/test_rule.py::test_public_candidate_and_verified_ancestry',
    'phase178_r16r2_toda513_public/tests/test_public.py::test_derived_group_screen_and_exact_lookup',
    'phase178_r17_finite_cyclic_quotient_isolated/tests/test_rule.py::test_general_quotient_replays',
    'phase179_r6_zero_domain_image_public_connection/tests/test_public_connection.py',
)
ANCHOR = '        return retain_ordered_root_expansions(proof_target, goal, merged)\n'
INSERT = '''        # Phase 179 R9: reuse the isolated signed-multiple kernel inference.
        # Existing proposals keep their relative order; all premises stay open.
        from phase179_r9_signed_multiple_kernel_public.provider import (
            expand_public_signed_multiple_kernel,
        )
        for option in expand_public_signed_multiple_kernel(
            goal, proof_target=proof_target, bridge=bridge,
        ):
            if not any(old.rule.name == option.rule.name and old.subgoals == option.subgoals
                       for old in merged):
                merged += (option,)
'''


def updated_source(path, raw):
    """Apply exactly one provider insertion or the scoped historical test change."""
    source = raw.decode('utf-8')
    newline = '\r\n' if '\r\n' in source else '\n'

    def change(old, new):
        nonlocal source
        old, new = old.replace('\n', newline), new.replace('\n', newline)
        common.require(source.count(old) == 1, 'UNEXPECTED_EDIT_ANCHOR:' + path)
        source = source.replace(old, new, 1)

    if path == SHARED:
        common.require(INSERT.replace('\n', newline) not in source, 'ALREADY_CONNECTED')
        change(ANCHOR, INSERT + ANCHOR)
        original_ast = ast.parse(raw.decode('utf-8'))
        revised_ast = ast.parse(source)
        def other_nodes(tree):
            return [ast.dump(n) for n in tree.body if not (isinstance(n,ast.FunctionDef) and n.name == 'shared_expansion_provider')]
        common.require(other_nodes(original_ast) == other_nodes(revised_ast), 'OUTSIDE_PROVIDER_CHANGED')
        common.require(source.replace((INSERT+ANCHOR).replace('\n',newline),ANCHOR.replace('\n',newline),1) == raw.decode('utf-8'), 'NONMINIMAL_PROVIDER_CHANGE')
    elif path == R7_TEST:
        change('"""The actual public search remains partial at the reviewed typed kernel."""',
               '"""Replay the historical R7 kernel frontier with only the R9 addition disabled."""')
        change('def test_public_signed_multiple_kernel_frontier():\n    result = observe()\n',
               '''def test_public_signed_multiple_kernel_frontier(monkeypatch):
    from phase179_r9_signed_multiple_kernel_public import provider as r9
    # R7 recorded the pre-connection frontier; this is not the live R9 gate.
    with monkeypatch.context() as m:
        m.setattr(r9, 'expand_public_signed_multiple_kernel', lambda *args, **kwargs: ())
        result = observe()
''')
    elif path == R8_TEST:
        change('def test_actual_isolated_proof_and_no_public_connection(actual):\n',
               '''def test_actual_isolated_proof_and_no_public_connection(actual, monkeypatch):
    from phase179_r9_signed_multiple_kernel_public import provider as r9
''')
        change('    assert not shared_expansion_provider(bridge,proof_target=root)(goal)\n',
               '''    # Replay the isolated R8 boundary without changing live provider behavior.
    with monkeypatch.context() as m:
        m.setattr(r9, 'expand_public_signed_multiple_kernel', lambda *args, **kwargs: ())
        assert not shared_expansion_provider(bridge,proof_target=root)(goal)
''')
    else:
        raise ValueError('unknown replacement path: ' + path)
    compile(source,path,'exec')
    return source.encode('utf-8')


def preflight():
    gt, require = common.git_text, common.require
    require(Path(gt('rev-parse','--show-toplevel')).resolve() == ROOT,'WRONG_ROOT')
    require(gt('branch','--show-current') == 'develop','DEVELOP_REQUIRED')
    require(gt('rev-parse','HEAD') == gt('rev-parse','origin/develop') == HEAD,'REVIEWED_HEAD_REQUIRED:'+HEAD)
    require(not common.git('status','--porcelain','--untracked-files=no'),'TRACKED_WORKTREE_NOT_CLEAN')
    require(not os.environ.get('PYTEST_ADDOPTS','').strip(),'PYTEST_ADDOPTS_REQUIRES_REVIEW')
    common.git('diff','--check')
    for path,pin in PINS.items():
        require(gt('rev-parse','HEAD:'+path) == pin and common.blob_matches(ROOT/path,pin),'SOURCE_PIN_CHANGED:'+path)
    for p in (ROOT/PACKAGE).rglob('*.py'):
        compile(p.read_bytes(),str(p),'exec')
    require(all((ROOT/p.split('::',1)[0]).is_file() for p in TESTS),'TEST_MISSING')
    raw = {p:(ROOT/p).read_bytes() for p in TARGETS}
    return raw, {p:updated_source(p,v) for p,v in raw.items()}


def write_preview(folder, updated):
    """Export complete replaceable files and the entire changed provider function."""
    full = folder/'full_code'
    for path,value in updated.items():
        dest = full/path
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(value)
    source = updated[SHARED].decode('utf-8')
    node, = (n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name == 'shared_expansion_provider')
    (full/'shared_expansion_provider.py').write_bytes(''.join(source.splitlines(keepends=True)[node.lineno-1:node.end_lineno]).encode('utf-8'))
    return full


def emit(key,value):
    print('PHASE179_R9_'+key+'='+str(value),flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run',action='store_true')
    args = parser.parse_args()
    base = Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir())/'EHPProofTracerAudit'/PACKAGE
    base.mkdir(parents=True,exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix='attempt_',dir=base))
    report = {'gate':'FAIL_PHASE179_R9','head':HEAD,'dry_run':args.dry_run,'new_rules':0,'new_given':0,'full_pytest':'NOT_RUN'}
    raw,updated,applied = {},{},[]
    try:
        before = common.snapshot()
        raw,updated = preflight()
        emit('HEAD',HEAD)
        emit('FULL_CODE',write_preview(folder,updated))
        if args.dry_run:
            common.require(common.snapshot() == before,'DRYRUN_CHANGED_WORKTREE')
            report['gate'] = 'PASS_PHASE179_R9_DRYRUN'
        else:
            for p in TARGETS:
                common.require((ROOT/p).read_bytes() == raw[p],'CONCURRENT_EDIT:'+p)
                (ROOT/p).write_bytes(updated[p])
                applied.append(p)
            common.require(set(common.git_text('diff','--name-only','HEAD').splitlines()) == set(TARGETS),'UNEXPECTED_TRACKED_CHANGE')
            common.git('diff','--check')
            after = common.snapshot()
            cmd = [sys.executable,'-B','-m','pytest','-q','-s','--import-mode=importlib','-p','no:cacheprovider',*TESTS]
            report['focused_command'] = cmd
            with (folder/'focused_pytest.txt').open('w',encoding='utf-8') as log:
                proc = subprocess.run(cmd,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=300)
            output = (folder/'focused_pytest.txt').read_text(encoding='utf-8',errors='replace')
            print(output,flush=True)
            common.require(proc.returncode == 0,'FOCUSED_PYTEST_FAILED')
            for marker in ('STATUS=partial','WEB_KEY=generic-partial-proof','TARGET_GIVEN_COUNT=0','PUBLIC_KERNEL=VERIFIED',
                           'KERNEL_MULTIPLE=4','VERIFIED_PRIORS=2','CITED_SIGNED_IMAGE=VERIFIED','HOPF_IMAGE=OPEN'):
                common.require('PHASE179_R9_'+marker in output,'MISSING_TEST_MARKER:'+marker)
            common.require(common.snapshot() == after,'AUDIT_CHANGED_WORKTREE_OR_INDEX')
            common.git('diff','--check')
            report['gate'] = 'PASS_PHASE179_R9_SIGNED_MULTIPLE_KERNEL_PUBLIC'
            report['public_kernel'] = 'VERIFIED'
            report['hopf_image'] = 'OPEN'
            emit('HISTORICAL_TEST_REPLAY','VERIFIED')
            emit('R8_RULE_UNCHANGED','VERIFIED')
    except Exception as exc:
        report.update(error=repr(exc),traceback=traceback.format_exc())
        emit('ERROR',repr(exc))
        rollback = {}
        for p in reversed(applied):
            if (ROOT/p).read_bytes() == updated[p]:
                (ROOT/p).write_bytes(raw[p])
                rollback[p] = 'VERIFIED'
            else:
                rollback[p] = 'SKIPPED_UNEXPECTED_CONTENT'
        report['rollback'] = rollback
        if rollback:
            emit('ROLLBACK',rollback)
    common.store(folder/'report.json',report)
    emit('REPORT',folder/'report.json')
    emit('NEW_RULES',0)
    emit('NEW_GIVEN',0)
    emit('PROVIDER_CHANGED','YES' if report['gate'] == 'PASS_PHASE179_R9_SIGNED_MULTIPLE_KERNEL_PUBLIC' else 'NO' if not applied or all(v == 'VERIFIED' for v in report.get('rollback',{}).values()) else 'CHECK_ROLLBACK')
    emit('FULL_PYTEST','NOT_RUN')
    emit('GATE',report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__ == '__main__':
    raise SystemExit(main())
