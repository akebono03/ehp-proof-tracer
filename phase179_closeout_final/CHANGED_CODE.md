# Phase 179 Closeout Final — コード全文

変更対象：新規監査パッケージのみ。既存数学コードは変更しない。5文書の追加節は sections/ に全文を収録し、実行後に元の全文と結合する。

## `__init__.py`

```python
"""Phase 179 final closeout."""
```

## `finalize.py`

```python
"""Phase 179 final gate: consume saved measurement, run active suite once, write full documents."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import traceback
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
PACKAGE = HERE.name
BASE = 'ca12ccca44aafab0ed0a0c76681d1f2d4086609f'
DOCS = {
    'README.md': ('2953bc4056649bd8a79aea4d8bc38eb863c4fc26', 'readme.md',
                  '## Current development status — Phase 178 formally closed (active scope)',
                  '## Historical development status — Phase 178 formally closed (active scope)'),
    'docs/design.md': ('544d5525f5c9f8846231143f74d7e162b145a7cc', 'design.md',
                       '## Phase 178 の現行設計と終了監査の境界',
                       '## Phase 178 終了時の設計と監査の境界（履歴）'),
    'docs/development_log.md': ('173fd498b5b466233035634ae9400d351dc248b2', 'development_log.md', None, None),
    'docs/roadmap.md': ('e47cfd48f98eb48739c1b6458fd3be2f6fa85da8', 'roadmap.md',
                        '## Phase 178 正式終了後の現在地と Phase 179 の境界',
                        '## Phase 178 正式終了時の現在地と Phase 179 の境界（履歴）'),
    'docs/proof_records.md': ('8823e63c53621ae4ace9771197b032293d87dfcd', 'proof_records.md', None, None),
}
EXPECTED = {(8, 6): (14, 4, 4), (2, 7): (3, 2, 2), (3, 7): (19, 5, 5),
            (4, 7): (7, 3, 3), (5, 7): (13, 6, 6), (6, 7): (11, 4, 4),
            (7, 7): (11, 4, 4), (8, 7): (5, 4, 4), (9, 7): (19, 6, 6)}
HIGHER = [(n, 7) for n in (10, 11, *range(13, 52, 2))]
MARKER = '<!-- PHASE179_FINAL_CLOSEOUT_20261201 -->'
FIELDS = ('status', 'web_key', 'trust_verified', 'open_goal_count', 'target_given_count',
          'proven_step_count', 'root_ancestor_count', 'root_given_count', 'model_citation_count',
          'typed_root_matches', 'conclusion', 'n', 'k')


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def emit(key, value):
    print('PHASE179_FINAL_' + key + '=' + str(value), flush=True)


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def gt(*args):
    return git(*args).decode('utf-8').strip()


def norm(data):
    return data.replace(b'\r\n', b'\n')


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def store(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def snapshot():
    return (git('rev-parse', 'HEAD'), git('diff', '--binary', 'HEAD'),
            git('diff', '--cached', '--binary'), git('status', '--porcelain', '--untracked-files=all'))


def check_measurement(report_path):
    raw = report_path.read_bytes()
    report = json.loads(raw.decode('utf-8-sig'))
    require(report['gate'] == 'PASS_PHASE179_CLOSEOUT_MEASUREMENT' and report['dry_run'] is False
            and report['head'] == BASE and report['full_pytest'] == 'NOT_RUN'
            and report['complete_count'] == 9, 'MEASUREMENT_NOT_REVIEWED_PASS')
    scope = report['scope']
    require(scope['registered_7_count'] == 30
            and [tuple(p) for p in scope['measured_cases']] == list(EXPECTED)
            and [tuple(p) for p in scope['nonstable_7']] == [(n, 7) for n in range(2, 9)]
            and tuple(scope['stable_base_6']) == (8, 6) and tuple(scope['stable_base_7']) == (9, 7)
            and [tuple(p) for p in scope['higher_registered_stable_7_not_measured']] == HIGHER,
            'MEASUREMENT_SCOPE_CHANGED')
    groups = report['groups']
    require([(r['n'], r['k']) for r in groups] == list(EXPECTED), 'MEASURED_CASES_CHANGED')
    detail_hashes = {}
    for row in groups:
        case = (row['n'], row['k'])
        steps, given, cites = EXPECTED[case]
        require(row['status'] == 'complete' and row['web_key'] == 'generic-complete-proof'
                and row['trust_verified'] is True and row['verified_complete'] is True
                and row['typed_root_matches'] is True and row['open_goal_count'] == 0
                and row['target_given_count'] == 0 and row['proven_step_count'] == steps
                and row['root_ancestor_count'] == steps and row['root_given_count'] == given
                and row['model_citation_count'] == cites and row['conclusion'] is not None,
                'MEASUREMENT_CASE_CHANGED:' + str(case))
        expected = report_path.parent / ('n%d_k%d.json' % case)
        require(Path(row['detail']).resolve() == expected.resolve(), 'DETAIL_PATH_CHANGED:' + str(case))
        detail_raw = expected.read_bytes()
        detail = json.loads(detail_raw.decode('utf-8-sig'))
        require(all(row[field] == detail[field] for field in FIELDS), 'DETAIL_MISMATCH:' + str(case))
        detail_hashes[expected.name] = sha256(detail_raw)
    return report, sha256(raw), detail_hashes


def preflight(report_path):
    require(Path(gt('rev-parse', '--show-toplevel')).resolve() == ROOT, 'WRONG_ROOT')
    require(gt('branch', '--show-current') == 'develop', 'DEVELOP_REQUIRED')
    head = gt('rev-parse', 'HEAD')
    require(head == gt('rev-parse', 'origin/develop'), 'REMOTE_HEAD_MISMATCH')
    require(subprocess.run(['git', 'merge-base', '--is-ancestor', BASE, head], cwd=ROOT).returncode == 0,
            'REVIEWED_BASE_NOT_ANCESTOR')
    require(not git('status', '--porcelain', '--untracked-files=no'), 'TRACKED_WORKTREE_NOT_CLEAN')
    require(not os.environ.get('PYTEST_ADDOPTS', '').strip(), 'PYTEST_ADDOPTS_REQUIRES_REVIEW')
    manifest = json.loads((HERE / 'measurement_manifest.json').read_text(encoding='utf-8'))
    own = {p.relative_to(ROOT).as_posix() for p in HERE.rglob('*') if p.is_file()}
    allowed = set(manifest) | own
    # Only the exact measurement distribution may be committed after the reviewed proof HEAD.
    require(set(gt('diff', '--name-only', BASE, head).splitlines()) <= set(manifest), 'UNREVIEWED_COMMITTED_CHANGES')
    require(set(gt('ls-files', '--others', '--exclude-standard').splitlines()) <= allowed,
            'UNRELATED_UNTRACKED_FILES')
    for path, expected in manifest.items():
        require(sha256(norm((ROOT / path).read_bytes())) == expected, 'MEASUREMENT_PACKAGE_CHANGED:' + path)
    for path, (pin, _, _, _) in DOCS.items():
        require(gt('rev-parse', head + ':' + path) == pin, 'DOCUMENT_BLOB_CHANGED:' + path)
        # The pinned design blob has historical mixed CRCRLF/CRLF/LF.
        # Compare content independently of checkout line-ending conversion.
        local = re.sub(rb'\r+\n', b'\n', (ROOT / path).read_bytes())
        committed = re.sub(rb'\r+\n', b'\n', git('show', head + ':' + path))
        require(local == committed, 'DOCUMENT_WORKTREE_CHANGED:' + path)
    git('-c', 'core.whitespace=blank-at-eol,blank-at-eof,space-before-tab', 'diff', '--check', BASE)
    report, digest, details = check_measurement(report_path)
    require((ROOT / 'tests').is_dir(), 'ACTIVE_TESTS_MISSING')
    return head, report, digest, details


def render_document(original, template, before, after, values):
    """Keep the entire existing file; prepend the current section or append history."""
    require(MARKER.encode('utf-8') not in original, 'DUPLICATE_PHASE179_SECTION')
    # The historical design blob contains mixed CRLF/CRCRLF/LF. Preserve
    # old bytes, but use LF for every new or changed line to avoid new
    # git diff --check whitespace failures even without autocrlf.
    newline = b'\n'
    block = template
    for token, value in values.items():
        block = block.replace('@' + token + '@', str(value))
    require(not re.search(r'@[A-Z_]+@', block), 'UNRESOLVED_DOCUMENT_TOKEN')
    content = block.strip().replace('\n', newline.decode('ascii')).encode('utf-8')
    if before is None:
        separator = newline if original.endswith(newline) else newline * 2
        return original + separator + content + newline
    old, new = before.encode('utf-8'), after.encode('utf-8')
    require(original.count(old) == 1, 'HISTORICAL_HEADING_CHANGED')
    # Change only the unique heading, including its terminator.
    heading = re.compile(re.escape(old) + rb'\r*\n')
    updated, count = heading.subn(lambda match: new + newline, original, count=1)
    require(count == 1, 'HISTORICAL_HEADING_TERMINATOR_CHANGED')
    split = updated.index(b'\n') + 1
    return updated[:split] + newline + content + newline * 2 + updated[split:].lstrip(b'\r\n')


def validate_templates(originals, values):
    return {path: render_document(originals[path], (HERE / 'sections' / spec[1]).read_text(encoding='utf-8'),
                                  spec[2], spec[3], values) for path, spec in DOCS.items()}


def run_active_tests(folder):
    stdout = folder / 'pytest_stdout.txt'
    stderr = folder / 'pytest_stderr.txt'
    junit = folder / 'pytest_junit.xml'
    command = [sys.executable, '-B', '-m', 'pytest', '-q', '--tb=short', '--disable-warnings',
               '-p', 'no:cacheprovider', '--junitxml=' + str(junit), 'tests']
    emit('FULL_PYTEST_COMMAND', subprocess.list2cmdline(command))
    env = dict(os.environ, PYTHONIOENCODING='utf-8', PYTHONDONTWRITEBYTECODE='1')
    with stdout.open('wb') as out, stderr.open('wb') as err:
        completed = subprocess.run(command, cwd=ROOT, env=env, stdout=out, stderr=err, timeout=1800)
    out_raw, err_raw = stdout.read_bytes(), stderr.read_bytes()
    print(out_raw.decode('utf-8', errors='replace'), end='', flush=True)
    if err_raw:
        print(err_raw.decode('utf-8', errors='replace'), end='', file=sys.stderr, flush=True)
    summary = {'command': command, 'returncode': completed.returncode,
               'stdout_sha256': sha256(out_raw), 'stderr_sha256': sha256(err_raw)}
    if junit.is_file():
        summary['junit_sha256'] = sha256(junit.read_bytes())
    store(folder / 'pytest_result.json', summary)
    require(completed.returncode == 0 and junit.is_file(), 'ACTIVE_PYTEST_FAILED')
    text = out_raw.decode('utf-8', errors='replace')
    matches = [line.strip('= \r\n') for line in text.splitlines() if re.search(r'\b\d+ passed\b', line)]
    require(bool(matches), 'PYTEST_PASS_SUMMARY_MISSING')
    last = matches[-1]
    match = re.search(r'\b(\d+) passed\b', last)
    require(match is not None and int(match.group(1)) > 0, 'EMPTY_ACTIVE_SUITE')
    tree = ET.parse(junit).getroot()
    suites = [tree] if tree.tag == 'testsuite' else list(tree.findall('testsuite'))
    require(bool(suites), 'JUNIT_SUITE_MISSING')
    require(all(int(s.get('failures', '0')) == int(s.get('errors', '0')) == 0 for s in suites),
            'JUNIT_FAILURES_PRESENT')
    summary.update(summary=last, passed=int(match.group(1)),
                   junit_tests=sum(int(s.get('tests', '0')) for s in suites),
                   junit_skipped=sum(int(s.get('skipped', '0')) for s in suites))
    store(folder / 'pytest_result.json', summary)
    return summary


def apply_documents(folder, originals, updated):
    """Export five full files and retain originals; restore all if application fails."""
    output = folder / 'full_documents'
    backup = folder / 'original_documents'
    for path in DOCS:
        for base, data in ((output, updated[path]), (backup, originals[path])):
            destination = base / path
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(data)
    archive = folder / 'Phase179_full_documents.zip'
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED) as z:
        for path in DOCS:
            z.write(output / path, path)
    with zipfile.ZipFile(archive) as z:
        require(z.testzip() is None and set(z.namelist()) == set(DOCS), 'DOCUMENT_ZIP_INVALID')
    for path, original in originals.items():
        require((ROOT / path).read_bytes() == original, 'DOCUMENT_CHANGED_DURING_GATE:' + path)
    written = []
    try:
        for path, content in updated.items():
            written.append(path)
            (ROOT / path).write_bytes(content)
        require(all((ROOT / p).read_bytes() == content for p, content in updated.items()), 'DOCUMENT_WRITE_MISMATCH')
        require(set(gt('diff', '--name-only', 'HEAD').splitlines()) == set(DOCS), 'UNEXPECTED_FINAL_DIFF')
        git('diff', '--check')
    except Exception:
        for path in written:
            (ROOT / path).write_bytes(originals[path])
        raise
    return archive, {path: sha256(data) for path, data in updated.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--measurement-report', type=Path, required=True)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    folder = None
    report = {'gate': 'FAIL_PHASE179_CLOSEOUT_FINAL', 'full_pytest': 'NOT_RUN'}
    try:
        head, measurement, digest, details = preflight(args.measurement_report.resolve())
        originals = {p: (ROOT / p).read_bytes() for p in DOCS}
        values = dict(HEAD=head, MEASUREMENT_SHA=digest, PYTEST_SUMMARY='UNEXECUTED_PREVIEW',
                      STDOUT_SHA='UNEXECUTED_PREVIEW', STDERR_SHA='UNEXECUTED_PREVIEW', JUNIT_SHA='UNEXECUTED_PREVIEW')
        validate_templates(originals, values)
        emit('MEASUREMENT', 'VERIFIED_9_OF_9')
        emit('HEAD', head)
        emit('MEASUREMENT_SHA256', digest)
        emit('DOCUMENT_BASES', 'VERIFIED_5_OF_5')
        if args.dry_run:
            emit('FULL_PYTEST', 'NOT_RUN')
            emit('GATE', 'PASS_PHASE179_CLOSEOUT_FINAL_DRYRUN')
            return 0
        # A single attempt is bound to this saved measurement. Do not silently repeat the active suite.
        base = Path(os.environ.get('LOCALAPPDATA') or args.measurement_report.resolve().parent) / 'EHPProofTracerAudit' / PACKAGE
        base.mkdir(parents=True, exist_ok=True)
        attempt = base / ('measurement_' + digest[:20])
        attempt.mkdir(exist_ok=False)
        folder = attempt
        report.update(head=head, measurement_sha256=digest, detail_sha256=details,
                      measurement_report=str(args.measurement_report.resolve()), measured_count=9,
                      full_pytest='STARTED', documents='NOT_APPLIED')
        store(folder / 'report.json', report)
        before = snapshot()
        pytest = run_active_tests(folder)
        report.update(full_pytest='PASS', pytest=pytest)
        require(snapshot() == before, 'ACTIVE_TESTS_CHANGED_REPOSITORY')
        # Revalidate the exact saved evidence and original inputs after the test run.
        head2, _, digest2, details2 = preflight(args.measurement_report.resolve())
        require((head2, digest2, details2) == (head, digest, details), 'FINAL_INPUTS_CHANGED')
        values.update(PYTEST_SUMMARY=pytest['summary'], STDOUT_SHA=pytest['stdout_sha256'],
                      STDERR_SHA=pytest['stderr_sha256'], JUNIT_SHA=pytest['junit_sha256'])
        updated = validate_templates(originals, values)
        archive, hashes = apply_documents(folder, originals, updated)
        report.update(gate='PASS_PHASE179_CLOSEOUT_FINAL', documents='APPLIED', document_sha256=hashes,
                      full_documents_zip=str(archive), root_ancestor_count=102, root_given_count=38,
                      root_inference_count=64, model_citation_count=38)
        emit('FULL_PYTEST', 'PASS')
        emit('PYTEST_SUMMARY', pytest['summary'])
        emit('FULL_DOCUMENTS_ZIP', archive)
        emit('DOCUMENT_COUNT', len(hashes))
    except Exception as exc:
        report.update(error=repr(exc), traceback=traceback.format_exc())
        if report['full_pytest'] == 'STARTED':
            report['full_pytest'] = 'FAILED_OR_INTERRUPTED'
        emit('ERROR', repr(exc))
    if folder is not None:
        store(folder / 'report.json', report)
        emit('REPORT', folder / 'report.json')
    emit('NEW_MATH_RULES', 0)
    emit('NEW_GIVEN_COUNT', 0)
    emit('GATE', report['gate'])
    return 0 if report['gate'] == 'PASS_PHASE179_CLOSEOUT_FINAL' else 1


if __name__ == '__main__':
    raise SystemExit(main())
```

