"""Pinned R24 public connection with rollback on failed verification."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback

from phase179_r24_finite_cyclic_full_order_public.apply import (
    NAMES, ROOT, PACKAGE, blob, normalize, plan, write_full_code,
)

HEAD = 'f9c5105700b350575cd3a050f3e9137a8972db73'
PINS = {
    'phase179_r23_finite_cyclic_full_order_expansion_isolated/rule.py': 'f2e410ef1a5aa60c015e1bb885d10231deff536e',
    'phase179_r23_finite_cyclic_full_order_expansion_isolated/tests/test_rule.py': '3d27475efc8df8e1821b4d82833917d0d6418405',
    'phase179_r23_finite_cyclic_full_order_expansion_isolated/audit.py': '8d0bcb4a270a93fa2d23414a31b3714786901a1d',
    'phase179_r17_cited_short_exact_nonzero_public/provider.py': '61b6b176498740b0e95150139240c7416a4837e5',
    'phase179_r17_cited_short_exact_nonzero_public/apply.py': 'e514d2cdd07a5d12b58a1aed1d09f9a92b8ae16e',
    'phase168_r3_41p13_trust_boundary/verification.py': '547464846ce574d227092a4aacb895d2e2dfefca',
    'phase179_r1_source_first_audit/audit.py': '8bc6a616e466803836623fd20b5a5a9f4b9ae201',
    'phase165_r12_r2_quotient_rules.py': '2b3e8e0449382e9245ee22f08501e9cede0a5b59',
    'phase165_r57_r11_proof_order_gate.py': '1ad9dfe8bb3da061cbee0dbd7a11c196f3f50604',
    'phase171_r2j_r4_r8_cyclic_structure/source.py': '737ffe8af9b7f4180f73d4d5ef6de3d22592f8d4',
    'phase171_r2j_r4_r9_r7_public_cyclic_root/source.py': '45c61377773c098b3e450c83d1b736dab26037de',
    'phase171_r2j_r4_r9_r9_public_cyclic_structure/source.py': 'bd9f28e6ccd93b343bc6124779e1b0fe08f8795b',
    'phase171_r2j_r4_r9_r9_public_cyclic_structure/tests/test_audit.py': 'b07767388955e5f0929ea669c8a022a2c9e7a6bf',
    'phase179_r22_double_element_order_isolated/rule.py': '0747aff5588625d089e88159b2d5ce4fa346b75f',
    'phase179_r22_double_element_order_isolated/tests/test_rule.py': '21957b60b63c2c57ced518cb1c176ea7ba2c38ec',
    'phase179_r22_double_element_order_isolated/audit.py': '68140716aa603fbc3e5ae9a2f9800a2ccc2ac50d',
    'phase165_r52_r9_shared_math.py': 'e4e18dacbea18a91dfc744a40aa5964f9c68beb9',
    'phase169_r10e4_ordered_db_prior/db_prior.py': '2ff19f92e10608f210fdb5fd3718f9ef9c71d91d',
    'phase171_r2j_r4_r6_middle_cardinality/source.py': '5df4d3e247d1e3f9a578dd4fc9e7434c3d3f62eb',
    'phase171_r2j_r4_r7_nonzero_nu_order/source.py': '5862ffaa1cc4a6c1046bc153eb8893a75ced3e7a',
    'phase179_r14_cited_short_exact_cardinality_isolated/rule.py': '3dbac2561dcd449dc52da47287820dc4bb194725',
    'phase179_r14_cited_short_exact_cardinality_isolated/tests/test_source_and_rule.py': '1a7f493b6d8a54215264187978b126aa52950b32',
    'phase179_r15_cited_short_exact_cardinality_public/tests/test_public.py': '22766629dd55b0db16e3df98078097e253805abc',
    'phase179_r21_element_order_transfer_isolated/rule.py': 'b521fffac4630513a3d543c9caec07d798e28bf1',
    'phase179_r21_element_order_transfer_isolated/tests/test_rule.py': '0096cc3c0041cb61d3581f03abe26e648b1cdedb',
    'phase179_r21_element_order_transfer_isolated/audit.py': '24531563d76874a0975f624228d506dfacc93894',
    'phase179_r18r2_concise_nonzero_renderer/tests/test_display.py': 'a44e7fa5158f910c253aa6f38ce403dd59ec5872',
    'proof.py': '2eb683053eaf7146bd89afbc581a386af08b8060',
    'phase179_r12_lemma514_source_isolated/source.py': '474bc8e3a23b3fa7b1bd3a8843a9f86549b6748c',
    'phase179_r16_cited_short_exact_nonzero_isolated/rule.py': '1f180c2ed7e77265a919007e9d4cf6d22b12a1d9',
    'phase179_r16_cited_short_exact_nonzero_isolated/tests/test_rule.py': 'c20f11db6f46fa134a7f545be712c9a0bb05c386',
    'phase179_r17_cited_short_exact_nonzero_public/tests/test_public.py': 'aa9d2033606a8224639218eb56620170ed58c4f0',
    'phase179_r20_finite_cyclic_image_order_isolated/rule.py': 'ebef43463f6d97b44686ce93b29a37b869672552',
    'phase179_r20_finite_cyclic_image_order_isolated/tests/test_rule.py': 'c7b9bac4fdfe5c5ae577a111bcbed848543430a2',
    'phase179_r20_finite_cyclic_image_order_isolated/audit.py': 'a06ccda7c2a329dd9b255cd55bed6634fd6b8425',
}
TESTS = (
    PACKAGE + '/tests/test_public.py',
    'phase179_r23_finite_cyclic_full_order_expansion_isolated/tests/test_rule.py',
    'phase179_r22_double_element_order_isolated/tests/test_rule.py',
    'phase171_r2j_r4_r9_r9_public_cyclic_structure/tests/test_audit.py',
    'phase179_r21_element_order_transfer_isolated/tests/test_rule.py',
    'phase179_r20_finite_cyclic_image_order_isolated/tests/test_rule.py',
    'phase179_r15_cited_short_exact_cardinality_public/tests/test_public.py',
    'phase179_r16_cited_short_exact_nonzero_isolated/tests/test_rule.py',
    'phase179_r17_cited_short_exact_nonzero_public/tests/test_public.py',
    'phase179_r18r2_concise_nonzero_renderer/tests/test_display.py',
)


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def gt(*args):
    return git(*args).decode('utf-8').strip()


def emit(key, value):
    print('PHASE179_R24_' + key + '=' + str(value), flush=True)


def store(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def snapshot():
    return (git('status', '--porcelain', '-z'), git('diff', '--binary', 'HEAD'),
            git('diff', '--cached', '--binary'))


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
        committed = git('show', 'HEAD:' + path)
        require(blob(committed) == pin, 'COMMITTED_BLOB_CHANGED:' + path)
        require(normalize((ROOT / path).read_bytes()) == normalize(committed), 'WORKTREE_BLOB_CHANGED:' + path)
    require(all((ROOT / path).is_file() for path in TESTS), 'FOCUSED_TEST_MISSING')
    for path in (ROOT / PACKAGE).rglob('*.py'):
        compile(path.read_bytes(), str(path), 'exec')
    git('diff', '--check')
    emit('HEAD', HEAD)
    emit('SOURCE_PINS', 'VERIFIED')


def run_focused(folder):
    records = []
    for index, path in enumerate(TESTS, 1):
        emit('TEST_GROUP', path)
        log = folder / ('focused_%02d.txt' % index)
        with log.open('w', encoding='utf-8') as stream:
            proc = subprocess.run([sys.executable, '-B', '-m',
                'phase176_r3r46r1_prior_group_availability.pytest_runner', path],
                cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT, timeout=600)
        print(log.read_text(encoding='utf-8', errors='replace'), flush=True)
        records.append({'test': path, 'exit_code': proc.returncode, 'log': str(log)})
        require(proc.returncode == 0, 'FOCUSED_PYTEST_FAILED:' + path)
    return records


def observe(folder):
    from phase176_r3r46r1_prior_group_availability.pytest_runner import canonical_hopf_modules
    canonical_hopf_modules()
    from phase178_r1_k6_source_first_audit.audit import proof_tree
    from phase179_r17_cited_short_exact_nonzero_public.tests.test_public import (
        capture_public_result, verify_completed_ancestry,
    )
    from phase179_r24_finite_cyclic_full_order_public.tests.test_public import verify_n7_public
    from phase179_r24_finite_cyclic_full_order_public.historical import without_r24_public_connection
    report = {}
    for n in (6, 7):
        row, context, result = capture_public_result(n, 7)
        store(folder / ('n%d_public.json' % n), row)
        if n == 6:
            counts = verify_completed_ancestry(row, context, result)
            require(counts['root_ancestry_count'] == 11 and row['model_citation_count'] == 4,
                    'N6_PROOF_CHANGED')
        else:
            counts = verify_n7_public(row, context, result)
        for key in ('status', 'web_key', 'trust_verified', 'open_goal_count', 'target_given_count', 'model_citation_count'):
            emit('PUBLIC_N'+str(n)+'_'+key.upper(), row[key])
        emit('PUBLIC_N'+str(n)+'_ROOT_STEPS', counts['root_ancestry_count'])
        emit('PUBLIC_N'+str(n)+'_ROOT_GIVEN', counts['given_count'])
        emit('PUBLIC_N'+str(n)+'_ROOT_INFERENCE', counts['inference_count'])
        emit('PUBLIC_N'+str(n)+'_ROOT_RULE', counts['root_rule'])
        emit('PUBLIC_N'+str(n)+'_ANCESTRY', 'VERIFIED')
        report[str(n)] = {'public': row, 'counts': counts, 'accepted_tree': proof_tree(result.proven_steps)}
    with without_r24_public_connection():
        old, _, _ = capture_public_result(7, 7)
    require(old['status'] == 'search_failed' and old['web_key'] == 'generic-partial-proof'
            and old['open_goal_count'] == 3 and old['proven_step_count'] == 0
            and old['model_citation_count'] == 0 and old['target_given_count'] == 0
            and not old['trust_verified'], 'HISTORICAL_N7_FRONTIER_CHANGED')
    store(folder / 'n7_historical.json', old)
    emit('N7_HISTORICAL_FRONTIER', 'VERIFIED')
    emit('N6_COMPLETED_ANCESTRY', 'VERIFIED')
    emit('PUBLIC_PROOF_FROM_ACTUAL_SEARCH', 'YES')
    store(folder / 'measurement.json', report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--measure', type=Path)
    args = parser.parse_args()
    if args.measure is not None:
        observe(args.measure)
        return 0
    base = Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir()) / 'EHPProofTracerAudit' / PACKAGE
    base.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix='attempt_', dir=base))
    report = {'gate': 'FAIL_PHASE179_R24', 'head': HEAD, 'dry_run': args.dry_run,
              'full_pytest': 'NOT_RUN'}
    changes = {}
    applied = False
    try:
        before = snapshot()
        preflight()
        changes = plan()
        require(set(changes) == set(NAMES), 'CHANGE_SCOPE_MISMATCH')
        write_full_code(changes, folder)
        emit('FULL_CODE', folder / 'CODE_FULL_JA.md')
        if args.dry_run:
            require(snapshot() == before, 'DRYRUN_CHANGED_REPOSITORY')
            report['gate'] = 'PASS_PHASE179_R24_DRYRUN'
        else:
            applied = True
            for path, (_, updated) in changes.items():
                (ROOT / path).write_bytes(updated)
            proc = subprocess.run([sys.executable, '-B', '-m', PACKAGE + '.audit',
                                   '--measure', str(folder)], cwd=ROOT, timeout=600)
            require(proc.returncode == 0, 'PUBLIC_MEASUREMENT_FAILED')
            report['measurement'] = json.loads((folder / 'measurement.json').read_text(encoding='utf-8'))
            report['focused'] = run_focused(folder)
            actual = set(gt('diff', '--name-only', 'HEAD').splitlines())
            require(actual == set(changes), 'UNEXPECTED_TRACKED_FILE_CHANGE')
            require(not git('diff', '--cached', '--binary'), 'UNEXPECTED_STAGING')
            require(all((ROOT / path).read_bytes() == updated for path, (_, updated) in changes.items()),
                    'APPLIED_BYTES_CHANGED')
            git('diff', '--check')
            report['gate'] = 'PASS_PHASE179_R24_FINITE_CYCLIC_FULL_ORDER_PUBLIC'
        emit('TRACKED_FILES_CHANGED', 0 if args.dry_run else len(changes))
        emit('PRODUCTION_FILES_CHANGED', 0 if args.dry_run else 1)
        emit('HISTORICAL_TEST_FILES_CHANGED', 0 if args.dry_run else 4)
        emit('NEW_MATH_RULES', 0)
        emit('NEW_GIVEN_COUNT', 0)
        emit('NEW_PUBLIC_PROPOSERS', 4)
    except Exception as exc:
        report.update(gate='FAIL_PHASE179_R24', error=repr(exc), traceback=traceback.format_exc())
        emit('ERROR', repr(exc))
        if applied:
            for path, (original, _) in changes.items():
                (ROOT / path).write_bytes(original)
            report['rolled_back'] = snapshot() == before
            emit('ROLLBACK', 'VERIFIED' if report['rolled_back'] else 'REQUIRES_REVIEW')
    store(folder / 'report.json', report)
    emit('REPORT', folder / 'report.json')
    emit('FULL_PYTEST', 'NOT_RUN')
    emit('GATE', report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__ == '__main__':
    raise SystemExit(main())
