"""Recover an applied R11R1 without overwriting its real pre-change audit."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess

from phase179_r11r1_generator_notation.apply import (
    PACKAGE, ROOT, R10, R11, PATCHES, git, reviewed_sources,
)

OBSOLETE = json.loads((PACKAGE / 'obsolete_test_patch.json').read_text(encoding='utf-8'))
RECOVERY_PATHS = (
    'phase176_r3r58r1_public_finite_cyclic_lift_display/apply.py',
    'phase176_r3r57_composite_hopf_display_isolated/audit.py',
)
OLD_KERNEL = r'\ker(\Delta:\pi_{12}^{9}\to \pi_{10}^{4})=\langle 4\nu_{9}\rangle'


def check_saved_baseline(folder):
    """Require the original R11 audit, not a new audit after the patch."""
    path = folder / 'before.json'
    if not path.is_file():
        raise RuntimeError('ORIGINAL_R11R1_BASELINE_MISSING:' + str(path))
    report = json.loads(path.read_text(encoding='utf-8'))
    expected = {'status': 'complete', 'web_key': 'generic-complete-proof',
                'trust_verified': True, 'open_goal_count': 0, 'target_given_count': 0,
                'proven_step_count': 13, 'model_citation_count': 6}
    if (report.get('head') != git('rev-parse', 'HEAD')
            or report.get('direct') != OLD_KERNEL
            or any(report.get('proof', {}).get(k) != v for k, v in expected.items())
            or any(OLD_KERNEL not in report.get(k, '') for k in ('complete', 'partial_prefix'))
            or not report.get('citation_rows')
            or not report.get('proof', {}).get('tree')):
        raise RuntimeError('ORIGINAL_R11R1_BASELINE_INVALID')
    return path


def recovery_changes():
    """Accept only exact R11R1 or corrected states, with no unrelated edits."""
    if git('branch', '--show-current') != 'develop':
        raise RuntimeError('DEVELOP_REQUIRED')
    if git('rev-parse', 'HEAD') != git('rev-parse', 'origin/develop'):
        raise RuntimeError('COMMIT_AND_PUSH_R11_FIRST')
    if subprocess.call(['git', 'merge-base', '--is-ancestor', R10, 'HEAD'], cwd=ROOT):
        raise RuntimeError('R10_ANCESTRY_REQUIRED')
    if not git('ls-tree', '-r', '--name-only', 'HEAD', '--', R11):
        raise RuntimeError('R11_NOT_COMMITTED')
    obsolete = OBSOLETE['path']
    unrelated = set(git('diff', '--name-only', 'HEAD').splitlines()) - set(PATCHES) - {obsolete}
    if unrelated:
        raise RuntimeError('UNRELATED_TRACKED_CHANGES:' + ','.join(sorted(unrelated)))
    changes = {}
    for path in PATCHES:
        raw = (ROOT / path).read_bytes()
        before, after = reviewed_sources(path, raw)
        if path in RECOVERY_PATHS:
            changes[path] = (raw, after)
        elif raw != after:
            raise RuntimeError('ORIGINAL_R11R1_NOT_APPLIED:' + path)
    raw = (ROOT / obsolete).read_bytes()
    before, after = reviewed_sources(obsolete, raw, spec=OBSOLETE['spec'])
    changes[obsolete] = (raw, before)
    return changes


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--folder', required=True, type=Path)
    args = parser.parse_args()
    baseline = check_saved_baseline(args.folder)
    baseline_raw = baseline.read_bytes()
    changes = recovery_changes()
    if not args.dry_run:
        if (baseline.read_bytes() != baseline_raw
                or any((ROOT / path).read_bytes() != raw for path, (raw, _) in changes.items())):
            raise RuntimeError('SOURCE_OR_BASELINE_CHANGED_DURING_PREFLIGHT')
        written = []
        try:
            for path, (raw, new) in changes.items():
                if raw != new:
                    written.append(path)
                    (ROOT / path).write_bytes(new)
        except BaseException:
            for path in reversed(written):
                (ROOT / path).write_bytes(changes[path][0])
            raise
    print('PHASE179_R11R1R1_HEAD=' + git('rev-parse', 'HEAD'))
    print('PHASE179_R11R1R1_ORIGINAL_BASELINE=PRESERVED')
    print('PHASE179_R11R1R1_RECOVERY_FILE_COUNT=' + str(sum(a != b for a, b in changes.values())))
    print('PHASE179_R11R1R1_PATCH=' + ('DRYRUN_PASS' if args.dry_run else 'APPLIED_OR_ALREADY_PRESENT'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
