# Phase 179 Closeout Measurement R1 — コード全文

監査コードの差分検査のみ修正。既存実装・登録データ・測定対象は変更なし。

## __init__.py

```python
"""Phase 179 read-only closeout measurement."""
```

## audit.py

```python
"""Read-only final measurement of Phase 179's nonstable and boundary goals."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path(__file__).resolve().parent.name
BASE = '8064d40837448a8cfa9c68597edd217e3fc8d9d9'
REVIEWED_HEAD = 'ca12ccca44aafab0ed0a0c76681d1f2d4086609f'
REVIEWED_DOC = 'phase179_r33_common_equality_chain_renderer/CHANGED_CODE.md'
REVIEWED_DOC_BLOB = '9ee62068ae616b08ae3c1f49ede36c153d6dd50b'
REVIEWED_WHITESPACE = REVIEWED_DOC + ':581: new blank line at EOF.'
TARGETS = tuple((n, 7) for n in range(2, 10))
BOUNDARY = (8, 6)
CASES = (BOUNDARY,) + TARGETS
CACHE = '.pytest_cache/v/cache/nodeids'
PREFIX = 'PHASE179_CLOSEOUT_'


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def gt(*args):
    return git(*args).decode('utf-8').strip()


def norm(data):
    return data.replace(b'\r\n', b'\n')


def digest(data):
    return hashlib.sha256(norm(data)).hexdigest()


def emit(key, value):
    print(PREFIX + key + '=' + str(value), flush=True)


def store(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, default=str)+'\n', encoding='utf-8')


def scope(csv_path, is_stable):
    with csv_path.open(encoding='utf-8-sig', newline='') as stream:
        rows = list(csv.DictReader(stream))
    pairs = {(int(r['n']), int(r['k'])) for r in rows if r['n'] and r['k']
             and int(r['n']) >= 2 and int(r['k']) >= 0}
    registered = tuple(sorted(p for p in pairs if p[1] == 7))
    unstable = tuple(p for p in registered if not is_stable(*p))
    stable = tuple(p for p in registered if is_stable(*p))
    require(unstable == TARGETS[:-1] and stable and stable[0] == TARGETS[-1], 'STEM7_SCOPE_CHANGED')
    require(BOUNDARY in pairs and is_stable(*BOUNDARY), 'STEM6_BOUNDARY_CHANGED')
    return {'nonstable_7': unstable, 'stable_base_7': stable[0],
            'stable_base_6': BOUNDARY, 'higher_registered_stable_7_not_measured': stable[1:],
            'registered_7_count': len(registered), 'measured_cases': CASES,
            'csv_rows': [r for r in rows if r['n'] and r['k']
                         and (int(r['n']), int(r['k'])) in CASES]}


def check_reviewed_diff():
    """Allow only the pinned historical documentation EOF diagnostic.

    All new changes remain subject to git diff --check. The reviewed blob
    and the existing manifest are independent content guards.
    """
    require(gt('rev-parse', REVIEWED_HEAD + ':' + REVIEWED_DOC) == REVIEWED_DOC_BLOB,
            'REVIEWED_DOCUMENT_BLOB_MISMATCH')
    historical = subprocess.run(
        ['git', '-c', 'core.whitespace=blank-at-eol,blank-at-eof,space-before-tab',
         'diff', '--check', BASE, REVIEWED_HEAD],
        cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
    )
    diagnostics = historical.stdout.decode('utf-8', errors='replace').splitlines()
    stderr = historical.stderr.decode('utf-8', errors='replace').strip()
    if historical.returncode == 2 and diagnostics == [REVIEWED_WHITESPACE] and not stderr:
        emit('REVIEWED_HISTORICAL_WHITESPACE', REVIEWED_WHITESPACE)
    else:
        require(historical.returncode == 0 and not diagnostics and not stderr,
                'UNREVIEWED_HISTORICAL_DIFF_CHECK:' + repr((historical.returncode, diagnostics, stderr)))
    current = subprocess.run(
        ['git', '-c', 'core.whitespace=blank-at-eol,blank-at-eof,space-before-tab',
         'diff', '--check', REVIEWED_HEAD],
        cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
    )
    require(current.returncode == 0 and not current.stdout and not current.stderr,
            'NEW_DIFF_CHECK_FAILED:' + repr((current.returncode, current.stdout, current.stderr)))
    emit('NEW_DIFF_CHECK', 'PASS')


def preflight():
    require(Path(gt('rev-parse', '--show-toplevel')).resolve() == ROOT, 'WRONG_ROOT')
    require(gt('branch','--show-current') == 'develop', 'DEVELOP_REQUIRED')
    head = gt('rev-parse','HEAD')
    require(head == gt('rev-parse','origin/develop'), 'REMOTE_HEAD_MISMATCH')
    require(subprocess.run(['git','merge-base','--is-ancestor',BASE,head],cwd=ROOT).returncode == 0,
            'REVIEWED_BASE_NOT_ANCESTOR')
    require(subprocess.run(['git','merge-base','--is-ancestor',REVIEWED_HEAD,head],cwd=ROOT).returncode == 0,
            'REVIEWED_COMMITTED_HEAD_NOT_ANCESTOR')
    require(not git('diff','--cached','--name-only'), 'STAGED_CHANGES_PRESENT')
    require(not os.environ.get('PYTEST_ADDOPTS','').strip(), 'PYTEST_ADDOPTS_REQUIRES_REVIEW')
    manifest = json.loads((ROOT/PACKAGE/'reviewed_manifest.json').read_text(encoding='utf-8'))
    known = set(manifest['updated']) | set(manifest['package_files']) | {CACHE}
    def allowed(path):
        return path in known or path.startswith(PACKAGE + '/')
    for args in (('diff','--name-only',BASE,head), ('diff','--name-only','HEAD'),
                 ('ls-files','--others','--exclude-standard')):
        for path in gt(*args).splitlines():
            require(allowed(path), 'UNREVIEWED_CHANGE:'+path)
    for path, pin in manifest['base_pins'].items():
        require(gt('rev-parse',BASE+':'+path) == pin, 'BASE_PIN_MISMATCH:'+path)
        require(norm((ROOT/path).read_bytes()) == norm(git('show',BASE+':'+path)), 'SOURCE_CHANGED:'+path)
    for path, change in manifest['updated'].items():
        require(gt('rev-parse',BASE+':'+path) == change['pin'], 'BASE_PIN_MISMATCH:'+path)
        source = norm(git('show',BASE+':'+path)).decode('utf-8')
        require(source.count(change['old']) == 1, 'BASE_ANCHOR_MISMATCH:'+path)
        expected = source.replace(change['old'],change['new'],1).encode('utf-8')
        require(norm((ROOT/path).read_bytes()) == expected, 'REVIEWED_CHANGE_NOT_APPLIED:'+path)
    for path, pin in manifest['package_files'].items():
        require(digest((ROOT/path).read_bytes()) == pin, 'PACKAGE_FILE_MISMATCH:'+path)
    check_reviewed_diff()
    from homotopy_groups import TodaPrimaryGroup
    from stable_rules import is_in_toda_stable_range
    return head, scope(ROOT/'data/sphere.csv', lambda n,k: is_in_toda_stable_range(TodaPrimaryGroup(n+k,n)))


def completed(row):
    return (row['status'] == 'complete' and row['web_key'] == 'generic-complete-proof'
            and row['trust_verified'] is True and row['open_goal_count'] == 0
            and row['target_given_count'] == 0 and row.get('typed_root_matches') is True
            and type(row.get('model_citation_count')) is int and row['model_citation_count'] > 0)


def measure(n,k):
    require((n,k) in CASES,'WORKER_OUTSIDE_SCOPE')
    if (n,k) == BOUNDARY:
        from phase178_r27_stable_boundary_source_first_audit.audit import observe
        row = observe()
        row['typed_root_matches'] = row['gate'] == 'PASS_R27_STABLE_BOUNDARY_VERIFIED_COMPLETE'
    else:
        from phase179_r1_source_first_audit import audit as r1
        from phase179_r17_cited_short_exact_nonzero_public.tests.test_public import capture_public_result
        from phase169_r10e4_ordered_db_prior.db_prior import exact_prior_database_result
        from phase179_r31_multiple_equality_public.tests.test_public import ancestry
        from proof import ProofRule
        with patch.object(r1,'TARGETS',TARGETS):
            row, context, result = capture_public_result(n,k)
        expected = exact_prior_database_result(n,k)
        roots = [s for s in result.proven_steps if result.conclusion is not None and s.conclusion == result.conclusion]
        row['typed_root_matches'] = (expected is not None and context['goal'] == expected == result.conclusion
                                     and len(roots) == 1 and roots[0].rule is ProofRule.INFERENCE)
        if row['typed_root_matches']:
            nodes = ancestry(roots[0])
            row['root_ancestor_count'] = len(nodes)
            row['root_given_count'] = sum(s.rule is ProofRule.GIVEN for s in nodes)
    row.update(n=n,k=k)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--worker', nargs=2, type=int)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--timeout', type=int, default=240)
    args = parser.parse_args()
    if args.worker is not None:
        require(args.output is not None,'OUTPUT_REQUIRED')
        store(args.output, measure(*args.worker))
        return 0
    base = Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir())/'EHPProofTracerAudit'/PACKAGE
    base.mkdir(parents=True,exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix='attempt_',dir=base))
    report = {'gate':'FAIL_PHASE179_CLOSEOUT_MEASUREMENT','groups':[], 'full_pytest':'NOT_RUN', 'dry_run':args.dry_run}
    try:
        from phase178_r1_k6_source_first_audit.audit import snapshot
        before = snapshot()
        head, inventory = preflight()
        report.update(head=head,scope=inventory)
        emit('HEAD',head)
        emit('REVIEWED_SOURCES','VERIFIED')
        emit('SCOPE',json.dumps(inventory,ensure_ascii=False))
        require(args.timeout > 0,'INVALID_TIMEOUT')
        if args.dry_run:
            report['gate']='PASS_PHASE179_CLOSEOUT_DRYRUN'
        else:
            for n,k in CASES:
                path = folder/f'n{n}_k{k}.json'
                try:
                    subprocess.run([sys.executable,'-B','-m',PACKAGE+'.audit','--worker',str(n),str(k),'--output',str(path)],
                                   cwd=ROOT,check=True,timeout=args.timeout)
                    row = json.loads(path.read_text(encoding='utf-8'))
                    summary = {key:row.get(key) for key in ('status','web_key','trust_verified','open_goal_count',
                               'target_given_count','proven_step_count','root_ancestor_count','root_given_count',
                               'model_citation_count','typed_root_matches','conclusion')}
                    summary.update(n=n,k=k,detail=str(path),verified_complete=completed(row))
                except Exception as exc:
                    summary = dict(n=n,k=k,verified_complete=False,error=repr(exc))
                report['groups'].append(summary)
                emit('GROUP',json.dumps(summary,ensure_ascii=False))
                store(folder/'report.json',report)
            report['complete_count'] = sum(r['verified_complete'] for r in report['groups'])
            emit('COMPLETE_COUNT',report['complete_count'])
            emit('MEASURED_COUNT',len(CASES))
            require(report['complete_count']==len(CASES),'INCOMPLETE_OR_UNVERIFIED_CASES')
            report['gate']='PASS_PHASE179_CLOSEOUT_MEASUREMENT'
        require(snapshot()==before and preflight()[0]==head,'AUDIT_CHANGED_REPOSITORY')
    except Exception as exc:
        report.update(gate='FAIL_PHASE179_CLOSEOUT_MEASUREMENT',error=repr(exc),traceback=traceback.format_exc())
        emit('ERROR',repr(exc))
    store(folder/'report.json',report)
    emit('REPORT',folder/'report.json')
    emit('NEW_MATH_RULES',0)
    emit('NEW_GIVEN_COUNT',0)
    emit('FULL_PYTEST','NOT_RUN')
    emit('GATE',report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__ == '__main__':
    raise SystemExit(main())
```

