# Phase 179 R24 — 新規パッケージ全コード

変更対象は `apply.py` の NAMES に列挙。既存ファイルの変更後全文、import 全文、変更関数全文は DryRun 時に現行 HEAD の pin 検証済みソースから生成し、外部監査フォルダの `full/` と `CODE_FULL_JA.md` に出力する。以下は新規パッケージ全コードであり、既存ファイルの完全な置換テスト関数は `apply.py` 内に収録。

## phase179_r24_finite_cyclic_full_order_public/README.md

````markdown
# Phase 179 R24 — Finite Cyclic Full Order Public Completion

Connect the verified R20–R23 expansions to the ordinary shared proof provider.
The existing candidate order is preserved; only new rule/subgoal signatures
are appended. No mathematical theorem, source assertion, database record,
renderer change or completed-proof injection is introduced.

The application is pinned to develop commit
`f9c5105700b350575cd3a050f3e9137a8972db73`. It changes one production function
(`shared_expansion_provider`) and one historical boundary test in each of R20,
R21, R22 and R23. The historical tests temporarily disable only the new R24
provider additions, preserving their original assertions. No change is made to
R20–R23 inference rules or the source registry.

## Run

From the repository root, extract this package and run:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\phase179_r24_finite_cyclic_full_order_public\run.ps1 -DryRun
powershell -NoProfile -ExecutionPolicy Bypass -File .\phase179_r24_finite_cyclic_full_order_public\run.ps1
```

DryRun verifies exact source pins, compiles proposed replacements and exports
complete changed source files and complete function/import listings to the
attempt folder. It does not modify tracked files. The normal run applies the
five pinned changes, measures actual public search in a fresh interpreter and
runs focused pytest groups. On a caught failure it restores the original five
files and reports rollback status. No commit or push is performed.

Reports, full code and logs are written outside the repository under
`%LOCALAPPDATA%\EHPProofTracerAudit\phase179_r24_finite_cyclic_full_order_public\attempt_*`.

## Acceptance

- n=6, k=7 remains a trusted complete public proof with the historical
  11-node root ancestry and four model citations.
- n=7, k=7 is a trusted complete public proof with zero open goals and zero
  target GIVENs. The accepted root ancestors contain the R15/R16/R20/R21/R22/R23
  chain and four verified GIVENs. The direct-root and structure-root forms
  are both accepted; the root count is measured rather than chosen by a
  proof uniqueness check.
- Disabling only the R24 additions reproduces the historical n=7 frontier.
- All focused tests pass; the full pytest suite is not run.
- No registry, data, renderer or unrelated tracked file changes.

Final gate: `PASS_PHASE179_R24_FINITE_CYCLIC_FULL_ORDER_PUBLIC`.
````

## phase179_r24_finite_cyclic_full_order_public/__init__.py

````python

````

## phase179_r24_finite_cyclic_full_order_public/apply.py

````python
"""Pinned edits to one production function and four historical test functions."""
import ast
from pathlib import Path

from phase179_r17_cited_short_exact_nonzero_public.apply import (
    blob, normalize, function_span, replace_anchor, replace_function,
)

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path(__file__).resolve().parent.name
SHARED = 'phase165_r52_r9_shared_math.py'
R20 = 'phase179_r20_finite_cyclic_image_order_isolated/tests/test_rule.py'
R21 = 'phase179_r21_element_order_transfer_isolated/tests/test_rule.py'
R22 = 'phase179_r22_double_element_order_isolated/tests/test_rule.py'
R23 = 'phase179_r23_finite_cyclic_full_order_expansion_isolated/tests/test_rule.py'
ANCHOR = '''    return build_public_cited_nonzero_provider(
        expand, bridge=bridge, proof_target=proof_target,
    )'''
REPLACEMENT = '''    previous = build_public_cited_nonzero_provider(
        expand, bridge=bridge, proof_target=proof_target,
    )
    # Phase 179 R24: append verified full-order obligations; preserve old priority.
    from phase179_r24_finite_cyclic_full_order_public.provider import (
        build_public_full_order_provider,
    )
    return build_public_full_order_provider(
        previous, bridge=bridge, proof_target=proof_target,
    )'''
TEST_REPLACEMENTS = {
    R20: '''def test_public_provider_remains_unconnected(actual):
    from phase179_r24_finite_cyclic_full_order_public.historical import without_r24_public_connection

    active, target, seq, eq, goal, option, parents, step = actual
    with without_r24_public_connection():
        provider = shared_expansion_provider(active, proof_target=target)
        assert not any(candidate.rule.name == RULE_NAME for candidate in provider(goal))
        assert not any(candidate.rule.name == RULE_NAME for candidate in provider(target))''',
    R21: '''def test_public_provider_remains_unconnected(transfer):
    from phase179_r24_finite_cyclic_full_order_public.historical import without_r24_public_connection

    active, target, seq, eq, image, goal, option, parents, step = transfer
    with without_r24_public_connection():
        provider = shared_expansion_provider(active, proof_target=target)
        for claim in (goal, image, target):
            assert not any(o.rule.name == RULE_NAME for o in provider(claim))''',
    R22: '''def test_public_provider_remains_unconnected(full):
    from phase179_r24_finite_cyclic_full_order_public.historical import without_r24_public_connection

    active, target, seq, eq, goal, option, parents, step = full
    with without_r24_public_connection():
        provider = shared_expansion_provider(active, proof_target=target)
        for claim in (goal, target, *option.subgoals):
            assert not any(o.rule.name == RULE_NAME for o in provider(claim))''',
    R23: '''def test_historical_order_four_boundary_and_public_provider(cyclic):
    from phase179_r24_finite_cyclic_full_order_public.historical import without_r24_public_connection

    active, target, seq, eq, structure, parents, routes = cyclic
    old_root = expand_cited_double_cyclic_root(target, (eq.conclusion,))
    old_structure = expand_cited_full_order_cyclic_structure(structure, (eq.conclusion,))
    if target.rhs.order == 4:
        assert old_root and old_structure
        assert old_root[0].subgoals == old_structure[0].subgoals == routes[0][0].subgoals
    else:
        assert not old_root and not old_structure
        with without_r24_public_connection():
            provider = shared_expansion_provider(active, proof_target=target)
            for option, step in routes:
                assert not any(o.rule.name == option.rule.name and o.subgoals == option.subgoals
                               for o in provider(step.conclusion))''',
}
NAMES = {SHARED: 'shared_expansion_provider', R20: 'test_public_provider_remains_unconnected',
         R21: 'test_public_provider_remains_unconnected', R22: 'test_public_provider_remains_unconnected',
         R23: 'test_historical_order_four_boundary_and_public_provider'}


def plan():
    """Preserve all other source bytes, including the local newline convention."""
    changes = {}
    for path, name in NAMES.items():
        original = (ROOT / path).read_bytes()
        source = normalize(original).decode('utf-8')
        if '\r' in source or (b'\r\n' in original and b'\n' in original.replace(b'\r\n', b'')):
            raise ValueError('MIXED_LINE_ENDINGS:' + path)
        if path == SHARED:
            updated = replace_anchor(source, name, ANCHOR, REPLACEMENT)
        else:
            updated = replace_function(source, name, TEST_REPLACEMENTS[path])
        compile(updated, path, 'exec')
        eol = '\r\n' if b'\r\n' in original else '\n'
        changes[path] = (original, updated.replace('\n', eol).encode('utf-8'))
    return changes


def write_full_code(changes, folder):
    """Export complete changed files plus all imports and complete changed functions."""
    full = folder / 'full'
    full.mkdir(parents=True, exist_ok=True)
    sections = ['# Phase 179 R24 — 完全な置換コード\n']
    for path, (_, raw) in changes.items():
        out = full / path
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(raw)
        source = normalize(raw).decode('utf-8')
        imports = [ast.get_source_segment(source, node) for node in ast.parse(source).body
                   if isinstance(node, (ast.Import, ast.ImportFrom))]
        start, end = function_span(source, NAMES[path])
        sections.append('## ' + path + ' — import 全文\n\n```python\n' + '\n'.join(imports) + '\n```\n')
        sections.append('## ' + NAMES[path] + '\n\n```python\n' + source[start:end].rstrip('\n') + '\n```\n')
    for path in sorted((ROOT / PACKAGE).rglob('*.py')):
        sections.append('## ' + path.relative_to(ROOT).as_posix() + '\n\n```python\n' +
                        path.read_text(encoding='utf-8').rstrip('\n') + '\n```\n')
    (folder / 'CODE_FULL_JA.md').write_text('\n'.join(sections), encoding='utf-8')
