# R32R1 変更コード全文

## changes.py

```python
"""Pin the committed R31 baseline and preserve the R30 historical audit."""
from __future__ import annotations

import argparse
import ast
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
HEAD = '8064d40837448a8cfa9c68597edd217e3fc8d9d9'
R31 = 'phase179_r31_multiple_equality_public'
PROVIDER = 'phase177_r6_general_suspension_public/provider.py'
R29 = 'phase179_r29_common_direct_sum_renderer/tests/test_display.py'
R30 = 'phase179_r30_stable_family_equality_audit/tests/test_audit.py'
PINS = {
    PROVIDER: 'e4facbab76f9c747ded8bbfa89da6dd490bc95a8',
    R29: '0f05f185042ed4319f4c7ccb68d1cfc8f53b5b4f',
    R30: 'd4f08640f3d6168f96a40a0d84c9c360f9db0937',
    'phase179_r30_stable_family_equality_audit/measurement.py': 'ba702cb9b26aeb80f23011e260f47a6f8de32d1d',
    R31 + '/changes.py': '4799553b918e570fd7f8997c9da2ba77236d7cb3',
    R31 + '/tests/test_public.py': '3b015b5597458961204e6ac63a013ec6f0f08620',
    'relation_rules.py': '0da057f35b7ebd51b31c247e04bc4b15b1dcff9e',
    'phase165_r52_r9_shared_math.py': '33defea178a3a33207688aee4bfa4ae1fc5da34c',
}
OLD = '''def test_actual_source_first_measurement():
    report=inspect_n9()
    assert report['public']['target_given_count']==0
    assert report['public']['status'] in ('partial','search_failed')
    assert report['family_source_position']==10450
    assert set(report['stages'])=={'MEMBER8','MEMBER9','IMAGE','EQUALITY','REVERSE','DOUBLE_ALIAS','DOUBLE_NAMED','CYCLIC','ROOT'}
    for stage in report['stages'].values():
        assert type(stage['public_exact_candidate']) is bool
        assert type(stage['verified_replay']) is bool
        assert (stage['tree'] is not None)==stage['verified_replay']
    assert report['double_equality_replay_verified']==report['stages']['DOUBLE_NAMED']['verified_replay']
    assert report['cyclic_replay_verified']==report['stages']['CYCLIC']['verified_replay']
    assert report['root_replay_verified']==report['stages']['ROOT']['verified_replay']'''
NEW = '''def test_actual_source_first_measurement():
    from unittest.mock import patch
    from phase177_r6_general_suspension_public import provider

    # R30 measured the route before R31 exposed integer-multiple congruence.
    # Disable only that connection, and restore it when the measurement exits.
    with patch.object(provider, 'expand_public_multiple_equality', return_value=()):
        report=inspect_n9()
    assert report['public']['target_given_count']==0
    assert report['public']['status'] in ('partial','search_failed')
    assert report['family_source_position']==10450
    assert set(report['stages'])=={'MEMBER8','MEMBER9','IMAGE','EQUALITY','REVERSE','DOUBLE_ALIAS','DOUBLE_NAMED','CYCLIC','ROOT'}
    for stage in report['stages'].values():
        assert type(stage['public_exact_candidate']) is bool
        assert type(stage['verified_replay']) is bool
        assert (stage['tree'] is not None)==stage['verified_replay']
    assert report['double_equality_replay_verified']==report['stages']['DOUBLE_NAMED']['verified_replay']
    assert report['cyclic_replay_verified']==report['stages']['CYCLIC']['verified_replay']
    assert report['root_replay_verified']==report['stages']['ROOT']['verified_replay']
    assert report['first_missing_public_connection']=='DOUBLE_ALIAS'
    assert not report['stages']['DOUBLE_ALIAS']['public_exact_candidate']
    assert report['stages']['DOUBLE_ALIAS']['verified_replay']
    assert report['root_replay_verified']'''


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def gt(*args):
    return git(*args).decode('utf-8').strip()


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def normalize(data):
    return data.replace(b'\r\n', b'\n')


def work(path):
    return normalize((ROOT / path).read_bytes())


def base(path):
    return normalize(git('show', 'HEAD:' + path))


def replace_once(text, old, new):
    require(text.count(old) == 1, 'SOURCE_ANCHOR_MISMATCH')
    return text.replace(old, new, 1)


def plan():
    require(gt('branch', '--show-current') == 'develop', 'DEVELOP_REQUIRED')
    require(gt('rev-parse', 'HEAD') == gt('rev-parse', 'origin/develop') == HEAD,
            'R32R1_HEAD_MISMATCH: expected committed R31 baseline ' + HEAD)
    require(not git('diff', '--cached', '--name-only'), 'STAGED_CHANGES_PRESENT')
    changed = set(gt('diff', '--name-only', 'HEAD').splitlines())
    allowed = {R30, '.pytest_cache/v/cache/nodeids'}
    require(changed <= allowed, 'UNRELATED_TRACKED_CHANGES: ' + repr(changed - allowed))
    for path, sha in PINS.items():
        require(gt('rev-parse', 'HEAD:' + path) == sha, 'BASE_BLOB_MISMATCH: ' + path)
        if path != R30:
            require(work(path) == base(path), 'WORKTREE_MISMATCH: ' + path)
    original = base(R30).decode('utf-8')
    updated = replace_once(original, OLD, NEW)
    require(work(R30) in (original.encode('utf-8'), updated.encode('utf-8')), 'R30_TEST_NOT_EXACT')
    ast.parse(updated)
    print('R32R1_COMMITTED_R31_PINS=VERIFIED')
    return updated


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    updated = plan()
    path = ROOT / R30
    if not args.dry_run and work(R30) != updated.encode('utf-8'):
        crlf = b'\r\n' in path.read_bytes()
        path.write_bytes((updated.replace('\n', '\r\n') if crlf else updated).encode('utf-8'))
    print('R32_R31_WORKTREE=VERIFIED')
    print('R32_HISTORICAL_GUARD=' + R30)
    print('R32_NEW_PRODUCTION_CHANGES=0')
    print('R32_NEW_MATH_RULES=0')
    print('R32_NEW_GIVEN_COUNT=0')


if __name__ == '__main__':
    main()

```

