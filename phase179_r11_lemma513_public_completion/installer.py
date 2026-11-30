"""Pinned R11 source connection, existing rule admission, and focused audit."""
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
HEAD = '4646056c878eaac6493ef63f48e41fc4a01a9c98'
SHARED = 'phase165_r52_r9_shared_math.py'
RULE = 'phase176_r3r43r1_finite_cyclic_subgroup_lift_isolated/rule.py'
R7_TEST = 'phase179_r7_finite_cyclic_source_first_audit/tests/test_audit.py'
R9_TEST = 'phase179_r9_signed_multiple_kernel_public/tests/test_public.py'
R10_TEST = 'phase179_r10_lemma513_hopf_image_isolated/tests/test_source.py'
R51_TEST = 'phase176_r3r51_verified_db_subgroup_lift/tests/test_verified_prior.py'
TARGETS = (SHARED,RULE,R7_TEST,R9_TEST,R10_TEST,R51_TEST)
PINS = {
    SHARED:'be8e3f65be553799e0cf6ef86900f80145d6c552',
    RULE:'a2021644163c56cf20ff1899190f3f0330bd8275',
    R7_TEST:'be824bf6ba3416a2788ac78c8e404719140c58d6',
    R9_TEST:'a6a31071997b7ae11dd6ed3057f20f86f87fc071',
    R10_TEST:'a75d550409585e8a09346d9f8a79efc6df4c12ed',
    R51_TEST:'2e7e513ec44c194316e8ce55f2247ec3cbf61996',
    'phase176_r3r51_verified_db_subgroup_lift/apply.py':'0cf7f427dac4d07fbaf4385b53c77cab11d0b46d',
    'phase176_r3r43r1_finite_cyclic_subgroup_lift_isolated/tests/test_finite_cyclic_subgroup_lift.py':'70134b683729dd02b4dbeb998be41722f87180ba',
    'phase176_r3r44_public_subgroup_lift/provider.py':'f1c73f7691045871382ec278bbcdc47d9aa99564',
    'phase176_r3r44_public_subgroup_lift/tests/test_public_subgroup_lift.py':'f8bf9d8535673d41726bccc29d191bb244a053ab',
    'phase176_r3r48_cited_finite_delta_kernel/rule.py':'86cc4a468ffd4601337bbef589a37fa46b449263',
    'phase169_r10e4_ordered_db_prior/db_prior.py':'2ff19f92e10608f210fdb5fd3718f9ef9c71d91d',
    'phase179_r8_signed_multiple_kernel_isolated/rule.py':'d2cdc68142b8c60848e40200c32072b6c2a048ce',
    'phase179_r9_signed_multiple_kernel_public/provider.py':'1a9e0a5c625eb07a16217e2981c489813a10f631',
    'phase179_r10_lemma513_hopf_image_isolated/source.py':'cc9e58124717b34b5637c3c209eee09f4d368ad5',
    'phase179_r10_lemma513_hopf_image_isolated/source_contract.py':'ef12f2c4f2b20d52ba451e5ec411c356f957b3fe',
    'phase179_r1_source_first_audit/audit.py':'8bc6a616e466803836623fd20b5a5a9f4b9ae201',
    'phase178_r1_k6_source_first_audit/audit.py':'4990d6ab37de46860a375d4d7a17207ed2daeb05',
    'phase168_r3_41p13_trust_boundary/verification.py':'547464846ce574d227092a4aacb895d2e2dfefca',
    'phase169_r10e2_unpositioned_citation/source_first.py':'b91b97a74d65b843fa8f9c19ffd082f684e461a7',
    'phase165_r3_recursive_search.py':'34c63d520eb102d0d1e6340148f9b7a1dd9eaace',
    'phase165_r55_nk_only_goal.py':'e436879f578148fe5c30f5a34974bea3425108b2',
    'phase163_r4_r94_output/manifest.json':'8f6fc9bdcb28e7eb038d2a01cedcbbbcc2bc2457',
    'data/sphere.csv':'b7e98a4469e0dcf2c5ea16691a7225951fd36395',
    'sources/toda/Toda_05_2.tex':'579661138928499ba04a51327f686d9b971b5314',
}
TESTS = (
    PACKAGE+'/tests/test_public.py', R7_TEST,R9_TEST,R10_TEST,R51_TEST,
    'phase176_r3r43r1_finite_cyclic_subgroup_lift_isolated/tests/test_finite_cyclic_subgroup_lift.py',
    'phase176_r3r44_public_subgroup_lift/tests/test_public_subgroup_lift.py',
    'phase179_r8_signed_multiple_kernel_isolated/tests/test_rule.py',
    'phase179_r6_zero_domain_image_public_connection/tests/test_public_connection.py',
    'phase178_r16r2_toda513_public/tests/test_public.py::test_derived_group_screen_and_exact_lookup',
)
SOURCE_ANCHOR = '''    # Phase 178 R16R2: append the reviewed, positioned Toda (5.13) images.
    if default_sources:
        from phase178_r16_toda513_isolated.source import build_cited_513_source
        sources = sources + (build_cited_513_source(),)
'''
SOURCE_INSERT = '''    # Phase 179 R11: append only the reviewed Lemma 5.13 Hopf image.
    if default_sources:
        from phase179_r10_lemma513_hopf_image_isolated.source import build_cited_lemma513_source
        sources = sources + (build_cited_lemma513_source(),)
'''
HISTORY_IMPORT = 'from phase179_r11_lemma513_public_completion.tests.historical import without_lemma513_public_source\n'
RULE_IMPORT = '''from phase169_r10e4_ordered_db_prior.db_prior import verified_db_step
'''
RULE_NEW_IMPORT = '''from phase169_r10e4_ordered_db_prior.db_prior import group_coordinates, verified_db_step
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase176_r3r48_cited_finite_delta_kernel.rule import linked_cited_steps
'''
OLD_GUARD = '''    def guard(premises, bindings):
        return (len(premises) == 5
                and all(premises[j].rule is ProofRule.INFERENCE for j in (0, 1, 3, 4))
'''
NEW_GUARD = '''    cited_context = (isinstance(bridge, RegistryBridgeResult)
                     and group_coordinates(proof_target) is not None)

    def image_verified(step):
        if step.rule is ProofRule.INFERENCE:
            return True
        if not cited_context or step.rule is not ProofRule.GIVEN:
            return False
        linked = linked_cited_steps(bridge, image)
        return len(linked) == 1 and step == linked[0]

    def guard(premises, bindings):
        return (len(premises) == 5
                and all(premises[j].rule is ProofRule.INFERENCE for j in (0, 1, 3))
                and image_verified(premises[4])
'''
OLD_PATTERN = '''            PremisePattern(proof_rule=(None if j == 2 and bridge is not None
                                       and proof_target is not None else ProofRule.INFERENCE),
'''
NEW_PATTERN = '''            PremisePattern(proof_rule=(None if (j == 2 and bridge is not None
                                       and proof_target is not None) or (j == 4 and cited_context)
                                       else ProofRule.INFERENCE),
'''


