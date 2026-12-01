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