## R30 変更テスト関数

```python
def test_actual_source_first_measurement():
    from unittest.mock import patch
    from phase177_r6_general_suspension_public import provider

    # R30 measured the route before R31 exposed integer-multiple congruence.
    # Disable only that connection, and restore it when the measurement exits.
    with patch.object(provider, 'expand_public_multiple_equality', return_value=()):
        report=inspect_n9()
    assert report['public']['target_given_count']==0
    assert report['public']['status'] in ('partial','search_failed')
    assert report['family_source_position']==10450
    assert set(report['stages'])=={'MEMBER8','MEMBER9','IMAGE','EQUALITY','REVERSE','DOUBLE_ALIAS','DOUBLE_NAMED','CYCLIC','ROOT'}
    for stage in report['stages'].values():
        assert type(stage['public_exact_candidate']) is bool
        assert type(stage['verified_replay']) is bool
        assert (stage['tree'] is not None)==stage['verified_replay']
    assert report['double_equality_replay_verified']==report['stages']['DOUBLE_NAMED']['verified_replay']
    assert report['cyclic_replay_verified']==report['stages']['CYCLIC']['verified_replay']
    assert report['root_replay_verified']==report['stages']['ROOT']['verified_replay']
    assert report['first_missing_public_connection']=='DOUBLE_ALIAS'
    assert not report['stages']['DOUBLE_ALIAS']['public_exact_candidate']
    assert report['stages']['DOUBLE_ALIAS']['verified_replay']
    assert report['root_replay_verified']
```

## tests/test_final_audit.py