def updated_source(path, raw):
    """Apply only the reviewed source, rule, and historical test edits."""
    source = raw.decode('utf-8')
    newline = '\r\n' if '\r\n' in source else '\n'

    def change(old,new):
        nonlocal source
        old,new = old.replace('\n',newline),new.replace('\n',newline)
        common.require(source.count(old) == 1,'UNEXPECTED_EDIT_ANCHOR:'+path)
        source = source.replace(old,new,1)

    if path == SHARED:
        change(SOURCE_ANCHOR,SOURCE_ANCHOR+SOURCE_INSERT)
    elif path == RULE:
        change(RULE_IMPORT,RULE_NEW_IMPORT)
        change(OLD_GUARD,NEW_GUARD)
        change(OLD_PATTERN,NEW_PATTERN)
    elif path == R7_TEST:
        change('from phase179_r7_finite_cyclic_source_first_audit.audit import observe\n',
               'from phase179_r7_finite_cyclic_source_first_audit.audit import observe\n'+HISTORY_IMPORT)
        change('        result = observe()\n',
               '        with without_lemma513_public_source():\n            result = observe()\n')
    elif path == R9_TEST:
        change('from phase179_r9_signed_multiple_kernel_public.provider import expand_public_signed_multiple_kernel\n',
               'from phase179_r9_signed_multiple_kernel_public.provider import expand_public_signed_multiple_kernel\n'+HISTORY_IMPORT)
        change('        data = r1.observe(5,7)\n',
               '        with without_lemma513_public_source():\n            data = r1.observe(5,7)\n')
    elif path == R10_TEST:
        change('from proof import InferenceRule, ProofRule, ProofStep, Relation, RelationType, find_inference_matches_for_rule\n',
               HISTORY_IMPORT+'from proof import InferenceRule, ProofRule, ProofStep, Relation, RelationType, find_inference_matches_for_rule\n')
        change('    public = build_shared_typed_bridge()\n',
               '    with without_lemma513_public_source():\n        public = build_shared_typed_bridge()\n')
        change('    assert not find_inference_matches_for_rule(rule,synthetic[:-1]+(isolated.proof_links[0].step,))\n    print(\'PHASE179_R10_EXISTING_LIFT_CITED_GIVEN=REJECTED_AS_EXPECTED\')\n',
               '''    parents = synthetic[:-1]+(isolated.proof_links[0].step,)
    # R11 admits the exact cited leaf only in an authenticated context.
    assert find_inference_matches_for_rule(rule,parents)
    assert not find_inference_matches_for_rule(finite_cyclic_subgroup_lift_rule(*args),parents)
    unlinked = replace(isolated,proof_links=())
    assert not find_inference_matches_for_rule(finite_cyclic_subgroup_lift_rule(*args,bridge=unlinked,proof_target=target),parents)
    print('PHASE179_R10_UNLINKED_LIFT_CITED_GIVEN=REJECTED_AS_EXPECTED')
''')
    elif path == R51_TEST:
        change('''    for path in PINS:
        raw = (ROOT/path).read_bytes()
        assert updated_source(path,raw) == raw
        with pytest.raises(ValueError):
            updated_source(path,raw+b'\\n# unknown edit\\n')
''','''    # Replay the historical installer against its exact reviewed Git inputs.
    # Current production files may contain later legitimate edits.
    import subprocess
    for path,pin in PINS.items():
        raw = subprocess.check_output(['git','cat-file','blob',pin],cwd=ROOT)
        revised = updated_source(path,raw)
        assert revised != raw
        assert updated_source(path,revised) == revised
        with pytest.raises(ValueError):
            updated_source(path,revised+b'\\n# unknown edit\\n')
''')
    else:
        raise ValueError('unknown replacement: '+path)
    if path in (SHARED,RULE):
        name = 'build_shared_typed_bridge' if path == SHARED else 'finite_cyclic_subgroup_lift_rule'
        def outside(tree):
            return [ast.dump(n) for n in tree.body if not (isinstance(n,ast.FunctionDef) and n.name == name)
                    and not isinstance(n,(ast.Import,ast.ImportFrom))]
        common.require(outside(ast.parse(source)) == outside(ast.parse(raw.decode('utf-8'))),'UNRELATED_CODE_CHANGED:'+path)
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
    for path,name in ((SHARED,'build_shared_typed_bridge'),(RULE,'finite_cyclic_subgroup_lift_rule')):
        source = updated[path].decode('utf-8')
        tree = ast.parse(source)
        node, = (n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name == name)
        imports = '\n'.join(ast.get_source_segment(source,n) for n in tree.body if isinstance(n,(ast.Import,ast.ImportFrom)))
        (full/(name+'.py')).write_text(imports+'\n\n'+ast.get_source_segment(source,node)+'\n',encoding='utf-8')
    return full


