# Phase 179 R20 — 実装コード全文

既存ファイル変更なし。以下は新規パッケージの全ファイル。

## README.md

````markdown
# Phase 179 R20 — Finite Cyclic Generator Image Order Isolated

This package adds one isolated typed inference: an injective suspension preserves the exact order of a finite cyclic generator. It reuses the existing R16 source authentication and the existing `FiniteElementOrder` type. It does not add a GIVEN, change an existing file, or connect a new public provider.

The supported inputs are concrete positive-stem Toda groups, an exact finite cyclic generator of integer order at least two, and a suspension whose injectivity is proved by an authenticated cited short exact sequence. The mathematical constructor is conditional, not a ProofStep. The actual rule requires an admissible earlier database or uniquely linked cited source presentation and the R16 verified injection ancestry. No target group can be used as its own prior.

The audit compares the existing n=6 completion and n=7 R19 frontier with isolated replay results. The isolated results are not part of the accepted public proof. The new tests use both actual (5.14) sequences, wrong orders, generators, maps and endpoints, forged or missing premises, absent or duplicate citations, and a target self-citation. Existing focused tests are executed in fresh canonical-module processes; the full test suite is not run.

Run from the repository root on reviewed develop HEAD `31e1c5b7db81f1ff0e8d34beb9217988bae34ade`:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\phase179_r20_finite_cyclic_image_order_isolated\run.ps1 -DryRun
powershell -NoProfile -ExecutionPolicy Bypass -File .\phase179_r20_finite_cyclic_image_order_isolated\run.ps1
```

Expected final gate: `PASS_PHASE179_R20_FINITE_CYCLIC_IMAGE_ORDER_ISOLATED`.

Order transfer through the cited equality, the inference from the order of a double to the order of its original element, and public full-order cyclic expansion remain outside R20.
````

## __init__.py

```python
"""Phase 179 R20: isolated finite cyclic generator image order."""
```

## audit.py

```python
"""Read-only R20 isolated generator image order audit."""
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
HEAD = '31e1c5b7db81f1ff0e8d34beb9217988bae34ade'
PINS = {
    'phase179_r19_n7_source_first_audit/audit.py': '9b30317593b1e2bd146fb83b8366ffa266be5433',
    'phase177_r15_finite_cyclic_delta_injective_public/provider.py': 'd22833c2ee5ad7c54c7690436e608e225c61a6e0',
    'phase169_r10e5_composite_generator_image/rule.py': '01acace3eb273d47091421a61291ee54b51c369f',
    'homotopy_groups.py': '883faf1b4a067485c9127f14dbb575aaa195960e',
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
    PACKAGE + '/tests/test_rule.py',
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
    print('PHASE179_R20_' + key + '=' + str(value), flush=True)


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


def observe(folder):
    """Measure the public path, then replay the new isolated rule separately."""
    from expression import MapApplication
    from map_facts import EHP_E_MAP
    from phase165_r3_recursive_search import _typed_reference_steps
    from phase165_r52_r9_shared_math import shared_expansion_provider
    from phase169_r10e4_ordered_db_prior.db_prior import admitted_prior_group_step, verified_db_step
    from phase171_r2j_r4_r7_nonzero_nu_order.source import FiniteElementOrder
    from phase178_r1_k6_source_first_audit.audit import proof_tree, statement
    from phase179_r14_cited_short_exact_cardinality_isolated.source import canonical_514
    from phase179_r16_cited_short_exact_nonzero_isolated.rule import (
        INJECTION_RULE, injection_from_sequence, unique_cited, verified_injection,
    )
    from phase179_r17_cited_short_exact_nonzero_public.tests.test_public import (
        capture_public_result, verify_completed_ancestry,
    )
    from phase179_r20_finite_cyclic_image_order_isolated.rule import (
        RULE_NAME, expand_cited_generator_image_order, verified_generator_image_order,
    )
    from proof import ProofRule, apply_inference_match, find_inference_matches_for_rule

    def replay(option, parents):
        require(option.subgoals == tuple(p.conclusion for p in parents), 'REPLAY_PREMISES_CHANGED')
        matches = find_inference_matches_for_rule(option.rule, parents)
        require(len(matches) == 1, 'REPLAY_NOT_UNIQUE')
        result = apply_inference_match(matches[0])
        require(result.rule is ProofRule.INFERENCE and result.premises == parents, 'REPLAY_FAILED')
        return result

    report = {}
    for n in (6, 7):
        row, context, result = capture_public_result(n, 7)
        store(folder / ('n%d_public.json' % n), row)
        active, target = context['bridge'], context['goal']
        seq = canonical_514()[n-6]
        require(target.lhs == seq.middle_group and row['target_given_count'] == 0,
                'PUBLIC_TARGET_CHANGED')
        if n == 6:
            counts = verify_completed_ancestry(row, context, result)
            require(counts['root_ancestry_count'] == 11 and row['model_citation_count'] == 4,
                    'N6_PROOF_CHANGED')
        else:
            require(row['status'] == 'search_failed' and row['web_key'] == 'generic-partial-proof'
                    and row['open_goal_count'] == 3 and row['proven_step_count'] == 0
                    and not row['trust_verified'], 'R19_PUBLIC_FRONTIER_CHANGED')
        before = proof_tree(result.proven_steps)
        prior = admitted_prior_group_step(seq.source_group, proof_target=target, bridge=active)
        require(prior is not None and verified_db_step(prior, proof_target=target, bridge=active),
                'PRIOR_NOT_VERIFIED')
        leaf = unique_cited(active, seq)
        require(leaf is not None and leaf.inference_rule.literature_reference.locator == '(5.14)',
                'CITED_SEQUENCE_MISSING')
        inject = injection_from_sequence(seq)
        provider = shared_expansion_provider(active, proof_target=target)
        choices = tuple(o for o in provider(inject) if o.rule.name == INJECTION_RULE
                        and o.subgoals == (seq,))
        require(len(choices) == 1, 'R16_INJECTION_NOT_UNIQUE')
        injection = replay(choices[0], (leaf,))
        require(verified_injection(injection, bridge=active), 'R16_INJECTION_UNVERIFIED')
        goal = FiniteElementOrder(seq.middle_group, MapApplication(EHP_E_MAP, prior.conclusion.rhs.generator),
                                  prior.conclusion.rhs.order)
        require(goal.order == (2 if n == 6 else 4), 'SOURCE_ORDER_CHANGED')
        require(not _typed_reference_steps(active, goal) and not _typed_reference_steps(active, target),
                'DIRECT_GIVEN_PRESENT')
        options = expand_cited_generator_image_order(goal, bridge=active, proof_target=target)
        require(len(options) == 1 and options[0].rule.name == RULE_NAME, 'R20_RULE_NOT_UNIQUE')
        derived = replay(options[0], (prior, injection))
        require(derived.conclusion == goal and verified_generator_image_order(
            derived, bridge=active, proof_target=target), 'R20_ANCESTRY_UNVERIFIED')
        require(not any(o.rule.name == RULE_NAME for o in provider(goal)), 'R20_PUBLIC_CONNECTION_PRESENT')
        require(proof_tree(result.proven_steps) == before, 'PUBLIC_PROOF_MUTATED')
        store(folder / ('n%d_isolated_image_order_tree.json' % n), proof_tree((derived,)))
        emit('IMAGE_ORDER_N'+str(n), goal.order)
        emit('ISOLATED_ANCESTRY_N'+str(n), 'VERIFIED')
        emit('PUBLIC_STATUS_N'+str(n), row['status'])
        report[str(n)] = {'public': row, 'isolated_goal': statement(goal),
                          'isolated_tree': proof_tree((derived,)), 'public_connected': False}
    emit('N6_COMPLETED_ANCESTRY', 'VERIFIED')
    emit('N7_R19_PUBLIC_FRONTIER', 'UNCHANGED')
    emit('ISOLATED_REPLAY_NOT_PUBLIC_PROOF', 'YES')
    emit('PUBLIC_PROVIDER', 'UNCHANGED')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    base = Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir()) / 'EHPProofTracerAudit' / PACKAGE
    base.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix='attempt_', dir=base))
    report = {'gate': 'FAIL_PHASE179_R20', 'head': HEAD, 'dry_run': args.dry_run, 'full_pytest': 'NOT_RUN'}
    try:
        before = snapshot()
        preflight()
        from phase176_r3r46r1_prior_group_availability.pytest_runner import canonical_hopf_modules
        canonical_hopf_modules()
        if args.dry_run:
            report['gate'] = 'PASS_PHASE179_R20_DRYRUN'
        else:
            report['measurement'] = observe(folder)
            report['focused'] = run_focused(folder)
            report['gate'] = 'PASS_PHASE179_R20_FINITE_CYCLIC_IMAGE_ORDER_ISOLATED'
        require(snapshot() == before, 'AUDIT_CHANGED_REPOSITORY')
        git('diff', '--check')
        emit('TRACKED_FILES_CHANGED', 0)
        emit('NEW_ISOLATED_MATH_RULES', 1)
        emit('NEW_GIVEN_COUNT', 0)
        emit('NEW_PUBLIC_RULES', 0)
    except Exception as exc:
        report.update(gate='FAIL_PHASE179_R20', error=repr(exc), traceback=traceback.format_exc())
        emit('ERROR', repr(exc))
    store(folder / 'report.json', report)
    emit('REPORT', folder / 'report.json')
    emit('FULL_PYTEST', 'NOT_RUN')
    emit('GATE', report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__ == '__main__':
    raise SystemExit(main())
```

## rule.py

```python
"""Exact order of a finite cyclic generator under a verified cited suspension injection.

Only typed inference obligations are produced. No source, proof target,
public provider, or renderer is modified.
"""
from expression import MapApplication
from homotopy_groups import FiniteCyclicGroup, TodaPrimaryGroup, TodaSuspensionMap
from map_facts import EHP_E_MAP
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r14_r6_generic_iso import MapInjective
from phase165_r3_recursive_search import GoalExpansion
from phase169_r10e4_ordered_db_prior.db_prior import admitted_prior_group_step, group_coordinates
from phase169_r10e5_composite_generator_image.rule import _endpoints
from phase171_r2j_r4_r7_nonzero_nu_order.source import FiniteElementOrder, NonZeroGroupElement
from phase177_r15_finite_cyclic_delta_injective_public.provider import presentation_candidates
from phase179_r16_cited_short_exact_nonzero_isolated.rule import (
    injection_from_sequence, unique_cited, valid_image, verified_injection,
    verified_presentation,
)
from proof import InferenceRule, PremisePattern, ProofRule, ProofStep, Relation, RelationType

RULE_NAME = 'verified finite cyclic generator preserves exact order under cited short exact injection'


def concrete_group(group):
    """Restrict this adapter to concrete positive-stem Toda groups."""
    return (type(group) is TodaPrimaryGroup
            and type(group.group_dimension) is int and type(group.sphere_dimension) is int
            and group.group_dimension > group.sphere_dimension >= 2)


def finite_cyclic_image_order(source, injection, image):
    """Conditional mathematical constructor; not evidence or a ProofStep."""
    if (type(source) is not Relation or source.relation_type is not RelationType.EQUALITY
            or not concrete_group(source.lhs) or type(source.rhs) is not FiniteCyclicGroup
            or type(source.rhs.order) is not int or source.rhs.order < 2
            or type(injection) is not MapInjective or type(injection.map) is not TodaSuspensionMap
            or not concrete_group(injection.map.source_group)
            or not concrete_group(injection.map.target_group)
            or type(image) is not MapApplication or image.map != EHP_E_MAP
            or source.rhs.generator != image.expression):
        return None
    a, b = injection.map.source_group, injection.map.target_group
    if (source.lhs != a or _endpoints(image.expression) != (a.group_dimension, a.sphere_dimension)
            or b != TodaPrimaryGroup(a.group_dimension + 1, a.sphere_dimension + 1)):
        return None
    if not valid_image(NonZeroGroupElement(b, image), source, injection):
        return None
    return FiniteElementOrder(b, image, source.rhs.order)


def verified_generator_image_order(step, *, bridge, proof_target):
    """Check the specific R20 conclusion and its authenticated premise ancestry."""
    if (not isinstance(bridge, RegistryBridgeResult) or group_coordinates(proof_target) is None
            or not isinstance(step, ProofStep) or step.rule is not ProofRule.INFERENCE
            or step.inference_rule is None or step.inference_rule.name != RULE_NAME
            or len(step.premises) != 2 or type(step.conclusion) is not FiniteElementOrder
            or type(step.conclusion.order) is not int or step.conclusion.order < 2):
        return False
    source, injection = step.premises
    return (verified_presentation(source, bridge=bridge, proof_target=proof_target)
            and verified_injection(injection, bridge=bridge)
            and finite_cyclic_image_order(source.conclusion, injection.conclusion,
                                          step.conclusion.element) == step.conclusion)


def cited_generator_image_order_rule(goal, source, injection, *, bridge, proof_target):
    """Both premises must be independently verified, not merely typed claims."""
    if (type(goal) is not FiniteElementOrder or type(goal.order) is not int
            or goal.order < 2 or not isinstance(bridge, RegistryBridgeResult)
            or group_coordinates(proof_target) is None
            or finite_cyclic_image_order(source, injection, goal.element) != goal
            or group_coordinates(source) == group_coordinates(proof_target)):
        raise ValueError('invalid finite cyclic generator image order context')

    def guard(premises, bindings):
        return (len(premises) == 2
                and tuple(p.conclusion for p in premises) == (source, injection)
                and verified_presentation(premises[0], bridge=bridge, proof_target=proof_target)
                and verified_injection(premises[1], bridge=bridge)
                and finite_cyclic_image_order(premises[0].conclusion, premises[1].conclusion,
                                              goal.element) == goal)

    return InferenceRule(
        name=RULE_NAME,
        description='An injective suspension preserves the exact order of a verified finite cyclic generator.',
        premise_patterns=(PremisePattern(statement_type=Relation, statement_pattern=source,
                                         proof_rule=ProofRule.GIVEN),
                          PremisePattern(statement_type=MapInjective, statement_pattern=injection,
                                         proof_rule=ProofRule.INFERENCE)),
        conclusion_pattern=goal, match_guard=guard,
    )


def expand_cited_generator_image_order(goal, *, bridge, proof_target):
    """Source-first isolated expansion; do not connect this to the shared provider."""
    if (type(goal) is not FiniteElementOrder or type(goal.order) is not int or goal.order < 2
            or not concrete_group(goal.group) or type(goal.element) is not MapApplication
            or goal.element.map != EHP_E_MAP or not isinstance(bridge, RegistryBridgeResult)
            or group_coordinates(proof_target) is None):
        return ()
    options = []
    for link in bridge.proof_links:
        step = link.step
        if not isinstance(step, ProofStep):
            continue
        injection = injection_from_sequence(step.conclusion)
        if (injection is None or injection.map.target_group != goal.group
                or unique_cited(bridge, step.conclusion) != step):
            continue
        for source in presentation_candidates(injection.map.source_group, bridge=bridge,
                                               proof_target=proof_target):
            if (group_coordinates(source) == group_coordinates(proof_target)
                    or finite_cyclic_image_order(source, injection, goal.element) != goal):
                continue
            # Require an actually admissible earlier DB or uniquely linked cited presentation.
            cited = unique_cited(bridge, source)
            prior = admitted_prior_group_step(injection.map.source_group, proof_target=proof_target,
                                              bridge=bridge)
            if not any(p is not None and p.conclusion == source
                       and verified_presentation(p, bridge=bridge, proof_target=proof_target)
                       for p in (cited, prior)):
                continue
            subgoals = (source, injection)
            if any(o.subgoals == subgoals for o in options):
                continue
            options.append(GoalExpansion(cited_generator_image_order_rule(
                goal, source, injection, bridge=bridge, proof_target=proof_target), subgoals))
    return tuple(options)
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
    $arguments = @('-B', '-m', 'phase179_r20_finite_cyclic_image_order_isolated.audit')
    if ($DryRun) { $arguments += '--dry-run' }
    & python @arguments
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
```

## tests/test_rule.py

```python
"""Replay the isolated inference on two authentic short exact sequences."""
from dataclasses import replace

import pytest

from expression import MapApplication, Multiple
from homotopy_groups import TodaPrimaryGroup, TodaSuspensionMap
from map_facts import EHP_E_MAP, EHP_H_MAP
from phase165_r3_recursive_search import _typed_reference_steps
from phase165_r14_r6_generic_iso import MapInjective
from phase165_r52_r9_shared_math import shared_expansion_provider
from phase171_r2j_r4_r7_nonzero_nu_order.source import FiniteElementOrder
from phase179_r16_cited_short_exact_nonzero_isolated.tests.test_rule import case, public, replay
from phase179_r20_finite_cyclic_image_order_isolated.rule import (
    RULE_NAME, cited_generator_image_order_rule, expand_cited_generator_image_order,
    finite_cyclic_image_order, verified_generator_image_order,
)
from proof import ProofRule, ProofStep, apply_inference_match, find_inference_matches_for_rule


@pytest.fixture
def actual(case):
    active, target, prior, seq, eq, double, image, injection = case
    _, steps = replay(case)
    inject = steps[0]
    goal = FiniteElementOrder(image.group, image.element, prior.conclusion.rhs.order)
    option, = expand_cited_generator_image_order(goal, bridge=active, proof_target=target)
    assert option.rule.name == RULE_NAME and option.subgoals == (prior.conclusion, injection)
    parents = (prior, inject)
    match, = find_inference_matches_for_rule(option.rule, parents)
    step = apply_inference_match(match)
    return active, target, seq, eq, goal, option, parents, step


def test_real_image_order_ancestry(actual):
    active, target, seq, eq, goal, option, parents, step = actual
    assert step.rule is ProofRule.INFERENCE and step.conclusion == goal and step.premises == parents
    assert parents[1].premises == (seq,)
    assert verified_generator_image_order(step, bridge=active, proof_target=target)
    assert goal.order == (2 if goal.group.sphere_dimension == 6 else 4)
    assert goal.element == MapApplication(EHP_E_MAP, eq.conclusion.rhs.expression)
    assert not _typed_reference_steps(active, goal) and not _typed_reference_steps(active, target)
    print('PHASE179_R20_IMAGE_ORDER_N'+str(goal.group.sphere_dimension)+'='+str(goal.order))


def test_forged_or_missing_premises(actual):
    active, target, seq, eq, goal, option, parents, step = actual
    prior, inject = parents
    for bad in (ProofStep(prior.conclusion, (), ProofRule.GIVEN),
                replace(prior, note='forged'), replace(prior, rule=ProofRule.INFERENCE)):
        assert not find_inference_matches_for_rule(option.rule, (bad, inject))
        assert not verified_generator_image_order(replace(step, premises=(bad, inject)),
                                                   bridge=active, proof_target=target)
    for bad in (ProofStep(inject.conclusion, (), ProofRule.INFERENCE),
                replace(inject, rule=ProofRule.GIVEN), replace(inject, premises=(eq,)),
                replace(inject, premises=(replace(seq, note='forged'),))):
        assert not find_inference_matches_for_rule(option.rule, (prior, bad))
        assert not verified_generator_image_order(replace(step, premises=(prior, bad)),
                                                   bridge=active, proof_target=target)
    for missing in ((), (prior,), (inject,)):
        assert not find_inference_matches_for_rule(option.rule, missing)
    assert not verified_generator_image_order(replace(step, rule=ProofRule.GIVEN),
                                               bridge=active, proof_target=target)


def test_source_links_and_self_citation(actual):
    active, target, seq, eq, goal, option, parents, step = actual
    link, = [link for link in active.proof_links if link.step == seq]
    for modified in (replace(active, proof_links=tuple(l for l in active.proof_links if l != link)),
                     replace(active, proof_links=active.proof_links+(link,))):
        assert not expand_cited_generator_image_order(goal, bridge=modified, proof_target=target)
        rule = cited_generator_image_order_rule(goal, *option.subgoals, bridge=modified, proof_target=target)
        assert not find_inference_matches_for_rule(rule, parents)
        assert not verified_generator_image_order(step, bridge=modified, proof_target=target)
    assert not expand_cited_generator_image_order(goal, bridge=active, proof_target=parents[0].conclusion)
    with pytest.raises(ValueError):
        cited_generator_image_order_rule(goal, *option.subgoals, bridge=active,
                                        proof_target=parents[0].conclusion)


def test_geometry_generator_order_and_conditional_generality(actual):
    active, target, seq, eq, goal, option, parents, step = actual
    source, injection = option.subgoals
    for m in (0, 1, True, -1):
        assert finite_cyclic_image_order(replace(source, rhs=replace(source.rhs, order=m)),
                                         injection, goal.element) is None
    for m in (2, 4, 8, 16):
        # A conditional constructor check only; no synthetic proof premise is accepted.
        claim = replace(source, rhs=replace(source.rhs, order=m))
        assert finite_cyclic_image_order(claim, injection, goal.element) == replace(goal, order=m)
    assert finite_cyclic_image_order(source, injection, replace(goal.element, map=EHP_H_MAP)) is None
    assert finite_cyclic_image_order(source, injection, replace(goal.element, expression=eq.conclusion.lhs.expression)) is None
    assert finite_cyclic_image_order(source, injection, replace(goal.element, expression=Multiple(2, goal.element.expression))) is None
    wrong = MapInjective(TodaSuspensionMap(source.lhs, TodaPrimaryGroup(20, 10)))
    assert finite_cyclic_image_order(source, wrong, goal.element) is None
    for invalid in (replace(goal, order=goal.order*2), replace(goal, order=True),
                    replace(goal, group=source.lhs), replace(goal, element=eq.conclusion.lhs)):
        assert not expand_cited_generator_image_order(invalid, bridge=active, proof_target=target)
    assert not expand_cited_generator_image_order(goal, bridge=active, proof_target=None)
    assert not expand_cited_generator_image_order(target, bridge=active, proof_target=target)


def test_public_provider_remains_unconnected(actual):
    active, target, seq, eq, goal, option, parents, step = actual
    provider = shared_expansion_provider(active, proof_target=target)
    assert not any(candidate.rule.name == RULE_NAME for candidate in provider(goal))
    assert not any(candidate.rule.name == RULE_NAME for candidate in provider(target))
```
