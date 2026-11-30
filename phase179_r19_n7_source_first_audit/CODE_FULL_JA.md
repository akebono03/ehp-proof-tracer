# Phase 179 R19 — 実装コード全文

既存ファイルの変更なし。新規パッケージのみ。

## __init__.py

```python
"""Read-only Phase 179 R19 source-first audit."""
```

## audit.py

```python
"""Measure n=7 public search and separately replay existing source-backed rules."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback

from phase179_r17_cited_short_exact_nonzero_public.apply import blob, normalize

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path(__file__).resolve().parent.name
HEAD = '07303c8d48ac4d7b0d341ab20ccb2cc1a57646ef'
PINS = {
    'phase165_r52_r9_shared_math.py': 'e4e18dacbea18a91dfc744a40aa5964f9c68beb9',
    'phase165_r57_r11_proof_order_gate.py': '1ad9dfe8bb3da061cbee0dbd7a11c196f3f50604',
    'phase169_r10e4_ordered_db_prior/db_prior.py': '2ff19f92e10608f210fdb5fd3718f9ef9c71d91d',
    'phase171_r2j_r4_r7_nonzero_nu_order/source.py': '5862ffaa1cc4a6c1046bc153eb8893a75ced3e7a',
    'phase171_r2j_r4_r8_cyclic_structure/source.py': '737ffe8af9b7f4180f73d4d5ef6de3d22592f8d4',
    'phase171_r2j_r4_r9_r7_public_cyclic_root/source.py': '45c61377773c098b3e450c83d1b736dab26037de',
    'phase171_r2j_r4_r9_r9_public_cyclic_structure/source.py': 'bd9f28e6ccd93b343bc6124779e1b0fe08f8795b',
    'phase171_r2j_r4_r9_r9_public_cyclic_structure/tests/test_audit.py': 'b07767388955e5f0929ea669c8a022a2c9e7a6bf',
    'phase179_r12_lemma514_source_isolated/source.py': '474bc8e3a23b3fa7b1bd3a8843a9f86549b6748c',
    'phase179_r14_cited_short_exact_cardinality_isolated/source.py': 'e6ea38803f96ecded15f998e6082e46ee2f8d6cd',
    'phase179_r14_cited_short_exact_cardinality_isolated/rule.py': '3dbac2561dcd449dc52da47287820dc4bb194725',
    'phase179_r15_cited_short_exact_cardinality_public/tests/test_public.py': '22766629dd55b0db16e3df98078097e253805abc',
    'phase179_r16_cited_short_exact_nonzero_isolated/rule.py': '1f180c2ed7e77265a919007e9d4cf6d22b12a1d9',
    'phase179_r16_cited_short_exact_nonzero_isolated/tests/test_rule.py': 'c20f11db6f46fa134a7f545be712c9a0bb05c386',
    'phase179_r17_cited_short_exact_nonzero_public/provider.py': '61b6b176498740b0e95150139240c7416a4837e5',
    'phase179_r17_cited_short_exact_nonzero_public/tests/test_public.py': 'aa9d2033606a8224639218eb56620170ed58c4f0',
    'phase179_r17_cited_short_exact_nonzero_public/apply.py': 'e514d2cdd07a5d12b58a1aed1d09f9a92b8ae16e',
    'phase179_r18r2_concise_nonzero_renderer/tests/test_display.py': 'a44e7fa5158f910c253aa6f38ce403dd59ec5872',
    'phase179_r1_source_first_audit/audit.py': '8bc6a616e466803836623fd20b5a5a9f4b9ae201',
    'phase178_r1_k6_source_first_audit/audit.py': '4990d6ab37de46860a375d4d7a17207ed2daeb05',
    'phase176_r3r46r1_prior_group_availability/pytest_runner.py': 'd1837d266f4a288dacc7ccbfa70671f537600b76',
    'sources/toda/Toda_05_2.tex': '579661138928499ba04a51327f686d9b971b5314',
    'phase163_r4_r94_output/manifest.json': '8f6fc9bdcb28e7eb038d2a01cedcbbbcc2bc2457',
    'data/sphere.csv': 'b7e98a4469e0dcf2c5ea16691a7225951fd36395',
    'data/HyoujiGen.csv': '26f33db0c83ba7f151433583fe861598399cbe6a',
}
TESTS = (
    'phase171_r2j_r4_r9_r9_public_cyclic_structure/tests/test_audit.py',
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
    print('PHASE179_R19_' + key + '=' + str(value), flush=True)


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
                cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT, timeout=300)
        print(log.read_text(encoding='utf-8', errors='replace'), flush=True)
        records.append({'test': path, 'exit_code': proc.returncode, 'log': str(log)})
        require(proc.returncode == 0, 'FOCUSED_PYTEST_FAILED:' + path)
    return records


def observe_n7(folder):
    """Real public search first; independent probes never enter its result."""
    from phase165_r3_recursive_search import _typed_reference_steps
    from phase165_r52_r9_shared_math import shared_expansion_provider
    from phase165_r12_r2_quotient_rules import CyclicStructureStatement
    from phase169_r10e4_ordered_db_prior.db_prior import (
        admitted_prior_group_step, exact_prior_database_result, verified_db_step,
    )
    from phase171_r2j_r4_r6_middle_cardinality.source import FiniteGroupCardinality
    from phase171_r2j_r4_r7_nonzero_nu_order.source import (
        FiniteElementOrder, NonZeroGroupElement, expand_public_order_four_from_nonzero_double,
    )
    from phase171_r2j_r4_r8_cyclic_structure.source import (
        cyclic_group_from_generator_order, expand_cyclic_group_from_full_element_order,
    )
    from phase171_r2j_r4_r9_r7_public_cyclic_root.source import expand_cited_double_cyclic_root
    from phase171_r2j_r4_r9_r9_public_cyclic_structure.source import expand_cited_full_order_cyclic_structure
    from phase178_r1_k6_source_first_audit.audit import statement, proof_tree
    from phase179_r12_lemma514_source_isolated.source import canonical_lemma514
    from phase179_r14_cited_short_exact_cardinality_isolated.source import canonical_514
    from phase179_r14_cited_short_exact_cardinality_isolated.rule import RULE_NAME as CARD_RULE
    from phase179_r16_cited_short_exact_nonzero_isolated.rule import (
        INJECTION_RULE, IMAGE_RULE, DOUBLE_RULE, unique_cited, injection_from_sequence,
        image_from_equality, verified_image, verified_injection,
    )
    from phase179_r17_cited_short_exact_nonzero_public.tests.test_public import capture_public_result
    from proof import ProofRule, apply_inference_match, find_inference_matches_for_rule

    row, context, result = capture_public_result(7, 7)
    store(folder / 'n7_public.json', row)
    active, target = context['bridge'], context['goal']
    seq, eq = canonical_514()[1], canonical_lemma514()[3]
    require(target == exact_prior_database_result(7, 7) and target.lhs == seq.middle_group
            and target.rhs.order == 8 and result.target == target.lhs, 'TARGET_CHANGED')
    require(target.rhs.generator == eq.lhs.expression, 'TARGET_GENERATOR_CHANGED')
    require(row['target_given_count'] == 0 and not _typed_reference_steps(active, target), 'TARGET_GIVEN_PRESENT')
    for key in ('status', 'web_key', 'trust_verified', 'open_goal_count', 'target_given_count', 'proven_step_count', 'model_citation_count'):
        emit('PUBLIC_' + key.upper(), row[key])
    for item in row['frontier']:
        emit('PUBLIC_FRONTIER', json.dumps(item, ensure_ascii=False))
    for line in row['rendered_lines']:
        emit('PUBLIC_WEB_LINE', line)

    # The exact public context is reused, but these direct probes are not the
    # actual recursive search. Do not append their nodes to result.proven_steps.
    provider = shared_expansion_provider(active, proof_target=target)
    left = admitted_prior_group_step(seq.source_group, proof_target=target, bridge=active)
    right = admitted_prior_group_step(seq.target_group, proof_target=target, bridge=active)
    require(all(p is not None and verified_db_step(p, proof_target=target, bridge=active)
                for p in (left, right)), 'END_GROUP_DB_NOT_VERIFIED')
    require(left.conclusion == exact_prior_database_result(6, 7)
            and right.conclusion == exact_prior_database_result(13, 1)
            and left.conclusion.rhs.order == 4 and right.conclusion.rhs.order == 2
            and left.conclusion.rhs.generator == eq.rhs.expression, 'END_GROUP_CHANGED')
    seq_leaf, eq_leaf = unique_cited(active, seq), unique_cited(active, eq)
    require(seq_leaf is not None and eq_leaf is not None, 'CITED_LEAF_MISSING')
    require(seq_leaf.inference_rule.literature_reference.locator == '(5.14)'
            and eq_leaf.inference_rule.literature_reference.locator == 'Lemma 5.14', 'SOURCE_LOCATOR_CHANGED')
    emit('CITED_SEQUENCE_AND_EQUALITY', 'VERIFIED')
    emit('EARLIER_DB_END_GROUPS', 'VERIFIED')

    card = FiniteGroupCardinality(seq.middle_group, 8)
    inject = injection_from_sequence(seq)
    double = NonZeroGroupElement(seq.middle_group, eq.lhs)
    image = image_from_equality(double, eq)
    require(inject is not None and image is not None, 'TYPED_SOURCE_SHAPE_CHANGED')
    source_order = FiniteElementOrder(seq.source_group, eq.rhs.expression, 4)
    image_order = FiniteElementOrder(seq.middle_group, image.element, 4)
    double_order = FiniteElementOrder(seq.middle_group, eq.lhs, 4)
    element_order = FiniteElementOrder(seq.middle_group, eq.lhs.expression, 8)
    cyclic = CyclicStructureStatement(target.lhs, target.rhs.generator, 8)
    goals = {
        'ROOT': target, 'CYCLIC_STRUCTURE': cyclic, 'CARDINALITY': card,
        'INJECTIVITY': inject, 'IMAGE_NONZERO': image, 'DOUBLE_NONZERO': double,
        'SOURCE_ELEMENT_ORDER': source_order, 'IMAGE_ELEMENT_ORDER': image_order,
        'DOUBLE_ELEMENT_ORDER': double_order, 'ELEMENT_ORDER': element_order,
    }
    options = {key: tuple(provider(goal)) for key, goal in goals.items()}
    probes = {}
    for key, goal in goals.items():
        found = options[key]
        probes[key] = {'goal': statement(goal), 'candidate_count': len(found),
                       'candidates': [{'rule': option.rule.name,
                                       'subgoals': [statement(g) for g in option.subgoals]}
                                      for option in found],
                       'observed_in_public_search': any(call['goal'] == statement(goal)
                                                       for call in row['provider_calls']),
                       'accepted_in_public_search': any(s.conclusion == goal for s in result.proven_steps),
                       'exact_cited_step_count': len(_typed_reference_steps(active, goal))}
        emit('PROBE_' + key, json.dumps(probes[key], ensure_ascii=False))
    store(folder / 'provider_probes.json', probes)
    for key in ('CARDINALITY', 'INJECTIVITY', 'IMAGE_NONZERO', 'DOUBLE_NONZERO', 'ELEMENT_ORDER'):
        require(probes[key]['exact_cited_step_count'] == 0, 'UNEXPECTED_DIRECT_GIVEN:' + key)

    def replay(key, name, parents):
        matching = tuple(o for o in options[key] if o.rule.name == name
                         and o.subgoals == tuple(p.conclusion for p in parents))
        require(len(matching) == 1, 'EXPECTED_RULE_NOT_UNIQUE:' + key)
        matches = find_inference_matches_for_rule(matching[0].rule, parents)
        require(len(matches) == 1, 'REPLAY_MATCH_NOT_UNIQUE:' + key)
        derived = apply_inference_match(matches[0])
        require(derived.rule is ProofRule.INFERENCE and derived.conclusion == goals[key]
                and derived.premises == parents, 'REPLAY_FAILED:' + key)
        return derived

    card_step = replay('CARDINALITY', CARD_RULE, (left, seq_leaf, right))
    inject_step = replay('INJECTIVITY', INJECTION_RULE, (seq_leaf,))
    image_step = replay('IMAGE_NONZERO', IMAGE_RULE, (left, inject_step))
    double_step = replay('DOUBLE_NONZERO', DOUBLE_RULE, (eq_leaf, image_step))
    require(verified_injection(inject_step, bridge=active)
            and verified_image(image_step, bridge=active, proof_target=target), 'REPLAY_ANCESTRY_FAILED')
    store(folder / 'separate_replay_tree.json', proof_tree((card_step, inject_step, image_step, double_step)))
    emit('PROBE_CARDINALITY_REPLAY', 8)
    emit('PROBE_DOUBLE_NONZERO_REPLAY', 'VERIFIED')

    # Conditional constructor check ONLY. These statements are obligations,
    # not proof steps. In particular no order-eight evidence is fabricated.
    require(cyclic_group_from_generator_order(card, element_order, requested=target) == target,
            'GENERAL_CYCLIC_CONSTRUCTOR_CHANGED')
    conditional = expand_cyclic_group_from_full_element_order(target, card, element_order)
    require(len(conditional) == 1 and conditional[0].subgoals == (card, element_order),
            'GENERAL_CYCLIC_OBLIGATION_CHANGED')
    require(not expand_cited_double_cyclic_root(target, (eq,))
            and not expand_cited_full_order_cyclic_structure(cyclic, (eq,))
            and not expand_public_order_four_from_nonzero_double(element_order), 'HISTORICAL_ORDER_FOUR_SCOPE_CHANGED')
    emit('GENERAL_CYCLIC_CONSTRUCTOR', 'CONDITIONAL_ONLY')
    emit('HISTORICAL_ORDER_FOUR_PROPOSERS', 'NOT_APPLICABLE_TO_8')
    emit('PROBE_REPLAY_NOT_PUBLIC_PROOF', 'YES')
    emit('PUBLIC_ELEMENT_ORDER_ACCEPTED', probes['ELEMENT_ORDER']['accepted_in_public_search'])
    return {'public': row, 'probes': probes, 'separate_replay': {'cardinality': 8, 'double_nonzero': True},
            'general_cyclic_constructor': 'conditional_only'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    base = Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir()) / 'EHPProofTracerAudit' / PACKAGE
    base.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix='attempt_', dir=base))
    report = {'gate': 'FAIL_PHASE179_R19', 'head': HEAD, 'dry_run': args.dry_run, 'full_pytest': 'NOT_RUN'}
    try:
        before = snapshot()
        preflight()
        from phase176_r3r46r1_prior_group_availability.pytest_runner import canonical_hopf_modules
        canonical_hopf_modules()
        if args.dry_run:
            report['gate'] = 'PASS_PHASE179_R19_DRYRUN'
        else:
            report['measurement'] = observe_n7(folder)
            report['focused'] = run_focused(folder)
            report['gate'] = 'PASS_PHASE179_R19_N7_SOURCE_FIRST_AUDIT'
        require(snapshot() == before, 'AUDIT_CHANGED_REPOSITORY')
        git('diff', '--check')
        emit('TRACKED_FILES_CHANGED', 0)
        emit('NEW_MATH_RULES', 0)
        emit('NEW_GIVEN_COUNT', 0)
    except Exception as exc:
        report.update(gate='FAIL_PHASE179_R19', error=repr(exc), traceback=traceback.format_exc())
        emit('ERROR', repr(exc))
    store(folder / 'report.json', report)
    emit('REPORT', folder / 'report.json')
    emit('FULL_PYTEST', 'NOT_RUN')
    emit('GATE', report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__ == '__main__':
    raise SystemExit(main())
```