````

## phase179_r24_finite_cyclic_full_order_public/audit.py

````python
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
````

## phase179_r24_finite_cyclic_full_order_public/historical.py

````python
"""Test-only reconstruction of the pre-R24 public provider boundary."""
from contextlib import contextmanager
from unittest.mock import patch

from phase179_r24_finite_cyclic_full_order_public import provider


@contextmanager
def without_r24_public_connection():
    with patch.object(provider, 'public_full_order_options', return_value=()):
        yield
````

## phase179_r24_finite_cyclic_full_order_public/provider.py

````python
"""Connect R20–R23 without changing existing provider order or source admission."""
from phase165_r57_r11_proof_order_gate import retain_ordered_root_expansions


def public_full_order_options(goal, *, bridge, proof_target):
    """Only typed backward obligations; the ordinary resolver proves all parents."""
    from phase179_r20_finite_cyclic_image_order_isolated.rule import (
        expand_cited_generator_image_order,
    )
    from phase179_r21_element_order_transfer_isolated.rule import (
        expand_cited_element_order_transfer,
    )
    from phase179_r22_double_element_order_isolated.rule import (
        expand_cited_double_element_order,
    )
    from phase179_r23_finite_cyclic_full_order_expansion_isolated.rule import (
        expand_cited_cyclic_full_order,
    )
    options = ()
    for proposer in (expand_cited_generator_image_order,
                     expand_cited_element_order_transfer,
                     expand_cited_double_element_order,
                     expand_cited_cyclic_full_order):
        options += proposer(goal, bridge=bridge, proof_target=proof_target)
    return retain_ordered_root_expansions(proof_target, goal, options)


