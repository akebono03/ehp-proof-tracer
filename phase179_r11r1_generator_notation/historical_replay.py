"""Replay unchanged historical tests at authenticated commits, never in-place.

Current failures are recorded as failures. A baseline-equivalence gate is
separate from a pytest PASS; neither a skip nor an xfail is introduced.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

from phase179_r11r1_generator_notation.apply import ROOT, blob, normalize

R11 = 'bb216636fd777c69d1fd1be4a8b79564ee8f09d1'
R60R2 = '471d79109d3054b088c7f910372b5f4f6cd5efa1'
TEST = 'phase176_r3r58r1_public_finite_cyclic_lift_display/tests/test_connection.py'
RENDERER = 'phase168_r3_5_model_renderer.py'
RUNNER = 'phase176_r3r46r1_prior_group_availability/pytest_runner.py'
TEST_BLOB = '64d4a9a7964a6d9731c2ceb7e33b4de291cd1366'
PINS = {
    R11: {TEST: TEST_BLOB, RENDERER: '8e402644df3cef677522fc2c444abbcd881f8020',
          RUNNER: 'd1837d266f4a288dacc7ccbfa70671f537600b76'},
    R60R2: {TEST: TEST_BLOB, RENDERER: 'c58c19f7234def48b743491c6a9c045345ac35e6',
            RUNNER: 'd1837d266f4a288dacc7ccbfa70671f537600b76'},
}
EXPECTED = {
    'test_exact_replacements_and_unknown_bytes': ('pass', ''),
    'test_prior_stage_is_preserved': ('failure', 'ValueError: UNREVIEWED_RENDERER_BASELINE'),
    'test_public_finite_cyclic_lift_on_verified_model': ('failure', 'RuntimeError: WEB_DIFFERS_FROM_HOOK'),
}
BOOTSTRAP = '''import sys
from phase176_r3r46r1_prior_group_availability.pytest_runner import canonical_hopf_modules
canonical_hopf_modules()
import pytest
raise SystemExit(pytest.main(sys.argv[1:]))
'''


def git(cwd, *args):
    return subprocess.check_output(['git', '-c', 'core.longpaths=true', *args], cwd=cwd)


def ref(cwd, name):
    return git(cwd, 'rev-parse', name).decode('ascii').strip()


def verify_bytes(path, pin):
    text, _ = normalize(path.read_bytes())
    if pin not in (blob(text.encode('utf-8')), blob(text.replace('\n', '\r\n').encode('utf-8'))):
        raise RuntimeError('UNREVIEWED_CHECKOUT_FILE:' + str(path))


def preflight():
    if ref(ROOT, 'HEAD') != R11 or ref(ROOT, 'origin/develop') != R11:
        raise RuntimeError('EXACT_R11_HEAD_REQUIRED')
    if git(ROOT, 'branch', '--show-current').strip() != b'develop':
        raise RuntimeError('DEVELOP_REQUIRED')
    if git(ROOT, 'diff', '--cached', '--name-only').strip():
        raise RuntimeError('STAGED_CHANGES_REQUIRE_REVIEW')
    git(ROOT, 'merge-base', '--is-ancestor', R60R2, R11)
    for commit, files in PINS.items():
        if ref(ROOT, commit + '^{commit}') != commit:
            raise RuntimeError('HISTORICAL_COMMIT_MISMATCH:' + commit)
        for name, pin in files.items():
            if ref(ROOT, commit + ':' + name) != pin:
                raise RuntimeError('HISTORICAL_BLOB_MISMATCH:' + name)
    for name, pin in PINS[R11].items():
        verify_bytes(ROOT / name, pin)


@contextmanager
def checkout(commit):
    """Use only a newly allocated temporary worktree; never reset user files."""
    with tempfile.TemporaryDirectory(prefix='ehp179_') as folder:
        path = Path(folder) / 'wt'
        # If add fails, stop. The main worktree is never checked out or reset.
        try:
            git(ROOT, 'worktree', 'add', '--detach', str(path), commit)
        except subprocess.CalledProcessError:
            # A failed checkout may still have registered this exact path.
            subprocess.run(['git', '-c', 'core.longpaths=true', 'worktree', 'remove', '--force', str(path)], cwd=ROOT,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
            raise
        try:
            if ref(path, 'HEAD') != commit:
                raise RuntimeError('WRONG_HISTORICAL_CHECKOUT')
            if git(path, 'status', '--porcelain', '--untracked-files=no').strip():
                raise RuntimeError('DIRTY_HISTORICAL_CHECKOUT')
            for name, pin in PINS[commit].items():
                verify_bytes(path / name, pin)
            yield path
            if git(path, 'status', '--porcelain', '--untracked-files=no').strip():
                raise RuntimeError('HISTORICAL_TEST_MODIFIED_TRACKED_FILES')
        finally:
            git(ROOT, 'worktree', 'remove', '--force', str(path))


def read_cases(xml_path):
    """Return exact testcase outcomes; reject skipped, errored or duplicate cases."""
    cases = {}
    for case in ET.parse(xml_path).getroot().iter('testcase'):
        name = case.attrib['name']
        if name in cases:
            raise RuntimeError('DUPLICATE_HISTORICAL_CASE:' + name)
        failure = case.find('failure')
        if case.find('skipped') is not None or case.find('error') is not None:
            raise RuntimeError('HISTORICAL_SKIP_OR_ERROR:' + name)
        if failure is None:
            cases[name] = ('pass', '')
        else:
            cases[name] = ('failure', failure.attrib.get('message', '').strip())
    if set(cases) != set(EXPECTED):
        raise RuntimeError('HISTORICAL_TEST_INVENTORY_CHANGED:' + repr(sorted(cases)))
    return cases


def verify_results(current, baseline, historical):
    """Prove exact failure equivalence, and require a real historical PASS."""
    if current != (1, EXPECTED):
        raise RuntimeError('CURRENT_FAILURE_SIGNATURE_CHANGED:' + repr(current))
    if baseline != (1, EXPECTED):
        raise RuntimeError('R11_BASELINE_NOT_EQUIVALENT:' + repr(baseline))
    all_pass = {name: ('pass', '') for name in EXPECTED}
    if historical != (0, all_pass):
        raise RuntimeError('R60R2_HISTORICAL_REPLAY_NOT_PASS:' + repr(historical))


def run_suite(cwd, folder, label):
    folder = folder / label
    folder.mkdir(parents=True, exist_ok=False)
    xml_path = folder / 'junit.xml'
    appdata = folder / 'audit_output'
    appdata.mkdir()
    env = os.environ.copy()
    env.pop('PYTEST_ADDOPTS', None)
    env.pop('PYTEST_PLUGINS', None)
    env['PYTHONPATH'] = str(cwd)
    env['PYTHONUTF8'] = '1'
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    env['LOCALAPPDATA'] = str(appdata)
    command = [sys.executable, '-B', '-c', BOOTSTRAP, '-q', '-p', 'no:cacheprovider',
               '--import-mode=importlib', TEST, '--junitxml=' + str(xml_path)]
    result = subprocess.run(command, cwd=cwd, env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, check=False, timeout=240)
    (folder / 'stdout.txt').write_bytes(result.stdout)
    (folder / 'stderr.txt').write_bytes(result.stderr)
    (folder / 'execution.json').write_text(json.dumps({'command': command,
        'head': ref(cwd, 'HEAD'), 'exit_code': result.returncode}, indent=2) + '\n', encoding='utf-8')
    print('PHASE179_R11R1R2_TEST_CONTEXT=' + label, flush=True)
    print(result.stdout.decode('utf-8', errors='replace'), end='', flush=True)
    if result.stderr:
        print(result.stderr.decode('utf-8', errors='replace'), end='', flush=True)
    return result.returncode, read_cases(xml_path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--folder', type=Path, required=True)
    args = parser.parse_args()
    preflight()
    print('PHASE179_R11R1R2_SOURCE_PINS=VERIFIED', flush=True)
    if args.dry_run:
        print('PHASE179_R11R1R2_REPLAY_PREFLIGHT=PASS', flush=True)
        return 0
    args.folder.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix='historical_replay_', dir=args.folder)).resolve()
    print('PHASE179_R11R1R2_REPLAY_REPORT=' + str(folder), flush=True)
    before = git(ROOT, 'diff', '--binary', 'HEAD')
    current = run_suite(ROOT, folder, 'current')
    with checkout(R11) as baseline_path:
        baseline = run_suite(baseline_path, folder, 'r11_baseline')
    with checkout(R60R2) as historical_path:
        historical = run_suite(historical_path, folder, 'r60r2_historical')
    report = {'current': current, 'r11_baseline': baseline, 'r60r2_historical': historical,
              'r11_commit': R11, 'r60r2_commit': R60R2,
              'repository_unchanged': before == git(ROOT, 'diff', '--binary', 'HEAD')}
    (folder / 'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    if not report['repository_unchanged']:
        raise RuntimeError('MAIN_WORKTREE_CHANGED_DURING_REPLAY')
    verify_results(current, baseline, historical)
    print('PHASE179_R11R1R2_CURRENT_HISTORICAL_TESTS=1_PASS_2_FAIL', flush=True)
    print('PHASE179_R11R1R2_R11_BASELINE=1_PASS_2_FAIL_SAME_SIGNATURES', flush=True)
    print('PHASE179_R11R1R2_R60R2_HISTORICAL_REPLAY=3_PASS', flush=True)
    print('PHASE179_R11R1R2_REPLAY_GATE=PASS_BASELINE_EQUIVALENCE', flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
