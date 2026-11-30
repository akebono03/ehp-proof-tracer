# Phase 179 R21 — 全コード

既存ファイルは変更しない。以下の新規ファイルはすべてパッケージ直下または記載の相対位置に追加する。実リポジトリでの pytest は未実行。

## `README.md`

```markdown
# Phase 179 R21 — Element Order Transfer Isolated

This additive package implements a single isolated inference: exact element order transfer through an authenticated literal suspension equality $2x=E(y)$. It reuses the R16 typed equality adapter and R20 exact image-order ancestry verification. No registry, shared provider, renderer, or existing file is changed.

The mathematical implication is $x=y,\ \operatorname{ord}(y)=m \Rightarrow \operatorname{ord}(x)=m$. The adapter is deliberately restricted to the existing typed double/suspension route and finite orders at least two. It does not infer the order of the undoubled element (R22).

From the repository root, run `git fetch origin`, then `powershell -NoProfile -ExecutionPolicy Bypass -File .\phase179_r21_element_order_transfer_isolated\run.ps1 -DryRun` and repeat without `-DryRun`. The audit requires reviewed develop HEAD `fc21767fa68a7eb8ad04b732dedd1bdfbb2f76d0`, a clean tracked worktree, and no unrelated untracked files. It writes reports outside the repository, replays both isolated proofs, checks the existing public results, and runs only focused pytest groups. Full pytest is deferred until Phase closeout.

Expected final gate: `PASS_PHASE179_R21_ELEMENT_ORDER_TRANSFER_ISOLATED`. The package has been syntax-checked but repository-integrated tests must be run locally; no PASS is asserted in advance.

```

## `__init__.py`

```python

```

## `audit.py`

