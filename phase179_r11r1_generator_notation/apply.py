"""Apply only exact, reviewed rendering and regression-test functions."""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
from pathlib import Path
import subprocess

PACKAGE = Path(__file__).resolve().parent
ROOT = PACKAGE.parent
R10 = '4646056c878eaac6493ef63f48e41fc4a01a9c98'
R11 = 'phase179_r11_lemma513_public_completion/'
PATCHES = json.loads((PACKAGE / 'patches.json').read_text(encoding='utf-8'))


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT).decode('utf-8').strip()


def blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode('ascii') + b'\0' + raw).hexdigest()


def normalize(raw):
    lf = raw.replace(b'\r\n', b'\n')
    if b'\r' in lf or (b'\r\n' in raw and raw != lf.replace(b'\n', b'\r\n')):
        raise ValueError('MIXED_LINE_ENDINGS')
    return lf.decode('utf-8'), '\r\n' if b'\r\n' in raw else '\n'


def reviewed_sources(path, raw, *, spec=None):
    """Return exact pre/post text bytes; accept only the reviewed two states."""
    text, eol = normalize(raw)
    spec = PATCHES[path] if spec is None else spec
    baseline = text
    states = set()
    for replacement in spec['replacements']:
        old, new = replacement['old'], replacement['new']
        counts = baseline.count(old), baseline.count(new)
        if counts == (1, 0):
            states.add('before')
        elif counts == (0, 1):
            states.add('after')
            baseline = baseline.replace(new, old, 1)
        else:
            raise ValueError('UNREVIEWED_FUNCTION:' + path)
    if len(states) != 1:
        raise ValueError('PARTIALLY_APPLIED_FILE:' + path)
    if spec['sha'] not in (blob(baseline.encode('utf-8')),
                           blob(baseline.replace('\n', '\r\n').encode('utf-8'))):
        raise ValueError('UNREVIEWED_FILE_BLOB:' + path)
    changed = baseline
    for replacement in spec['replacements']:
        changed = changed.replace(replacement['old'], replacement['new'], 1)
    if text not in (baseline, changed):
        raise ValueError('UNREVIEWED_OR_MOVED_REPLACEMENT:' + path)
    ast.parse(changed, filename=path)
    return (baseline.replace('\n', eol).encode('utf-8'),
            changed.replace('\n', eol).encode('utf-8'))


def historical_source(path, raw):
    """Inverse-verify R11R1 before replaying an earlier historical installer."""
    return reviewed_sources(path, raw)[0]


def updated_source(path, raw):
    return reviewed_sources(path, raw)[1]


def planned_changes():
    if git('branch', '--show-current') != 'develop':
        raise RuntimeError('DEVELOP_REQUIRED')
    if git('rev-parse', 'HEAD') != git('rev-parse', 'origin/develop'):
        raise RuntimeError('COMMIT_AND_PUSH_R11_FIRST')
    if subprocess.call(['git', 'merge-base', '--is-ancestor', R10, 'HEAD'], cwd=ROOT):
        raise RuntimeError('R10_ANCESTRY_REQUIRED')
    if not git('ls-tree', '-r', '--name-only', 'HEAD', '--', R11):
        raise RuntimeError('R11_NOT_COMMITTED')
    unrelated = set(git('diff', '--name-only', 'HEAD').splitlines()) - set(PATCHES)
    if unrelated:
        raise RuntimeError('UNRELATED_TRACKED_CHANGES:' + ','.join(sorted(unrelated)))
    changes = {}
    for path in PATCHES:
        raw = (ROOT / path).read_bytes()
        changes[path] = (raw, updated_source(path, raw))
    if len({raw == new for raw, new in changes.values()}) != 1:
        raise RuntimeError('PARTIALLY_APPLIED_R11R1')
    return changes


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    changes = planned_changes()
    print('PHASE179_R11R1_HEAD=' + git('rev-parse', 'HEAD'))
    print('PHASE179_R11R1_CHANGED_FILE_COUNT=' + str(sum(a != b for a, b in changes.values())))
    if not args.dry_run:
        if any((ROOT / path).read_bytes() != raw for path, (raw, _) in changes.items()):
            raise RuntimeError('SOURCE_CHANGED_DURING_PREFLIGHT')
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
    print('PHASE179_R11R1_PATCH=' + ('DRYRUN_PASS' if args.dry_run else 'APPLIED_OR_ALREADY_PRESENT'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