## run.ps1

```powershell
param([switch]$DryRun)
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path -Parent $PSScriptRoot)
try {
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $env:PYTHONUTF8 = '1'
    $env:PYTHONIOENCODING = 'utf-8'
    $arguments = @('-B', '-m', 'phase179_r19_n7_source_first_audit.audit')
    if ($DryRun) { $arguments += '--dry-run' }
    & python @arguments
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
```

## README.md

```markdown
# Phase 179 R19 — n=7 Source-first Audit

Read-only audit of the actual public proof search for `(n, k) = (7, 7)` at reviewed commit `07303c8d48ac4d7b0d341ab20ccb2cc1a57646ef`.

The audit records the original search frontier before separately probing the shared provider in its screened source context. It checks existing cited short-exact cardinality and nonzero rules with authenticated earlier DB premises and exact cited leaves. Separate replay results are not inserted into the public proof tree. It checks the general cyclic-group constructor only conditionally; it creates no order-eight premise or completed proof. The historical order-four proposers must not be applicable to order eight.

Run `run.ps1 -DryRun`, then `run.ps1` from PowerShell. Reports are written outside the repository under `%LOCALAPPDATA%/EHPProofTracerAudit/phase179_r19_n7_source_first_audit/attempt_*`. A passing audit confirms measurement and regression checks, not completion of the n=7 proof. No production file, source registry, renderer, or search policy is changed. Five focused existing test files are run; the full suite is not run.
```