## tests/test_audit.py

```python
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from phase179_closeout_measurement import audit
from phase179_closeout_measurement.audit import CASES, TARGETS, BOUNDARY, completed, scope, ROOT


def test_registered_scope():
    inventory = scope(ROOT/'data/sphere.csv',lambda n,k:n>=k+2)
    assert inventory['nonstable_7']==TARGETS[:-1]
    assert inventory['stable_base_7']==(9,7)
    assert inventory['stable_base_6']==BOUNDARY
    assert len(CASES)==9
    assert all(n>9 and k==7 for n,k in inventory['higher_registered_stable_7_not_measured'])


def test_complete_gate_requires_every_trust_condition():
    row = dict(status='complete',web_key='generic-complete-proof',trust_verified=True,
               open_goal_count=0,target_given_count=0,typed_root_matches=True,model_citation_count=6)
    assert completed(row)
    for key,value in (('status','partial'),('web_key','generic-partial-proof'),('trust_verified',False),
                      ('open_goal_count',1),('target_given_count',1),('typed_root_matches',False),
                      ('model_citation_count',0)):
        assert not completed(dict(row,**{key:value}))


def test_reviewed_diff_accepts_only_pinned_historical_eof():
    old = SimpleNamespace(returncode=2,
                          stdout=(audit.REVIEWED_WHITESPACE + '\n').encode('utf-8'), stderr=b'')
    clean = SimpleNamespace(returncode=0, stdout=b'', stderr=b'')
    with patch.object(audit, 'gt', return_value=audit.REVIEWED_DOC_BLOB), \
         patch.object(audit.subprocess, 'run', side_effect=(old, clean)) as run:
        audit.check_reviewed_diff()
    assert run.call_count == 2
    assert run.call_args_list[0].args[0][-2:] == [audit.BASE, audit.REVIEWED_HEAD]
    assert run.call_args_list[1].args[0][-1] == audit.REVIEWED_HEAD


def test_reviewed_diff_rejects_other_errors_and_new_whitespace():
    old = SimpleNamespace(returncode=2,
                          stdout=(audit.REVIEWED_WHITESPACE + '\n').encode('utf-8'), stderr=b'')
    other = SimpleNamespace(returncode=2,
                            stdout=b'other.py:1: trailing whitespace.\n', stderr=b'')
    mixed = SimpleNamespace(returncode=2, stdout=old.stdout + other.stdout, stderr=b'')
    with patch.object(audit, 'gt', return_value=audit.REVIEWED_DOC_BLOB):
        for result in (other, mixed):
            with patch.object(audit.subprocess, 'run', return_value=result):
                with pytest.raises(RuntimeError, match='UNREVIEWED_HISTORICAL_DIFF_CHECK'):
                    audit.check_reviewed_diff()
        with patch.object(audit.subprocess, 'run', side_effect=(old, other)):
            with pytest.raises(RuntimeError, match='NEW_DIFF_CHECK_FAILED'):
                audit.check_reviewed_diff()
    with patch.object(audit, 'gt', return_value='wrong'):
        with pytest.raises(RuntimeError, match='REVIEWED_DOCUMENT_BLOB_MISMATCH'):
            audit.check_reviewed_diff()
```

## run.ps1

```powershell
param([switch]$DryRun)
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path -Parent $PSScriptRoot)
try {
    if ($DryRun) {
        python -B -m phase179_closeout_measurement.audit --dry-run
        if ($LASTEXITCODE -ne 0) { throw 'Closeout Measurement DryRun failed' }
    } else {
        python -B -m pytest -q -p no:cacheprovider --import-mode=importlib phase179_closeout_measurement/tests/test_audit.py
        if ($LASTEXITCODE -ne 0) { throw 'Closeout Measurement focused pytest failed' }
        python -B -m phase179_closeout_measurement.audit
        if ($LASTEXITCODE -ne 0) { throw 'Closeout Measurement failed' }
    }
} finally {
    Pop-Location
}
```