```python
"""Read-only R21 isolated order transfer audit, pinned to the reviewed develop HEAD."""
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
HEAD = 'fc21767fa68a7eb8ad04b732dedd1bdfbb2f76d0'
PINS = {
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
    PACKAGE + '/tests/test_rule.py',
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
    print('PHASE179_R21_' + key + '=' + str(value), flush=True)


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


def replay(option, parents):
    from proof import ProofRule, apply_inference_match, find_inference_matches_for_rule

    require(option.subgoals == tuple(p.conclusion for p in parents), 'REPLAY_PREMISES_CHANGED')
    matches = find_inference_matches_for_rule(option.rule, parents)
    require(len(matches) == 1, 'REPLAY_NOT_UNIQUE')
    result = apply_inference_match(matches[0])
    require(result.rule is ProofRule.INFERENCE and result.premises == parents, 'REPLAY_FAILED')
    return result


def observe(folder):
    from expression import MapApplication
    from map_facts import EHP_E_MAP
    from phase165_r3_recursive_search import _typed_reference_steps
    from phase165_r52_r9_shared_math import shared_expansion_provider
    from phase169_r10e4_ordered_db_prior.db_prior import admitted_prior_group_step, verified_db_step
    from phase171_r2j_r4_r7_nonzero_nu_order.source import FiniteElementOrder
    from phase178_r1_k6_source_first_audit.audit import proof_tree, statement
    from phase179_r12_lemma514_source_isolated.source import canonical_lemma514
    from phase179_r14_cited_short_exact_cardinality_isolated.source import canonical_514
    from phase179_r16_cited_short_exact_nonzero_isolated.rule import (
        INJECTION_RULE, injection_from_sequence, unique_cited, verified_injection,
    )
    from phase179_r17_cited_short_exact_nonzero_public.tests.test_public import (
        capture_public_result, verify_completed_ancestry,
    )
    from phase179_r20_finite_cyclic_image_order_isolated.rule import (
        RULE_NAME as IMAGE_RULE, expand_cited_generator_image_order,
    )
    from phase179_r21_element_order_transfer_isolated.rule import (
        RULE_NAME, expand_cited_element_order_transfer, verified_element_order_transfer,
        verified_r20_image_order,
    )

    report = {}
    for n in (6, 7):
        row, context, result = capture_public_result(n, 7)
        store(folder / ('n%d_public.json' % n), row)
        active, target = context['bridge'], context['goal']
        seq = canonical_514()[n-6]
        eq = canonical_lemma514()[5 if n == 6 else 3]
        require(target.lhs == seq.middle_group and row['target_given_count'] == 0,
                'PUBLIC_TARGET_CHANGED')
        if n == 6:
            counts = verify_completed_ancestry(row, context, result)
            require(counts['root_ancestry_count'] == 11 and row['model_citation_count'] == 4,
                    'N6_PROOF_CHANGED')
        else:
            require(row['status'] == 'search_failed' and row['web_key'] == 'generic-partial-proof'
                    and row['open_goal_count'] == 3 and row['proven_step_count'] == 0
                    and row['model_citation_count'] == 0 and not row['trust_verified'],
                    'R19_PUBLIC_FRONTIER_CHANGED')
        before = proof_tree(result.proven_steps)
        prior = admitted_prior_group_step(seq.source_group, proof_target=target, bridge=active)
        require(prior is not None and verified_db_step(prior, proof_target=target, bridge=active),
                'PRIOR_NOT_VERIFIED')
        leaf = unique_cited(active, seq)
        equality = unique_cited(active, eq)
        require(leaf is not None and leaf.inference_rule.literature_reference.locator == '(5.14)',
                'CITED_SEQUENCE_MISSING')
        require(equality is not None and equality.inference_rule.literature_reference.locator == 'Lemma 5.14',
                'CITED_EQUALITY_MISSING')
        inject = injection_from_sequence(seq)
        provider = shared_expansion_provider(active, proof_target=target)
        choices = tuple(o for o in provider(inject) if o.rule.name == INJECTION_RULE and o.subgoals == (seq,))
        require(len(choices) == 1, 'R16_INJECTION_NOT_UNIQUE')
        injection = replay(choices[0], (leaf,))
        require(verified_injection(injection, bridge=active), 'R16_INJECTION_UNVERIFIED')
        image = FiniteElementOrder(seq.middle_group, MapApplication(EHP_E_MAP, prior.conclusion.rhs.generator),
                                   prior.conclusion.rhs.order)
        goal = FiniteElementOrder(seq.middle_group, eq.lhs, image.order)
        require(goal.order == (2 if n == 6 else 4), 'SOURCE_ORDER_CHANGED')
        require(all(not _typed_reference_steps(active, c) for c in (image, goal, target)), 'DIRECT_GIVEN_PRESENT')
        image_options = expand_cited_generator_image_order(image, bridge=active, proof_target=target)
        require(len(image_options) == 1 and image_options[0].rule.name == IMAGE_RULE, 'R20_RULE_NOT_UNIQUE')
        image_step = replay(image_options[0], (prior, injection))
        require(verified_r20_image_order(image_step, bridge=active, proof_target=target), 'R20_ANCESTRY_UNVERIFIED')
        options = expand_cited_element_order_transfer(goal, bridge=active, proof_target=target)
        require(len(options) == 1 and options[0].rule.name == RULE_NAME, 'R21_RULE_NOT_UNIQUE')
        derived = replay(options[0], (equality, image_step))
        require(derived.conclusion == goal and verified_element_order_transfer(
            derived, bridge=active, proof_target=target), 'R21_ANCESTRY_UNVERIFIED')
        require(not any(o.rule.name in (RULE_NAME, IMAGE_RULE) for c in (image, goal, target)
                        for o in provider(c)), 'ISOLATED_PUBLIC_CONNECTION_PRESENT')
        require(proof_tree(result.proven_steps) == before, 'PUBLIC_PROOF_MUTATED')
        store(folder / ('n%d_isolated_double_order_tree.json' % n), proof_tree((derived,)))
        emit('DOUBLE_ORDER_N'+str(n), goal.order)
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
    report = {'gate': 'FAIL_PHASE179_R21', 'head': HEAD, 'dry_run': args.dry_run, 'full_pytest': 'NOT_RUN'}
    try:
        before = snapshot()
        preflight()
        from phase176_r3r46r1_prior_group_availability.pytest_runner import canonical_hopf_modules
        canonical_hopf_modules()
        if args.dry_run:
            report['gate'] = 'PASS_PHASE179_R21_DRYRUN'
        else:
            report['measurement'] = observe(folder)
            report['focused'] = run_focused(folder)
            report['gate'] = 'PASS_PHASE179_R21_ELEMENT_ORDER_TRANSFER_ISOLATED'
        require(snapshot() == before, 'AUDIT_CHANGED_REPOSITORY')
        git('diff', '--check')
        emit('TRACKED_FILES_CHANGED', 0)
        emit('NEW_ISOLATED_MATH_RULES', 1)
        emit('NEW_GIVEN_COUNT', 0)
        emit('NEW_PUBLIC_RULES', 0)
    except Exception as exc:
        report.update(gate='FAIL_PHASE179_R21', error=repr(exc), traceback=traceback.format_exc())
        emit('ERROR', repr(exc))
    store(folder / 'report.json', report)
    emit('REPORT', folder / 'report.json')
    emit('FULL_PYTEST', 'NOT_RUN')
    emit('GATE', report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__ == '__main__':
    raise SystemExit(main())

```