```python
"""Recheck the accepted public proof, not a seeded proof or renderer substitute."""
from expression import IteratedSuspension, Multiple
from phase165_r3_recursive_search import _typed_reference_steps
from phase169_r10e4_ordered_db_prior.db_prior import exact_prior_database_result
from phase174_r3_r5_finite_cyclic_extension.rule import Toda48IndexTwoDoubleSuspensionStatement
from phase179_r29_common_direct_sum_renderer.tests.test_display import capture
from phase179_r30_stable_family_equality_audit.measurement import (
    FAMILY, audit_ancestry, source_record,
)
from phase179_r31_multiple_equality_public.tests.test_public import ancestry
from phase179_r12_lemma514_source_isolated.source import canonical_lemma514
from homotopy_groups import TodaIteratedSuspensionMap
from proof import ProofRule, Relation, RelationType


def test_current_n9_root_and_source_boundary():
    row, context, result, model, view = capture(9, 7)
    target = exact_prior_database_result(9, 7)
    lower = exact_prior_database_result(7, 7)
    bridge = context['bridge']
    assert context['goal'] == target == result.conclusion
    assert row['status'] == 'complete' and row['trust_verified'] is True
    assert row['web_key'] == view.key == 'generic-complete-proof'
    assert row['open_goal_count'] == row['target_given_count'] == 0
    assert not result.open_goals and not _typed_reference_steps(bridge, target)
    assert model.root_index is not None
    root = model.steps[model.root_index]
    assert root.conclusion == target and root.rule is ProofRule.INFERENCE
    nodes = ancestry(root)
    assert all(any(node is step for step in result.proven_steps) for node in nodes)
    assert audit_ancestry(root, bridge, target)
    given = tuple(node for node in nodes if node.rule is ProofRule.GIVEN)
    assert all(node.conclusion != target for node in given)
    literal = canonical_lemma514()[1]
    for claim, position in ((FAMILY, 10450), (literal, 10400)):
        leaf, report = source_record(bridge, claim)
        assert leaf is not None and any(node == leaf for node in given)
        assert report['count'] == 1
        assert report['references'][0]['position'] == position
    index = Toda48IndexTwoDoubleSuspensionStatement(TodaIteratedSuspensionMap(2, lower.lhs, target.lhs))
    named = Relation(Multiple(2, target.rhs.generator), IteratedSuspension(lower.rhs.generator, 2), RelationType.EQUALITY)
    assert any(node.conclusion == index and node.rule is ProofRule.INFERENCE for node in nodes)
    assert any(node.conclusion in (named, Relation(named.rhs, named.lhs)) and node.rule is ProofRule.INFERENCE for node in nodes)
    assert any(node.conclusion == lower for node in given)
    assert len(model.citations) == row['model_citation_count']
    print('R32_N9_PUBLIC_ROOT=VERIFIED')
    print('R32_N9_ANCESTRY_COUNT=' + str(len(nodes)))
    print('R32_N9_CITATIONS=' + str(len(model.citations)))

```

## run.ps1

```powershell
param([switch]$DryRun)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Push-Location $root
try {
    $installer = Join-Path $PSScriptRoot 'changes.py'
    if ($DryRun) {
        python $installer --dry-run
        if ($LASTEXITCODE -ne 0) { throw 'R32 DryRun failed' }
        Write-Output 'PHASE179_R32_GATE=PASS_PHASE179_R32_DRYRUN'
        return
    }
    python $installer
    if ($LASTEXITCODE -ne 0) { throw 'R32 installation failed' }
    $groups = @(
        'phase179_r30_stable_family_equality_audit/tests/test_audit.py',
        'phase179_r31_multiple_equality_public/tests/test_public.py',
        'phase179_r32_final_verified_proof_audit/tests/test_final_audit.py',
        'phase179_r29_common_direct_sum_renderer/tests/test_display.py'
    )
    foreach ($group in $groups) {
        Write-Output "PHASE179_R32_TEST_GROUP=$group"
        python -m pytest -q -s -p no:cacheprovider $group
        if ($LASTEXITCODE -ne 0) { throw "R32 pytest failed: $group" }
    }
    git diff --check
    if ($LASTEXITCODE -ne 0) { throw 'R32 diff check failed' }
    Write-Output 'PHASE179_R32_FULL_PYTEST=NOT_RUN'
    Write-Output 'PHASE179_R32_GATE=PASS_PHASE179_R32_FINAL_VERIFIED_PROOF_AUDIT'
} finally { Pop-Location }

```