def build_public_full_order_provider(original, *, bridge, proof_target):
    """Preserve existing candidates and append only genuinely new obligations."""
    def expand(goal):
        previous = original(goal)
        added = public_full_order_options(goal, bridge=bridge, proof_target=proof_target)
        result = previous
        for candidate in added:
            if not any(old.rule.name == candidate.rule.name and old.subgoals == candidate.subgoals
                       for old in result):
                result += (candidate,)
        return result
    return expand
````

## phase179_r24_finite_cyclic_full_order_public/run.ps1

````powershell
param([switch]$DryRun)
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path -Parent $PSScriptRoot)
try {
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $env:PYTHONUTF8 = '1'
    $env:PYTHONIOENCODING = 'utf-8'
    $arguments = @('-B', '-m', 'phase179_r24_finite_cyclic_full_order_public.audit')
    if ($DryRun) { $arguments += '--dry-run' }
    & python @arguments
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
````

## phase179_r24_finite_cyclic_full_order_public/tests/test_public.py

````python
"""R24 candidate ordering and actual accepted proof ancestry."""
from dataclasses import replace

from phase165_r12_r2_quotient_rules import CyclicStructureStatement
from phase165_r3_recursive_search import _typed_reference_steps
from phase165_r52_r9_shared_math import shared_expansion_provider
from phase169_r10e4_ordered_db_prior.db_prior import exact_prior_database_result
from phase178_r1_k6_source_first_audit.audit import statement
from phase179_r16_cited_short_exact_nonzero_isolated.rule import verified_presentation, unique_cited
from phase179_r16_cited_short_exact_nonzero_isolated.tests.test_rule import case, public
from phase179_r17_cited_short_exact_nonzero_public.tests.test_public import (
    capture_public_result, verify_completed_ancestry,
)
from phase179_r20_finite_cyclic_image_order_isolated.tests.test_rule import actual
from phase179_r21_element_order_transfer_isolated.tests.test_rule import transfer
from phase179_r22_double_element_order_isolated.tests.test_rule import full
from phase179_r23_finite_cyclic_full_order_expansion_isolated.tests.test_rule import cyclic
from phase179_r23_finite_cyclic_full_order_expansion_isolated.rule import (
    ROOT_RULE, STRUCTURE_RULE, verified_cyclic_full_order,
)
from phase179_r24_finite_cyclic_full_order_public.historical import without_r24_public_connection
from phase179_r24_finite_cyclic_full_order_public.provider import public_full_order_options
from proof import ProofRule, ProofStep, apply_inference_match, find_inference_matches_for_rule


def signature(options):
    return tuple((o.rule.name, o.subgoals) for o in options)


def chain_nodes(cyclic):
    active, target, seq, eq, structure, parents, routes = cyclic
    card, order = parents
    double = order.premises[1]
    image = double.premises[1]
    return (image, double, order, routes[0][1], routes[1][1])


def test_append_only_and_replay(cyclic):
    active, target, seq, eq, structure, parents, routes = cyclic
    provider = shared_expansion_provider(active, proof_target=target)
    for step in chain_nodes(cyclic):
        goal = step.conclusion
        with without_r24_public_connection():
            old = provider(goal)
        current = provider(goal)
        added = public_full_order_options(goal, bridge=active, proof_target=target)
        assert signature(current)[:len(old)] == signature(old)
        expected = list(signature(old))
        for key in signature(added):
            if key not in expected:
                expected.append(key)
        assert signature(current) == tuple(expected)
        wanted = (step.inference_rule.name, tuple(p.conclusion for p in step.premises))
        assert wanted in signature(added)
        if wanted not in signature(old):
            option = next(o for o in current if (o.rule.name, o.subgoals) == wanted)
            match = next(m for m in find_inference_matches_for_rule(option.rule, step.premises)
                         if apply_inference_match(m).conclusion == goal)
            assert apply_inference_match(match).premises == step.premises
            for i, p in enumerate(step.premises):
                forged = ProofStep(p.conclusion, (), ProofRule.GIVEN)
                assert not find_inference_matches_for_rule(option.rule, step.premises[:i]+(forged,)+step.premises[i+1:])
        assert not _typed_reference_steps(active, goal)
    assert not public_full_order_options(target, bridge=active, proof_target=None)


def test_new_options_reject_missing_sources(cyclic):
    active, target, seq, eq, structure, parents, routes = cyclic
    nodes = chain_nodes(cyclic)
    for leaf in (seq, eq):
        link, = [l for l in active.proof_links if l.step == leaf]
        for changed in (replace(active, proof_links=tuple(l for l in active.proof_links if l != link)),
                        replace(active, proof_links=active.proof_links+(link,))):
            # R20 depends on the sequence only, not the double equality.
            for step in nodes if leaf == seq else nodes[1:]:
                assert not public_full_order_options(step.conclusion, bridge=changed, proof_target=target)
    prior = parents[0].premises[0]
    for step in nodes:
        assert not public_full_order_options(step.conclusion, bridge=active, proof_target=prior.conclusion)


def verify_n7_public(row, context, result):
    """Inspect the actual accepted root; independently replay all its ancestors."""
    active, target = context['bridge'], context['goal']
    assert target == exact_prior_database_result(7, 7) == result.conclusion
    assert result.target == target.lhs and target.rhs.order == 8
    assert row['status'] == 'complete' and row['web_key'] == 'generic-complete-proof'
    assert row['trust_verified'] is True and row['open_goal_count'] == row['target_given_count'] == 0
    assert not result.open_goals and row['model_citation_count'] > 0
    root = next(s for s in result.proven_steps if s.conclusion == target and s.rule is ProofRule.INFERENCE)
    chain = root
    if root.inference_rule.name == 'finite cyclic structure gives group relation':
        assert len(root.premises) == 1
        chain = root.premises[0]
        assert chain.conclusion == CyclicStructureStatement(target.lhs, target.rhs.generator, 8)
        assert chain.inference_rule.name == STRUCTURE_RULE
    else:
        assert root.inference_rule.name == ROOT_RULE
    assert verified_cyclic_full_order(chain, bridge=active, proof_target=target)
    card, order = chain.premises
    card2, double = order.premises
    eq, image = double.premises
    prior, injection = image.premises
    left, seq, right = card.premises
    assert card is card2 and left is prior and injection.premises == (seq,)
    assert left.conclusion == exact_prior_database_result(6, 7)
    assert right.conclusion == exact_prior_database_result(13, 1)
    assert all(verified_presentation(p, bridge=active, proof_target=target) for p in (left, right))
    assert unique_cited(active, eq.conclusion) == eq and unique_cited(active, seq.conclusion) == seq
    assert eq.inference_rule.literature_reference.locator == 'Lemma 5.14'
    assert seq.inference_rule.literature_reference.locator == '(5.14)'
    assert (card.conclusion.order, order.conclusion.order, double.conclusion.order, image.conclusion.order) == (8, 8, 4, 4)
    seen, ancestry = set(), []
    def visit(step):
        if id(step) in seen:
            return
        seen.add(id(step))
        ancestry.append(step)
        for p in step.premises:
            visit(p)
    visit(root)
    assert all(any(s is accepted for accepted in result.proven_steps) for s in ancestry)
    givens = [s for s in ancestry if s.rule is ProofRule.GIVEN]
    assert len(givens) == 4 and len(ancestry) in (10, 11)
    assert set(map(id, givens)) == set(map(id, (left, seq, right, eq)))
    assert not _typed_reference_steps(active, target)
    for step in ancestry:
        if step.rule is ProofRule.GIVEN:
            continue
        assert step.rule is ProofRule.INFERENCE and not _typed_reference_steps(active, step.conclusion)
        assert any(c['goal'] == statement(step.conclusion) and any(o['rule'] == step.inference_rule.name for o in c['options'])
                   for c in row['provider_calls'])
        assert any(apply_inference_match(m).conclusion == step.conclusion
                   for m in find_inference_matches_for_rule(step.inference_rule, step.premises))
    return {'root_ancestry_count': len(ancestry), 'given_count': len(givens),
            'inference_count': len(ancestry)-len(givens), 'root_rule': root.inference_rule.name}


def test_actual_n7_public_completion():
    row, context, result = capture_public_result(7, 7)
    counts = verify_n7_public(row, context, result)
    print('PHASE179_R24_PUBLIC_N7_ROOT_COUNTS='+repr(counts))


def test_actual_n6_preserved_and_historical_n7():
    row, context, result = capture_public_result(6, 7)
    counts = verify_completed_ancestry(row, context, result)
    assert counts['root_ancestry_count'] == 11 and row['model_citation_count'] == 4
    with without_r24_public_connection():
        old, _, old_result = capture_public_result(7, 7)
    assert old['status'] == 'search_failed' and old['web_key'] == 'generic-partial-proof'
    assert old['open_goal_count'] == 3 and old['proven_step_count'] == old['model_citation_count'] == 0
    assert old['target_given_count'] == 0 and not old['trust_verified']
````