## `tests/test_finalize.py`

```python
"""Pure closeout contract tests; no EHP searches or active-suite execution."""
import json
from pathlib import Path
import subprocess

import pytest

from phase179_closeout_final import finalize as f


def sample_report(folder):
    rows = []
    for (n, k), (steps, given, cites) in f.EXPECTED.items():
        detail = folder / f'n{n}_k{k}.json'
        row = dict(n=n, k=k, status='complete', web_key='generic-complete-proof',
                   trust_verified=True, open_goal_count=0, target_given_count=0,
                   proven_step_count=steps, root_ancestor_count=steps,
                   root_given_count=given, model_citation_count=cites,
                   typed_root_matches=True, conclusion={'synthetic': [n, k]})
        f.store(detail, row)
        rows.append(dict(row, detail=str(detail), verified_complete=True))
    report = folder / 'report.json'
    f.store(report, dict(gate='PASS_PHASE179_CLOSEOUT_MEASUREMENT', dry_run=False,
                        head=f.BASE, full_pytest='NOT_RUN', complete_count=9,
                        groups=rows, scope=dict(registered_7_count=30,
                            measured_cases=list(f.EXPECTED), nonstable_7=[(n,7) for n in range(2,9)],
                            stable_base_6=(8,6), stable_base_7=(9,7),
                            higher_registered_stable_7_not_measured=f.HIGHER)))
    return report


def test_saved_report_and_all_nine_details(tmp_path):
    path = sample_report(tmp_path)
    report, digest, details = f.check_measurement(path)
    assert report['complete_count'] == 9 and len(digest) == 64 and len(details) == 9
    detail = tmp_path / 'n9_k7.json'
    value = json.loads(detail.read_text())
    value['root_ancestor_count'] = 18
    f.store(detail, value)
    with pytest.raises(RuntimeError, match='DETAIL_MISMATCH'):
        f.check_measurement(path)


def test_refuses_nonpass_or_wrong_scope(tmp_path):
    path = sample_report(tmp_path)
    report = json.loads(path.read_text())
    report['gate'] = 'FAIL_PHASE179_CLOSEOUT_MEASUREMENT'
    f.store(path, report)
    with pytest.raises(RuntimeError, match='MEASUREMENT_NOT_REVIEWED_PASS'):
        f.check_measurement(path)
    report['gate'] = 'PASS_PHASE179_CLOSEOUT_MEASUREMENT'
    report['scope']['higher_registered_stable_7_not_measured'] = []
    f.store(path, report)
    with pytest.raises(RuntimeError, match='MEASUREMENT_SCOPE_CHANGED'):
        f.check_measurement(path)


def test_full_document_generation_and_append_only():
    values = dict(HEAD=f.BASE, MEASUREMENT_SHA='a'*64, PYTEST_SUMMARY='12 passed in 1.00s',
                  STDOUT_SHA='b'*64, STDERR_SHA='c'*64, JUNIT_SHA='d'*64)
    old = {path: ('# Title\n\n' + (spec[2] or '## History') + '\n\nold text\n\n').encode()
           for path, spec in f.DOCS.items()}
    updated = f.validate_templates(old, values)
    assert set(updated) == set(f.DOCS)
    for path, data in updated.items():
        assert f.MARKER.encode() in data and b'12 passed in 1.00s' in data and b'old text' in data
        if f.DOCS[path][2] is None:
            assert data.startswith(old[path])
    with pytest.raises(RuntimeError, match='DUPLICATE_PHASE179_SECTION'):
        f.validate_templates(updated, values)


def test_mixed_historical_design_no_new_whitespace_error(tmp_path):
    def git(*args):
        return subprocess.run(['git', *args], cwd=tmp_path, check=True, capture_output=True)
    git('init', '-q')
    git('config', 'user.name', 'Closeout Test')
    git('config', 'user.email', 'test@example.invalid')
    git('config', 'core.autocrlf', 'false')
    old = b'# Title\r\r\n\r\n## Old\r\n\r\nHistorical text\r\r\n'
    p = tmp_path / 'design.md'
    p.write_bytes(old)
    git('add', 'design.md')
    git('commit', '-qm', 'base')
    p.write_bytes(f.render_document(old, f.MARKER + '\n\n## New\n\nText', '## Old', '## History', {}))
    git('-c', 'core.whitespace=blank-at-eol,blank-at-eof,space-before-tab', 'diff', '--check')
    assert b'Historical text\r\r\n' in p.read_bytes()
```

## `run.ps1`

```powershell
param(
    [switch]$DryRun,
    [string]$MeasurementReport = "$env:LOCALAPPDATA\EHPProofTracerAudit\phase179_closeout_measurement\attempt_y9emjbxq\report.json"
)
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path -Parent $PSScriptRoot)
try {
    $scriptArgs = @('--measurement-report', $MeasurementReport)
    if ($DryRun) { $scriptArgs += '--dry-run' }
    python -B -m phase179_closeout_final.finalize @scriptArgs
    if ($LASTEXITCODE -ne 0) { throw 'Phase179 Closeout Final failed' }
} finally {
    Pop-Location
}
```