## `rule.py`

```python
"""Isolated exact order transport across a cited typed suspension equality."""
from dataclasses import replace

from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r3_recursive_search import GoalExpansion
from phase169_r10e4_ordered_db_prior.db_prior import group_coordinates
from phase171_r2j_r4_r7_nonzero_nu_order.source import FiniteElementOrder, NonZeroGroupElement
from phase179_r16_cited_short_exact_nonzero_isolated.rule import image_from_equality, unique_cited
from phase179_r20_finite_cyclic_image_order_isolated.rule import (
    cited_generator_image_order_rule, concrete_group, expand_cited_generator_image_order,
    verified_generator_image_order,
)
from proof import InferenceRule, PremisePattern, ProofRule, ProofStep, Relation

RULE_NAME = 'verified cited suspension equality transfers exact element order to double'


def image_order_from_equality(goal, equality):
    """Read the original typed 2*x=E(y) as an image-order obligation only."""
    if (type(goal) is not FiniteElementOrder or not concrete_group(goal.group)
            or type(goal.order) is not int or goal.order < 2):
        return None
    image = image_from_equality(NonZeroGroupElement(goal.group, goal.element), equality)
    if image is None:
        return None
    return FiniteElementOrder(image.group, image.element, goal.order)


def element_order_transfer(equality, image_order):
    """Conditional constructor; neither premise is established by this function."""
    if (type(equality) is not Relation or type(image_order) is not FiniteElementOrder
            or type(image_order.order) is not int or image_order.order < 2):
        return None
    goal = FiniteElementOrder(image_order.group, equality.lhs, image_order.order)
    return goal if image_order_from_equality(goal, equality) == image_order else None


def verified_r20_image_order(step, *, bridge, proof_target):
    """Recheck R20 ancestry and canonical rule metadata, not a supplied guard."""
    if (not isinstance(step, ProofStep) or step.note is not None
            or step.foundational_reference is not None
            or len(step.premises) != 2 or not all(isinstance(p, ProofStep) for p in step.premises)
            or not verified_generator_image_order(step, bridge=bridge, proof_target=proof_target)):
        return False
    source, injection = step.premises
    canonical = cited_generator_image_order_rule(
        step.conclusion, source.conclusion, injection.conclusion,
        bridge=bridge, proof_target=proof_target)
    return (replace(step.inference_rule, match_guard=None) == replace(canonical, match_guard=None)
            and canonical.match_guard(step.premises, ()))


def cited_element_order_transfer_rule(goal, equality, image_order, *, bridge, proof_target):
    if (not isinstance(bridge, RegistryBridgeResult) or group_coordinates(proof_target) is None
            or element_order_transfer(equality, image_order) != goal
            or type(goal) is not FiniteElementOrder or type(goal.order) is not int):
        raise ValueError('invalid cited element order transfer context')

    def guard(premises, bindings):
        cited = unique_cited(bridge, equality)
        return (len(premises) == 2 and cited is not None and premises[0] == cited
                and premises[1].conclusion == image_order
                and verified_r20_image_order(premises[1], bridge=bridge, proof_target=proof_target)
                and element_order_transfer(premises[0].conclusion, premises[1].conclusion) == goal)

    return InferenceRule(
        name=RULE_NAME,
        description='A verified literal suspension equality transfers the exact order of its proved image.',
        premise_patterns=(PremisePattern(statement_type=Relation, statement_pattern=equality,
                                         proof_rule=ProofRule.GIVEN),
                          PremisePattern(statement_type=FiniteElementOrder, statement_pattern=image_order,
                                         proof_rule=ProofRule.INFERENCE)),
        conclusion_pattern=goal, match_guard=guard,
    )


def verified_element_order_transfer(step, *, bridge, proof_target):
    """Independently verify a result against the literal source and R20 ancestry."""
    if (not isinstance(step, ProofStep) or step.rule is not ProofRule.INFERENCE
            or step.inference_rule is None or step.inference_rule.name != RULE_NAME
            or step.note is not None or step.foundational_reference is not None
            or len(step.premises) != 2 or type(step.conclusion) is not FiniteElementOrder
            or not all(isinstance(p, ProofStep) for p in step.premises)
            or not isinstance(bridge, RegistryBridgeResult) or group_coordinates(proof_target) is None):
        return False
    equality, image_order = step.premises
    if element_order_transfer(equality.conclusion, image_order.conclusion) != step.conclusion:
        return False
    if type(step.conclusion.order) is not int:
        return False
    canonical = cited_element_order_transfer_rule(
        step.conclusion, equality.conclusion, image_order.conclusion,
        bridge=bridge, proof_target=proof_target)
    return (replace(step.inference_rule, match_guard=None) == replace(canonical, match_guard=None)
            and canonical.match_guard(step.premises, ()))


def expand_cited_element_order_transfer(goal, *, bridge, proof_target):
    """Offer isolated backward obligations only; no shared provider registration."""
    if (type(goal) is not FiniteElementOrder or not concrete_group(goal.group)
            or type(goal.order) is not int or goal.order < 2
            or not isinstance(bridge, RegistryBridgeResult) or group_coordinates(proof_target) is None):
        return ()
    options = []
    for link in bridge.proof_links:
        step = link.step
        if not isinstance(step, ProofStep):
            continue
        equality = step.conclusion
        image_order = image_order_from_equality(goal, equality)
        if image_order is None or unique_cited(bridge, equality) != step:
            continue
        if not expand_cited_generator_image_order(image_order, bridge=bridge, proof_target=proof_target):
            continue
        subgoals = (equality, image_order)
        if any(o.subgoals == subgoals for o in options):
            continue
        options.append(GoalExpansion(cited_element_order_transfer_rule(
            goal, equality, image_order, bridge=bridge, proof_target=proof_target), subgoals))
    return tuple(options)

```

