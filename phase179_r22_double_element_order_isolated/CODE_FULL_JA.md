# Phase 179 R22 — 全コード

変更対象は新規パッケージ `phase179_r22_double_element_order_isolated/` のみ。既存ファイルの置換はない。以下は追加する全ソース、監査、実行スクリプト、README、限定テストの全文。`__init__.py` は空ファイル。本文書自身は一覧に含めない。

## 数学的根拠

$|G|=2m$、$\operatorname{ord}(2x)=m$、$m$ が正の偶数ならば、$d=\operatorname{ord}(x)$ に対して $m=d/\gcd(d,2)$。従って $d=2m$。R22 では有限群の位数も独立した前提として検証する。出典の追加、公開探索への接続、巡回群構造の決定は行わない。

## `__init__.py`

````python

````

## `rule.py`

````python
"""Isolated exact order of an element from the order of its double."""
from dataclasses import replace

from expression import Multiple
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r3_recursive_search import GoalExpansion
from phase169_r10e4_ordered_db_prior.db_prior import admitted_prior_group_step, group_coordinates
from phase169_r10e5_composite_generator_image.rule import _endpoints
from phase171_r2j_r4_r6_middle_cardinality.source import FiniteGroupCardinality
from phase171_r2j_r4_r7_nonzero_nu_order.source import FiniteElementOrder
from phase179_r14_cited_short_exact_cardinality_isolated.rule import (
    RULE_NAME as CARD_RULE, cited_short_exact_cardinality_rule, conditional_inputs,
    expand_cited_short_exact_cardinality,
)
from phase179_r16_cited_short_exact_nonzero_isolated.rule import unique_cited, verified_presentation
from phase179_r20_finite_cyclic_image_order_isolated.rule import concrete_group
from phase179_r21_element_order_transfer_isolated.rule import (
    expand_cited_element_order_transfer, verified_element_order_transfer,
)
from proof import InferenceRule, PremisePattern, ProofRule, ProofStep

RULE_NAME = 'verified finite cardinality and exact even double order imply full element order'


def full_order_from_double(cardinality, double_order):
    """Conditional theorem: ord(2x)=m even forces ord(x)=2m; require |G|=2m."""
    if (type(cardinality) is not FiniteGroupCardinality
            or type(double_order) is not FiniteElementOrder
            or not concrete_group(cardinality.group) or not concrete_group(double_order.group)
            or cardinality.group != double_order.group
            or type(cardinality.order) is not int or type(double_order.order) is not int
            or double_order.order < 2 or double_order.order % 2 != 0
            or cardinality.order != 2 * double_order.order
            or type(double_order.element) is not Multiple
            or type(double_order.element.coefficient) is not int
            or double_order.element.coefficient != 2):
        return None
    group = cardinality.group
    element = double_order.element.expression
    if _endpoints(element) != (group.group_dimension, group.sphere_dimension):
        return None
    return FiniteElementOrder(group, element, cardinality.order)


