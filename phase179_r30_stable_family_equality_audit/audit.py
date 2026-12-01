"""Pinned R30 measurement and focused tests; no production installation."""
from __future__ import annotations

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
HEAD = '04c6d3136ac5686e5c5af76a9826e14f56d09299'
PINS = {
    'relation_rules.py': '0da057f35b7ebd51b31c247e04bc4b15b1dcff9e',
    'phase169_r10d2_general_family_definition/tests/test_r10d2_general_family.py': '3b1255e9942d95dae06d104df38ac750c201e452',
    'phase174_r3_r5_finite_cyclic_extension/tests/test_rule.py': '74a26df0cfbf6c02cec30f1eccef80eeeb057fe7',
    'phase177_r6_general_suspension_public/tests/test_public.py': '5da873f103314b83e751dae6e7d8b7c988984a66',
    'phase179_r29_common_direct_sum_renderer/tests/test_display.py': 'ba8ab0d0384597883b88e869884374d1cb31a026',
}
HEAD_CHECKED_PATHS = (
    'data/sphere.csv', 'sources/toda/Toda_05_2.tex',
    'phase163_r4_r94_output/manifest.json', 'proof.py',
    'phase165_r3_recursive_search.py', 'phase165_r52_r9_shared_math.py',
    'phase169_r10d2_general_family_definition/family_citation.py',
    'phase169_r10e4_ordered_db_prior/db_prior.py',
    'phase169_r10eq_r1_universal_stable_definition/definition.py',
    'phase174_r3_r5_finite_cyclic_extension/rule.py',
    'phase176_r3r48_cited_finite_delta_kernel/rule.py',
    'phase176_r3r46r1_prior_group_availability/pytest_runner.py',
    'phase177_r5_general_suspension_equality_isolated/rule.py',
    'phase177_r6_general_suspension_public/provider.py',
    'phase179_r12_lemma514_source_isolated/source.py',
    'phase179_r13_lemma514_public_source/tests/test_public.py',
    'phase179_r17_cited_short_exact_nonzero_public/tests/test_public.py',
    'phase179_r28_cited_direct_sum_public/tests/test_public.py',
)
TESTS = (
    PACKAGE + '/tests/test_audit.py',
    'phase169_r10d2_general_family_definition/tests/test_r10d2_general_family.py',
    'phase177_r6_general_suspension_public/tests/test_public.py',
    'phase174_r3_r5_finite_cyclic_extension/tests/test_rule.py',
    'phase179_r13_lemma514_public_source/tests/test_public.py',
    'phase179_r29_common_direct_sum_renderer/tests/test_display.py',
)


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def gt(*args):
    return git(*args).decode('utf-8').strip()


def emit(key, value):
    print('PHASE179_R30_' + key + '=' + str(value), flush=True)