def emit(key,value):
    print('PHASE179_R11_'+key+'='+str(value),flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run',action='store_true')
    args = parser.parse_args()
    base = Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir())/'EHPProofTracerAudit'/PACKAGE
    base.mkdir(parents=True,exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix='attempt_',dir=base))
    report = {'gate':'FAIL_PHASE179_R11','head':HEAD,'dry_run':args.dry_run,'new_rules':0,'new_given':1,'full_pytest':'NOT_RUN'}
    raw,updated,applied = {},{},[]
    try:
        before = common.snapshot()
        raw,updated = preflight()
        emit('HEAD',HEAD)
        emit('FULL_CODE',write_preview(folder,updated))
        if args.dry_run:
            common.require(common.snapshot() == before,'DRYRUN_CHANGED_WORKTREE')
            report['gate'] = 'PASS_PHASE179_R11_DRYRUN'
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
            for marker in ('STATUS=complete','WEB_KEY=generic-complete-proof','TRUST_VERIFIED=True',
                           'OPEN_GOAL_COUNT=0','TARGET_GIVEN_COUNT=0','PUBLIC_SOURCE_COUNT=1',
                           'LIFT_ROOT_ANCESTRY=VERIFIED','R8_KERNEL_ROOT_ANCESTRY=VERIFIED','HOPF_IMAGE_GIVEN=VERIFIED'):
                common.require('PHASE179_R11_'+marker in output,'MISSING_TEST_MARKER:'+marker)
            common.require(common.snapshot() == after,'AUDIT_CHANGED_WORKTREE_OR_INDEX')
            common.git('diff','--check')
            report['gate'] = 'PASS_PHASE179_R11_LEMMA513_PUBLIC_COMPLETION'
            report['public_completion'] = 'VERIFIED'
            emit('HISTORICAL_TEST_REPLAY','VERIFIED')
            emit('R8_RULE_AND_R10_SOURCE_UNCHANGED','VERIFIED')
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
    emit('PUBLIC_NEW_GIVEN',1 if report['gate'] == 'PASS_PHASE179_R11_LEMMA513_PUBLIC_COMPLETION' else 0)
    emit('EXISTING_RULE_CHANGED','YES' if report['gate'] == 'PASS_PHASE179_R11_LEMMA513_PUBLIC_COMPLETION' else 'NO_OR_CHECK_ROLLBACK')
    emit('PROVIDER_CHANGED','YES' if report['gate'] == 'PASS_PHASE179_R11_LEMMA513_PUBLIC_COMPLETION' else 'NO' if not applied or all(v == 'VERIFIED' for v in report.get('rollback',{}).values()) else 'CHECK_ROLLBACK')
    emit('FULL_PYTEST','NOT_RUN')
    emit('GATE',report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__ == '__main__':
    raise SystemExit(main())