## `run.ps1`

```powershell
param([switch]$DryRun)
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path -Parent $PSScriptRoot)
try {
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $env:PYTHONUTF8 = '1'
    $env:PYTHONIOENCODING = 'utf-8'
    $arguments = @('-B', '-m', 'phase179_r21_element_order_transfer_isolated.audit')
    if ($DryRun) { $arguments += '--dry-run' }
    & python @arguments
    exit $LASTEXITCODE
} finally {
    Pop-Location
}

```

## `tests/test_rule.py`

```python
"""Real Lemma 5.14 leaves and R20 image-order replay for both dimensions."""
from dataclasses import replace

import pytest

from expression import MapApplication, Suspension
from homotopy_groups import TodaPrimaryGroup, TodaSuspensionMap
from map_facts import EHP_E_MAP, EHP_H_MAP
from phase165_r3_recursive_search import _typed_reference_steps
from phase165_r52_r9_shared_math import shared_expansion_provider
from phase171_r2j_r4_r7_nonzero_nu_order.source import FiniteElementOrder
from phase179_r16_cited_short_exact_nonzero_isolated.tests.test_rule import case, public
from phase179_r20_finite_cyclic_image_order_isolated.tests.test_rule import actual
from phase179_r21_element_order_transfer_isolated.rule import (
    RULE_NAME, cited_element_order_transfer_rule, element_order_transfer,
    expand_cited_element_order_transfer, image_order_from_equality,
    verified_element_order_transfer,
)
from proof import ProofRule, ProofStep, apply_inference_match, find_inference_matches_for_rule


@pytest.fixture
def transfer(actual):
    active, target, seq, eq, image, _, _, image_step = actual
    goal = FiniteElementOrder(image.group, eq.conclusion.lhs, image.order)
    option, = expand_cited_element_order_transfer(goal, bridge=active, proof_target=target)
    assert option.rule.name == RULE_NAME and option.subgoals == (eq.conclusion, image)
    parents = (eq, image_step)
    match, = find_inference_matches_for_rule(option.rule, parents)
    step = apply_inference_match(match)
    return active, target, seq, eq, image, goal, option, parents, step


def test_real_transfer_ancestry(transfer):
    active, target, seq, eq, image, goal, option, parents, step = transfer
    assert type(eq.conclusion.rhs) is Suspension
    assert image.element == MapApplication(EHP_E_MAP, eq.conclusion.rhs.expression)
    assert eq.inference_rule.literature_reference.locator == 'Lemma 5.14'
    assert step.rule is ProofRule.INFERENCE and step.conclusion == goal and step.premises == parents
    assert verified_element_order_transfer(step, bridge=active, proof_target=target)
    assert image_order_from_equality(goal, eq.conclusion) == image
    assert element_order_transfer(eq.conclusion, image) == goal
    assert goal.order == (2 if goal.group.sphere_dimension == 6 else 4)
    for claim in (goal, image, target):
        assert not _typed_reference_steps(active, claim)
    normalized = replace(eq.conclusion, rhs=image.element)
    assert not _typed_reference_steps(active, normalized)
    print('PHASE179_R21_DOUBLE_ORDER_N'+str(goal.group.sphere_dimension)+'='+str(goal.order))


def test_geometry_order_and_literal_identity(transfer):
    active, target, seq, eq, image, goal, option, parents, step = transfer
    for coefficient in (1, 3, -2, True, 2.0):
        lhs = replace(eq.conclusion.lhs, coefficient=coefficient)
        assert element_order_transfer(replace(eq.conclusion, lhs=lhs), image) is None
    for order in (0, 1, -2, True, 2.0):
        assert element_order_transfer(eq.conclusion, replace(image, order=order)) is None
    for order in (2, 4, 8, 16):
        assert element_order_transfer(eq.conclusion, replace(image, order=order)) == replace(goal, order=order)
    for bad in (replace(image, element=replace(image.element, map=EHP_H_MAP)),
                replace(image, group=seq.conclusion.source_group),
                replace(image, element=replace(image.element, expression=eq.conclusion.lhs.expression))):
        assert element_order_transfer(eq.conclusion, bad) is None
    assert element_order_transfer(replace(eq.conclusion, rhs=image.element), image) is None
    for bad in (replace(goal, order=goal.order*2), replace(goal, order=True),
                replace(goal, group=seq.conclusion.source_group),
                replace(goal, element=eq.conclusion.lhs.expression),
                replace(goal, element=replace(goal.element, coefficient=3)),
                replace(goal, element=replace(goal.element, expression=image.element.expression))):
        assert not expand_cited_element_order_transfer(bad, bridge=active, proof_target=target)
    assert not expand_cited_element_order_transfer(goal, bridge=active, proof_target=None)
    assert not expand_cited_element_order_transfer(target, bridge=active, proof_target=target)
    with pytest.raises(ValueError):
        cited_element_order_transfer_rule(replace(goal, order=goal.order*2), eq.conclusion, image,
                                          bridge=active, proof_target=target)


def test_missing_duplicate_citation_and_prior_order(transfer):
    active, target, seq, eq, image, goal, option, parents, step = transfer
    for leaf in (eq, seq):
        link, = [l for l in active.proof_links if l.step == leaf]
        for modified in (replace(active, proof_links=tuple(l for l in active.proof_links if l != link)),
                         replace(active, proof_links=active.proof_links+(link,))):
            assert not expand_cited_element_order_transfer(goal, bridge=modified, proof_target=target)
            rule = cited_element_order_transfer_rule(goal, eq.conclusion, image,
                                                      bridge=modified, proof_target=target)
            assert not find_inference_matches_for_rule(rule, parents)
            assert not verified_element_order_transfer(step, bridge=modified, proof_target=target)
    prior = parents[1].premises[0]
    assert not expand_cited_element_order_transfer(goal, bridge=active, proof_target=prior.conclusion)
    assert not verified_element_order_transfer(step, bridge=active, proof_target=prior.conclusion)


def test_forged_steps_and_missing_premises(transfer):
    active, target, seq, eq, image, goal, option, parents, step = transfer
    leaf, image_step = parents
    prior, injection = image_step.premises
    for bad in (ProofStep(leaf.conclusion, (), ProofRule.GIVEN),
                replace(leaf, note='forged'), replace(leaf, rule=ProofRule.INFERENCE)):
        assert not find_inference_matches_for_rule(option.rule, (bad, image_step))
        assert not verified_element_order_transfer(replace(step, premises=(bad, image_step)),
                                                   bridge=active, proof_target=target)
    wrong_injection = replace(injection, conclusion=replace(injection.conclusion,
        map=TodaSuspensionMap(prior.conclusion.lhs, TodaPrimaryGroup(20, 10))))
    for bad in (ProofStep(image, (), ProofRule.INFERENCE),
                replace(image_step, note='forged'), replace(image_step, rule=ProofRule.GIVEN),
                replace(image_step, premises=()), replace(image_step, premises=(prior, leaf)),
                replace(image_step, premises=(replace(prior, note='forged'), injection)),
                replace(image_step, premises=(prior, replace(injection, premises=(leaf,)))),
                replace(image_step, premises=(prior, wrong_injection)),
                replace(image_step, inference_rule=replace(image_step.inference_rule, description='forged')),
                replace(image_step, conclusion=replace(image, order=image.order*2))):
        assert not find_inference_matches_for_rule(option.rule, (leaf, bad))
        assert not verified_element_order_transfer(replace(step, premises=(leaf, bad)),
                                                   bridge=active, proof_target=target)
    for missing in ((), (leaf,), (image_step,)):
        assert not find_inference_matches_for_rule(option.rule, missing)
        assert not verified_element_order_transfer(replace(step, premises=missing),
                                                   bridge=active, proof_target=target)
    assert not verified_element_order_transfer(replace(step, rule=ProofRule.GIVEN),
                                               bridge=active, proof_target=target)


def test_public_provider_remains_unconnected(transfer):
    active, target, seq, eq, image, goal, option, parents, step = transfer
    provider = shared_expansion_provider(active, proof_target=target)
    for claim in (goal, image, target):
        assert not any(o.rule.name == RULE_NAME for o in provider(claim))

```