def store(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def snapshot():
    return (git('status', '--porcelain', '-z'), git('diff', '--binary', 'HEAD'),
            git('diff', '--cached', '--binary'))


def normalize(data):
    return data.replace(b'\r\n', b'\n')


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
        require(gt('rev-parse', 'HEAD:' + path) == pin, 'COMMITTED_BLOB_CHANGED:' + path)
        require(normalize((ROOT / path).read_bytes()) == normalize(git('show', 'HEAD:' + path)),
                'WORKTREE_BLOB_CHANGED:' + path)
    for path in HEAD_CHECKED_PATHS:
        require(normalize((ROOT / path).read_bytes()) == normalize(git('show', 'HEAD:' + path)),
                'WORKTREE_BLOB_CHANGED:' + path)
    for path in (ROOT / PACKAGE).rglob('*.py'):
        compile(path.read_bytes(), str(path), 'exec')
    require(all((ROOT / path).is_file() for path in TESTS), 'FOCUSED_TEST_MISSING')
    git('diff', '--check')
    emit('HEAD', HEAD)
    emit('SOURCE_PINS', 'VERIFIED')


def run_focused(folder):
    records = []
    for i, test in enumerate(TESTS, 1):
        emit('TEST_GROUP', test)
        log = folder / f'focused_{i:02d}.txt'
        with log.open('w', encoding='utf-8') as stream:
            proc = subprocess.run([sys.executable,'-B','-m',
                'phase176_r3r46r1_prior_group_availability.pytest_runner',test],
                cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,timeout=600)
        print(log.read_text(encoding='utf-8',errors='replace'),flush=True)
        records.append({'test':test,'exit_code':proc.returncode,'log':str(log)})
        require(proc.returncode == 0,'FOCUSED_PYTEST_FAILED:'+test)
    return records


def observe(folder):
    from phase176_r3r46r1_prior_group_availability.pytest_runner import canonical_hopf_modules
    canonical_hopf_modules()
    from phase179_r30_stable_family_equality_audit.measurement import inspect_n8, inspect_n9
    control = inspect_n8()
    require(control['root_steps']==5 and control['public']['model_citation_count']==4,'N8_CONTROL_CHANGED')
    store(folder/'n8_control.json',control)
    emit('N8_CONTROL','VERIFIED_COMPLETE_5_STEPS_4_CITATIONS')
    report = inspect_n9()
    store(folder/'n9_measurement.json',report)
    for key in ('status','web_key','trust_verified','open_goal_count','target_given_count','proven_step_count','model_citation_count'):
        emit('N9_'+key.upper(),report['public'][key])
    for key,value in report['sources'].items():
        emit('SOURCE_'+key.upper(),json.dumps(value,ensure_ascii=False))
    for key,value in report['probes'].items():
        emit('PROBE_'+key,json.dumps(value,ensure_ascii=False))
    for key,value in report['stages'].items():
        emit('STAGE_'+key,json.dumps({k:v for k,v in value.items() if k!='tree'},ensure_ascii=False))
    for key in ('family_source_position','stable_range_definition_accepts_image','accepted_index_verified',
                'first_missing_public_connection','double_equality_replay_verified','cyclic_replay_verified','root_replay_verified'):
        emit(key.upper(),report[key])
    emit('REPLAY_IS_PUBLIC_PROOF','NO')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run',action='store_true')
    parser.add_argument('--measure',type=Path)
    args = parser.parse_args()
    if args.measure is not None:
        require(args.measure.is_dir(),'MEASUREMENT_DIRECTORY_REQUIRED')
        observe(args.measure)
        return 0
    base = Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir())/'EHPProofTracerAudit'/PACKAGE
    base.mkdir(parents=True,exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix='attempt_',dir=base))
    report = {'gate':'FAIL_PHASE179_R30','head':HEAD,'dry_run':args.dry_run,'full_pytest':'NOT_RUN'}
    try:
        before = snapshot()
        preflight()
        if args.dry_run:
            report['gate']='PASS_PHASE179_R30_DRYRUN'
        else:
            subprocess.run([sys.executable,'-B','-m',PACKAGE+'.audit','--measure',str(folder)],cwd=ROOT,check=True,timeout=600)
            report['measurement']=str(folder/'n9_measurement.json')
            report['focused']=run_focused(folder)
            report['gate']='PASS_PHASE179_R30_STABLE_FAMILY_EQUALITY_AUDIT'
        require(snapshot()==before,'AUDIT_CHANGED_REPOSITORY')
        git('diff','--check')
        for key in ('TRACKED_FILES_CHANGED','PRODUCTION_FILES_CHANGED','NEW_MATH_RULES','NEW_GIVEN_COUNT','NEW_PUBLIC_RULES'):
            emit(key,0)
    except Exception as exc:
        report.update(gate='FAIL_PHASE179_R30',error=repr(exc),traceback=traceback.format_exc())
        emit('ERROR',repr(exc))
    store(folder/'report.json',report)
    emit('REPORT',folder/'report.json')
    emit('FULL_PYTEST','NOT_RUN')
    emit('GATE',report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__=='__main__':
    sys.exit(main())
