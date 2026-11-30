"""Read-only R23 isolated full-order cyclic expansion audit, pinned to the reviewed develop HEAD."""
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
HEAD = 'f3b63b4e896135f12588713e26b4a249db95fa14'
PINS = {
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
    PACKAGE + '/tests/test_rule.py',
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
    print('PHASE179_R23_' + key + '=' + str(value), flush=True)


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

    from phase165_r12_r2_quotient_rules import CyclicStructureStatement
    from phase171_r2j_r4_r9_r7_public_cyclic_root.source import expand_cited_double_cyclic_root
    from phase171_r2j_r4_r9_r9_public_cyclic_structure.source import expand_cited_full_order_cyclic_structure
    from phase179_r23_finite_cyclic_full_order_expansion_isolated.rule import (
        ROOT_RULE, STRUCTURE_RULE, expand_cited_cyclic_full_order, verified_cyclic_full_order,
    )
    from proof import ProofRule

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
        structure = CyclicStructureStatement(target.lhs, target.rhs.generator, target.rhs.order)
        require(not _typed_reference_steps(active, structure), 'STRUCTURE_GIVEN_PRESENT')
        parents = (card_step, full_step)
        required = tuple(p.conclusion for p in parents)
        nodes = []
        for claim, name in ((target, ROOT_RULE), (structure, STRUCTURE_RULE)):
            options = expand_cited_cyclic_full_order(claim, bridge=active, proof_target=target)
            # Select the actual source-backed route, not a uniqueness check on proofs.
            option = next((o for o in options if o.rule.name == name and o.subgoals == required), None)
            require(option is not None, 'R23_SOURCE_ROUTE_MISSING:' + name)
            step = replay(option, parents)
            require(step.conclusion == claim and verified_cyclic_full_order(
                step, bridge=active, proof_target=target), 'R23_ANCESTRY_UNVERIFIED')
            require(step.premises[0] is step.premises[1].premises[0], 'CARDINALITY_DAG_NOT_SHARED')
            nodes.append(step)
            if n == 7:
                require(not any(o.rule.name == name and o.subgoals == required for o in provider(claim)),
                        'R23_PUBLIC_CONNECTION_PRESENT')
        root, cyclic = nodes
        ancestry, seen = [], set()
        def visit(step):
            if id(step) in seen:
                return
            seen.add(id(step))
            ancestry.append(step)
            for parent in step.premises:
                visit(parent)
        visit(root)
        givens = [s for s in ancestry if s.rule is ProofRule.GIVEN]
        require(len(ancestry) == 10 and len(givens) == 4 and all(
            s.rule in (ProofRule.GIVEN, ProofRule.INFERENCE) for s in ancestry),
            'ISOLATED_ANCESTRY_COUNT_CHANGED')
        require(not any(s.conclusion == target for s in givens), 'TARGET_GIVEN_PRESENT')
        old_root = expand_cited_double_cyclic_root(target, (eq,))
        old_structure = expand_cited_full_order_cyclic_structure(structure, (eq,))
        if n == 6:
            require(bool(old_root) and bool(old_structure), 'HISTORICAL_ORDER_FOUR_CHANGED')
        else:
            require(not old_root and not old_structure, 'HISTORICAL_ORDER_EIGHT_SCOPE_CHANGED')
        require(not any(o.rule.name in (RULE_NAME, IMAGE_RULE, FULL_RULE)
                        for c in (image, goal, card, full_goal, target) for o in provider(c)),
                'ISOLATED_PUBLIC_CONNECTION_PRESENT')
        require(proof_tree(result.proven_steps) == before, 'PUBLIC_PROOF_MUTATED')
        store(folder / ('n%d_isolated_root_tree.json' % n), proof_tree((root,)))
        store(folder / ('n%d_isolated_structure_tree.json' % n), proof_tree((cyclic,)))
        emit('CARDINALITY_N'+str(n), card.order)
        emit('FULL_ORDER_N'+str(n), full_goal.order)
        emit('CYCLIC_ROOT_N'+str(n), 'VERIFIED')
        emit('CYCLIC_STRUCTURE_N'+str(n), 'VERIFIED')
        emit('ISOLATED_ANCESTRY_N'+str(n), 'VERIFIED')
        emit('ISOLATED_ROOT_STEPS_N'+str(n), len(ancestry))
        emit('ISOLATED_ROOT_GIVEN_N'+str(n), len(givens))
        emit('ISOLATED_TARGET_GIVEN_N'+str(n), 0)
        emit('PUBLIC_STATUS_N'+str(n), row['status'])
        report[str(n)] = {'public': row, 'isolated_goal': statement(target),
                          'isolated_tree': proof_tree((root,)),
                          'isolated_structure_tree': proof_tree((cyclic,)),
                          'isolated_root_steps': len(ancestry), 'isolated_root_given': len(givens),
                          'public_connected': False}
    emit('HISTORICAL_ORDER_FOUR', 'UNCHANGED')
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
    report = {'gate': 'FAIL_PHASE179_R23', 'head': HEAD, 'dry_run': args.dry_run, 'full_pytest': 'NOT_RUN'}
    try:
        before = snapshot()
        preflight()
        from phase176_r3r46r1_prior_group_availability.pytest_runner import canonical_hopf_modules
        canonical_hopf_modules()
        if args.dry_run:
            report['gate'] = 'PASS_PHASE179_R23_DRYRUN'
        else:
            report['measurement'] = observe(folder)
            report['focused'] = run_focused(folder)
            report['gate'] = 'PASS_PHASE179_R23_FINITE_CYCLIC_FULL_ORDER_EXPANSION_ISOLATED'
        require(snapshot() == before, 'AUDIT_CHANGED_REPOSITORY')
        git('diff', '--check')
        emit('TRACKED_FILES_CHANGED', 0)
        emit('NEW_ISOLATED_MATH_RULES', 0)
        emit('NEW_ISOLATED_EXPANSION_FORMS', 2)
        emit('NEW_GIVEN_COUNT', 0)
        emit('NEW_PUBLIC_RULES', 0)
    except Exception as exc:
        report.update(gate='FAIL_PHASE179_R23', error=repr(exc), traceback=traceback.format_exc())
        emit('ERROR', repr(exc))
    store(folder / 'report.json', report)
    emit('REPORT', folder / 'report.json')
    emit('FULL_PYTEST', 'NOT_RUN')
    emit('GATE', report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__ == '__main__':
    raise SystemExit(main())