def full_order_obligations(goal):
    """Backward typed obligations, not evidence."""
    if (type(goal) is not FiniteElementOrder or not concrete_group(goal.group)
            or type(goal.order) is not int or goal.order < 4 or goal.order % 4 != 0):
        return None
    card = FiniteGroupCardinality(goal.group, goal.order)
    double = FiniteElementOrder(goal.group, Multiple(2, goal.element), goal.order // 2)
    return (card, double) if full_order_from_double(card, double) == goal else None


def verified_cardinality(step, *, bridge, proof_target):
    """Recheck the R14/R15 theorem, its literal sequence and both end-group leaves."""
    if (not isinstance(bridge, RegistryBridgeResult) or group_coordinates(proof_target) is None
            or not isinstance(step, ProofStep) or step.rule is not ProofRule.INFERENCE
            or step.inference_rule is None or step.inference_rule.name != CARD_RULE
            or step.note is not None or step.foundational_reference is not None
            or type(step.conclusion) is not FiniteGroupCardinality or len(step.premises) != 3
            or not all(isinstance(p, ProofStep) for p in step.premises)):
        return False
    left, sequence, right = step.premises
    claims = tuple(p.conclusion for p in step.premises)
    if (conditional_inputs(step.conclusion, *claims) is None
            or unique_cited(bridge, sequence.conclusion) != sequence
            or not all(verified_presentation(p, bridge=bridge, proof_target=proof_target)
                       for p in (left, right))):
        return False
    canonical = cited_short_exact_cardinality_rule(step.conclusion, *claims,
                                                    bridge=bridge, proof_target=proof_target)
    return (replace(step.inference_rule, match_guard=None) == replace(canonical, match_guard=None)
            and canonical.match_guard(step.premises, ()))


def cited_double_element_order_rule(goal, cardinality, double_order, *, bridge, proof_target):
    if (not isinstance(bridge, RegistryBridgeResult) or group_coordinates(proof_target) is None
            or full_order_obligations(goal) != (cardinality, double_order)
            or full_order_from_double(cardinality, double_order) != goal):
        raise ValueError('invalid double element order context')

    def guard(premises, bindings):
        return (len(premises) == 2 and all(isinstance(p, ProofStep) for p in premises)
                and tuple(p.conclusion for p in premises) == (cardinality, double_order)
                and verified_cardinality(premises[0], bridge=bridge, proof_target=proof_target)
                and verified_element_order_transfer(premises[1], bridge=bridge, proof_target=proof_target)
                and full_order_from_double(premises[0].conclusion, premises[1].conclusion) == goal)

    return InferenceRule(
        name=RULE_NAME,
        description='In a finite group of order 2m, an element whose double has exact even order m has order 2m.',
        premise_patterns=(PremisePattern(statement_type=FiniteGroupCardinality,
                                         statement_pattern=cardinality, proof_rule=ProofRule.INFERENCE),
                          PremisePattern(statement_type=FiniteElementOrder,
                                         statement_pattern=double_order, proof_rule=ProofRule.INFERENCE)),
        conclusion_pattern=goal, match_guard=guard,
    )


def verified_double_element_order(step, *, bridge, proof_target):
    """Verify actual premises independently of any caller-supplied match guard."""
    if (not isinstance(bridge, RegistryBridgeResult) or group_coordinates(proof_target) is None
            or not isinstance(step, ProofStep) or step.rule is not ProofRule.INFERENCE
            or step.inference_rule is None or step.inference_rule.name != RULE_NAME
            or step.note is not None or step.foundational_reference is not None
            or len(step.premises) != 2 or not all(isinstance(p, ProofStep) for p in step.premises)):
        return False
    card, double = (p.conclusion for p in step.premises)
    if (full_order_obligations(step.conclusion) != (card, double)
            or full_order_from_double(card, double) != step.conclusion):
        return False
    canonical = cited_double_element_order_rule(step.conclusion, card, double,
                                                bridge=bridge, proof_target=proof_target)
    return (replace(step.inference_rule, match_guard=None) == replace(canonical, match_guard=None)
            and canonical.match_guard(step.premises, ()))


def _eligible_cardinality_option(option, *, bridge, proof_target):
    """An isolated route requires actual admissible endpoint leaves, not labels."""
    left, sequence, right = option.subgoals
    if unique_cited(bridge, sequence) is None:
        return False
    for claim, group in ((left, sequence.source_group), (right, sequence.target_group)):
        cited = unique_cited(bridge, claim)
        prior = admitted_prior_group_step(group, bridge=bridge, proof_target=proof_target)
        if not any(p is not None and p.conclusion == claim
                   and verified_presentation(p, bridge=bridge, proof_target=proof_target)
                   for p in (cited, prior)):
            return False
    return True


def expand_cited_double_element_order(goal, *, bridge, proof_target):
    """Propose only source-grounded isolated obligations. No public wiring."""
    required = full_order_obligations(goal)
    if (required is None or not isinstance(bridge, RegistryBridgeResult)
            or group_coordinates(proof_target) is None):
        return ()
    card, double = required
    if not any(_eligible_cardinality_option(o, bridge=bridge, proof_target=proof_target)
               for o in expand_cited_short_exact_cardinality(card, bridge=bridge, proof_target=proof_target)):
        return ()
    if not expand_cited_element_order_transfer(double, bridge=bridge, proof_target=proof_target):
        return ()
    return (GoalExpansion(cited_double_element_order_rule(goal, card, double,
                           bridge=bridge, proof_target=proof_target), required),)

````

## `audit.py`

````python
"""Read-only R22 isolated double element order audit, pinned to the reviewed develop HEAD."""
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
HEAD = '11ac102290576488ffbb631c188b031cfcbdfd3c'
PINS = {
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
    PACKAGE + '/tests/test_rule.py',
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
    print('PHASE179_R22_' + key + '=' + str(value), flush=True)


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

    from phase171_r2j_r4_r6_middle_cardinality.source import FiniteGroupCardinality
    from phase179_r14_cited_short_exact_cardinality_isolated.rule import RULE_NAME as CARD_RULE
    from phase179_r22_double_element_order_isolated.rule import (
        RULE_NAME as FULL_RULE, expand_cited_double_element_order, verified_cardinality,
        verified_double_element_order,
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
        right = admitted_prior_group_step(seq.target_group, proof_target=target, bridge=active)
        require(right is not None and verified_db_step(right, proof_target=target, bridge=active),
                'RIGHT_PRIOR_NOT_VERIFIED')
        card = FiniteGroupCardinality(seq.middle_group, 2*goal.order)
        card_options = tuple(o for o in provider(card) if o.rule.name == CARD_RULE
                             and o.subgoals == (prior.conclusion, seq, right.conclusion))
        require(len(card_options) == 1, 'R15_CARDINALITY_NOT_UNIQUE')
        card_step = replay(card_options[0], (prior, leaf, right))
        require(verified_cardinality(card_step, bridge=active, proof_target=target),
                'R15_CARDINALITY_ANCESTRY_UNVERIFIED')
        full_goal = FiniteElementOrder(seq.middle_group, eq.lhs.expression, card.order)
        require(full_goal.order == (4 if n == 6 else 8), 'FULL_ORDER_CHANGED')
        require(all(not _typed_reference_steps(active, c) for c in (card, full_goal)),
                'DIRECT_GIVEN_PRESENT')
        full_options = expand_cited_double_element_order(full_goal, bridge=active, proof_target=target)
        require(len(full_options) == 1 and full_options[0].rule.name == FULL_RULE, 'R22_RULE_NOT_UNIQUE')
        full_step = replay(full_options[0], (card_step, derived))
        require(full_step.conclusion == full_goal and verified_double_element_order(
            full_step, bridge=active, proof_target=target), 'R22_ANCESTRY_UNVERIFIED')
        require(not any(o.rule.name in (RULE_NAME, IMAGE_RULE, FULL_RULE)
                        for c in (image, goal, card, full_goal, target) for o in provider(c)),
                'ISOLATED_PUBLIC_CONNECTION_PRESENT')
        require(proof_tree(result.proven_steps) == before, 'PUBLIC_PROOF_MUTATED')
        store(folder / ('n%d_isolated_full_order_tree.json' % n), proof_tree((full_step,)))
        emit('CARDINALITY_N'+str(n), card.order)
        emit('DOUBLE_ORDER_N'+str(n), goal.order)
        emit('FULL_ORDER_N'+str(n), full_goal.order)
        emit('ISOLATED_ANCESTRY_N'+str(n), 'VERIFIED')
        emit('PUBLIC_STATUS_N'+str(n), row['status'])
        report[str(n)] = {'public': row, 'isolated_goal': statement(full_goal),
                          'isolated_tree': proof_tree((full_step,)), 'public_connected': False}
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
    report = {'gate': 'FAIL_PHASE179_R22', 'head': HEAD, 'dry_run': args.dry_run, 'full_pytest': 'NOT_RUN'}
    try:
        before = snapshot()
        preflight()
        from phase176_r3r46r1_prior_group_availability.pytest_runner import canonical_hopf_modules
        canonical_hopf_modules()
        if args.dry_run:
            report['gate'] = 'PASS_PHASE179_R22_DRYRUN'
        else:
            report['measurement'] = observe(folder)
            report['focused'] = run_focused(folder)
            report['gate'] = 'PASS_PHASE179_R22_DOUBLE_ELEMENT_ORDER_ISOLATED'
        require(snapshot() == before, 'AUDIT_CHANGED_REPOSITORY')
        git('diff', '--check')
        emit('TRACKED_FILES_CHANGED', 0)
        emit('NEW_ISOLATED_MATH_RULES', 1)
        emit('NEW_GIVEN_COUNT', 0)
        emit('NEW_PUBLIC_RULES', 0)
    except Exception as exc:
        report.update(gate='FAIL_PHASE179_R22', error=repr(exc), traceback=traceback.format_exc())
        emit('ERROR', repr(exc))
    store(folder / 'report.json', report)
    emit('REPORT', folder / 'report.json')
    emit('FULL_PYTEST', 'NOT_RUN')
    emit('GATE', report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__ == '__main__':
    raise SystemExit(main())

````

## `run.ps1`

````powershell
param([switch]$DryRun)
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path -Parent $PSScriptRoot)
try {
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $env:PYTHONUTF8 = '1'
    $env:PYTHONIOENCODING = 'utf-8'
    $arguments = @('-B', '-m', 'phase179_r22_double_element_order_isolated.audit')
    if ($DryRun) { $arguments += '--dry-run' }
    & python @arguments
    exit $LASTEXITCODE
} finally {
    Pop-Location
}

````

## `README.md`

````markdown
# Phase 179 R22 — Double Element Order Isolated

This isolated package adds one source-bound inference for a finite Toda group: if $|G|=2m$ and $\operatorname{ord}(2x)=m$ for a positive even integer $m$, then $\operatorname{ord}(x)=2m$. Indeed, for $d=\operatorname{ord}(x)$, the equality $m=d/\gcd(d,2)$ forces $d$ to be even and hence $d=2m$.

The conditional constructor checks exact integer values, the coefficient two, the group and element endpoints. The proof adapter independently rechecks the R14/R15 cardinality proof, including the uniquely linked sequence and the admitted endpoint group leaves, and the R21 order-transfer proof (which reuses R20 and R16). No group presentation, new source assertion, public provider connection or renderer change is introduced. The adapter intentionally uses the existing source-bound route, rather than admitting arbitrary inferred endpoint group statements.

The audit is pinned to develop HEAD `11ac102290576488ffbb631c188b031cfcbdfd3c`. From the repository root, run:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\phase179_r22_double_element_order_isolated\run.ps1 -DryRun
powershell -NoProfile -ExecutionPolicy Bypass -File .\phase179_r22_double_element_order_isolated\run.ps1
```

The full audit replays real proof steps for n=6 and n=7, checks public search regression, runs focused pytest only, and writes a JSON report and proof trees outside the repository. Success requires `PASS_PHASE179_R22_DOUBLE_ELEMENT_ORDER_ISOLATED`. Full pytest is reserved for Phase closeout. R23 will address cyclic structure expansion; R24 will address public connection.

````

## `tests/test_rule.py`

````python
"""Real source-backed R15 and R21 ancestry, and negative admission checks."""
from dataclasses import replace

import pytest

from expression import Multiple
from phase165_r3_recursive_search import _typed_reference_steps
from phase165_r52_r9_shared_math import shared_expansion_provider
from phase169_r10e4_ordered_db_prior.db_prior import admitted_prior_group_step
from phase171_r2j_r4_r6_middle_cardinality.source import FiniteGroupCardinality
from phase171_r2j_r4_r7_nonzero_nu_order.source import FiniteElementOrder
from phase179_r14_cited_short_exact_cardinality_isolated.rule import RULE_NAME as CARD_RULE
from phase179_r16_cited_short_exact_nonzero_isolated.tests.test_rule import case, public
from phase179_r20_finite_cyclic_image_order_isolated.tests.test_rule import actual
from phase179_r21_element_order_transfer_isolated.tests.test_rule import transfer
from phase179_r22_double_element_order_isolated.rule import (
    RULE_NAME, cited_double_element_order_rule, expand_cited_double_element_order,
    full_order_from_double, full_order_obligations, verified_cardinality,
    verified_double_element_order,
)
from proof import ProofRule, ProofStep, apply_inference_match, find_inference_matches_for_rule


@pytest.fixture
def full(transfer):
    active, target, seq, eq, image, double, _, _, double_step = transfer
    prior = double_step.premises[1].premises[0]
    right = admitted_prior_group_step(seq.conclusion.target_group,
                                     bridge=active, proof_target=target)
    assert right is not None
    card = FiniteGroupCardinality(double.group, double.order * 2)
    provider = shared_expansion_provider(active, proof_target=target)
    card_option, = [o for o in provider(card) if o.rule.name == CARD_RULE
                    and o.subgoals == (prior.conclusion, seq.conclusion, right.conclusion)]
    match, = find_inference_matches_for_rule(card_option.rule, (prior, seq, right))
    card_step = apply_inference_match(match)
    goal = FiniteElementOrder(double.group, double.element.expression, card.order)
    option, = expand_cited_double_element_order(goal, bridge=active, proof_target=target)
    assert option.rule.name == RULE_NAME and option.subgoals == (card, double)
    parents = (card_step, double_step)
    match, = find_inference_matches_for_rule(option.rule, parents)
    step = apply_inference_match(match)
    return active, target, seq, eq, goal, option, parents, step


def test_real_full_order_ancestry(full):
    active, target, seq, eq, goal, option, parents, step = full
    card, double = parents
    assert step.rule is ProofRule.INFERENCE and step.conclusion == goal and step.premises == parents
    assert goal.order == (4 if goal.group.sphere_dimension == 6 else 8)
    assert card.premises[1] == seq and double.premises[0] == eq
    assert card.premises[0] == double.premises[1].premises[0]
    assert card.premises[1] == double.premises[1].premises[1].premises[0]
    assert verified_cardinality(card, bridge=active, proof_target=target)
    assert verified_double_element_order(step, bridge=active, proof_target=target)
    assert full_order_from_double(card.conclusion, double.conclusion) == goal
    assert full_order_obligations(goal) == option.subgoals
    for claim in (goal, card.conclusion, double.conclusion, target):
        assert not _typed_reference_steps(active, claim)
    print('PHASE179_R22_FULL_ORDER_N'+str(goal.group.sphere_dimension)+'='+str(goal.order))


def test_conditional_generality_and_invalid_types(full):
    active, target, seq, eq, goal, option, parents, step = full
    card, double = option.subgoals
    # These are conditional arithmetic checks, not new proof evidence.
    for m in (2, 4, 6, 8, 16):
        expected = replace(goal, order=2*m)
        c, d = replace(card, order=2*m), replace(double, order=m)
        assert full_order_from_double(c, d) == expected
        assert full_order_obligations(expected) == (c, d)
    for m in (0, 1, 3, 5, -2, True, 2.0):
        assert full_order_from_double(replace(card, order=2*m), replace(double, order=m)) is None
    for coefficient in (1, 3, -2, True, 2.0):
        assert full_order_from_double(card, replace(double, element=replace(double.element,
                                      coefficient=coefficient))) is None
    for bad in (replace(card, order=card.order+4), replace(card, order=float(card.order)),
                replace(card, group=seq.conclusion.source_group)):
        assert full_order_from_double(bad, double) is None
    assert full_order_from_double(card, replace(double, element=goal.element)) is None
    assert full_order_from_double(card, replace(double, element=Multiple(2,
                                    eq.conclusion.rhs.expression))) is None
    for bad in (replace(goal, order=goal.order*2), replace(goal, order=6),
                replace(goal, order=True), replace(goal, order=float(goal.order)),
                replace(goal, group=seq.conclusion.source_group),
                replace(goal, element=eq.conclusion.rhs.expression)):
        assert not expand_cited_double_element_order(bad, bridge=active, proof_target=target)
    assert not expand_cited_double_element_order(goal, bridge=active, proof_target=None)
    assert not expand_cited_double_element_order(target, bridge=active, proof_target=target)
    with pytest.raises(ValueError):
        cited_double_element_order_rule(goal, card, replace(double, order=double.order*2),
                                         bridge=active, proof_target=target)


def test_missing_duplicate_citations_and_prior_order(full):
    active, target, seq, eq, goal, option, parents, step = full
    for leaf in (seq, eq):
        link, = [l for l in active.proof_links if l.step == leaf]
        for modified in (replace(active, proof_links=tuple(l for l in active.proof_links if l != link)),
                         replace(active, proof_links=active.proof_links+(link,))):
            assert not expand_cited_double_element_order(goal, bridge=modified, proof_target=target)
            rule = cited_double_element_order_rule(goal, *option.subgoals,
                                                   bridge=modified, proof_target=target)
            assert not find_inference_matches_for_rule(rule, parents)
            assert not verified_double_element_order(step, bridge=modified, proof_target=target)
    for prior in (parents[0].premises[0], parents[0].premises[2]):
        assert not expand_cited_double_element_order(goal, bridge=active, proof_target=prior.conclusion)
        assert not verified_double_element_order(step, bridge=active, proof_target=prior.conclusion)


def test_forged_cardinality_and_end_groups(full):
    active, target, seq, eq, goal, option, parents, step = full
    card, double = parents
    a, leaf, c = card.premises
    forged_steps = [ProofStep(card.conclusion, (), ProofRule.INFERENCE),
                    replace(card, rule=ProofRule.GIVEN), replace(card, note='forged'),
                    replace(card, premises=()), replace(card, premises=(c, leaf, a)),
                    replace(card, inference_rule=replace(card.inference_rule, description='forged')),
                    replace(card, conclusion=replace(card.conclusion, order=card.conclusion.order*2))]
    for i, parent in enumerate(card.premises):
        for bad in (ProofStep(parent.conclusion, (), ProofRule.GIVEN),
                    replace(parent, note='forged'),
                    ProofStep(parent.conclusion, (leaf,), ProofRule.INFERENCE,
                              inference_rule=card.inference_rule)):
            forged_steps.append(replace(card, premises=card.premises[:i]+(bad,)+card.premises[i+1:]))
    for bad in forged_steps:
        assert not verified_cardinality(bad, bridge=active, proof_target=target)
        assert not find_inference_matches_for_rule(option.rule, (bad, double))
        assert not verified_double_element_order(replace(step, premises=(bad, double)),
                                                 bridge=active, proof_target=target)


def test_forged_double_and_missing_premises(full):
    active, target, seq, eq, goal, option, parents, step = full
    card, double = parents
    for bad in (ProofStep(double.conclusion, (), ProofRule.INFERENCE),
                replace(double, note='forged'), replace(double, rule=ProofRule.GIVEN),
                replace(double, premises=()), replace(double, premises=(seq, double.premises[1])),
                replace(double, inference_rule=replace(double.inference_rule, description='forged')),
                replace(double, conclusion=replace(double.conclusion, order=double.conclusion.order*2))):
        assert not find_inference_matches_for_rule(option.rule, (card, bad))
        assert not verified_double_element_order(replace(step, premises=(card, bad)),
                                                 bridge=active, proof_target=target)
    for missing in ((), (card,), (double,)):
        assert not find_inference_matches_for_rule(option.rule, missing)
        assert not verified_double_element_order(replace(step, premises=missing),
                                                 bridge=active, proof_target=target)
    assert not verified_double_element_order(replace(step, rule=ProofRule.GIVEN),
                                             bridge=active, proof_target=target)
    assert not verified_double_element_order(replace(step, inference_rule=replace(
        step.inference_rule, description='forged')), bridge=active, proof_target=target)


def test_public_provider_remains_unconnected(full):
    active, target, seq, eq, goal, option, parents, step = full
    provider = shared_expansion_provider(active, proof_target=target)
    for claim in (goal, target, *option.subgoals):
        assert not any(o.rule.name == RULE_NAME for o in provider(claim))

````

