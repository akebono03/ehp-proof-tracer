"""Audit actual public root ancestry; no proof, citation or rule insertion."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback
from unittest.mock import patch

from phase178_r1_k6_source_first_audit import audit as common
from phase179_r1_source_first_audit import audit as r1
from phase179_r6_zero_domain_image_public_connection.apply import (
    HEAD, ROOT, TARGET, preflight, write_preview,
)

PACKAGE = Path(__file__).resolve().parent.name
TESTS = (
    PACKAGE + '/tests/test_public_connection.py',
    'phase179_r5_zero_domain_image_isolated/tests/test_rule.py',
    'phase175_r4r14r6_surjective_zero_codomain/tests/test_rule.py',
    'phase176_r3r46r1_prior_group_availability/tests/test_prior_availability.py::test_discovery_matches_exact_existing_admission',
    'phase176_r3r46r1_prior_group_availability/tests/test_prior_availability.py::test_discovery_rejects_self_later_invalid_and_untyped_root',
    'phase176_r3r46r1_prior_group_availability/tests/test_prior_availability.py::test_zero_image_provider_uses_existing_r40_without_stable_source_gate',
)


def emit(key, value):
    print('PHASE179_R6_' + key + '=' + str(value), flush=True)


def observe():
    """Inspect the actual successful Web proof, not post-search candidate replay."""
    import phase165_r52_r9_shared_math as shared
    import phase165_r52_r2_search_adapter as adapter
    from homotopy_groups import TodaPrimaryGroup, TodaPrimaryGroupZeroStatement, TodaSuspensionMap
    from map_property_rules import ImageZeroStatement
    from phase165_r14_r6_generic_iso import MapSurjective
    from phase169_r10e4_ordered_db_prior.db_prior import verified_db_step
    from phase175_r4r14r6_surjective_zero_codomain.rule import RULE_NAME as ROOT_RULE
    from phase179_r4_zero_group_source_first_audit.audit import unique_steps
    from phase179_r5_zero_domain_image_isolated.rule import RULE_NAME
    from proof import ProofRule, find_inference_matches_for_rule

    captured = []

    def capture(real):
        def call(*args, **kwargs):
            result = real(*args, **kwargs)
            if (kwargs.get('n'), kwargs.get('k')) == (3, 7):
                captured.append((dict(kwargs), result))
            return result
        return call

    with patch.object(shared, 'search_registered_partial_proof', capture(shared.search_registered_partial_proof)), \
         patch.object(adapter, 'search_registered_partial_proof', capture(adapter.search_registered_partial_proof)):
        data = r1.observe(3, 7)
    require = common.require
    require(len(captured) == 1, 'ACTIVE_SEARCH_CONTEXT_MISSING_OR_AMBIGUOUS')
    active, result = captured[0]
    bridge = active['bridge']
    source, target = TodaPrimaryGroup(9, 2), TodaPrimaryGroup(10, 3)
    claim = TodaPrimaryGroupZeroStatement(target)
    zero = TodaPrimaryGroupZeroStatement(source)
    mapping = TodaSuspensionMap(source, target)
    image, surjective = ImageZeroStatement(mapping), MapSurjective(mapping)
    require(active['goal'] == claim and result.conclusion == claim, 'ROOT_NOT_PROVED')
    require(data['status'] == 'complete' and data['web_key'] == 'generic-complete-proof'
            and data['trust_verified'] is True and data['open_goal_count'] == 0
            and data['target_given_count'] == 0, 'PUBLIC_COMPLETION_GATE_FAILED')
    roots = tuple(s for s in result.proven_steps if s.conclusion == claim)
    require(len(roots) == 1 and roots[0].rule is ProofRule.INFERENCE, 'ROOT_NOT_INFERRED')
    root = roots[0]
    require(root.inference_rule is not None and root.inference_rule.name == ROOT_RULE,
            'EXPECTED_ZERO_CODOMAIN_RULE_NOT_USED')
    ancestors = unique_steps((root,))
    used = tuple(s for s in ancestors if s.conclusion == image and s.rule is ProofRule.INFERENCE
                 and s.inference_rule is not None and s.inference_rule.name == RULE_NAME)
    require(bool(used), 'R5_RULE_NOT_IN_ROOT_ANCESTRY')
    for step in used:
        require(len(step.premises) == 1 and step.premises[0].conclusion == zero
                and step.premises[0].rule is ProofRule.GIVEN
                and verified_db_step(step.premises[0], proof_target=claim, bridge=bridge),
                'R5_PRIOR_GIVEN_NOT_VERIFIED')
        require(bool(find_inference_matches_for_rule(step.inference_rule, step.premises)),
                'R5_ROOT_STEP_REPLAY_FAILED')
    require(any(s.conclusion == surjective and s.rule is ProofRule.INFERENCE for s in ancestors),
            'SUSPENSION_SURJECTIVITY_NOT_IN_ROOT_ANCESTRY')
    require(any(call['goal'] == common.statement(image)
                and any(o['rule'] == RULE_NAME for o in call['options'])
                for call in data['provider_calls']), 'R5_NOT_PROPOSED_IN_ACTUAL_SEARCH')
    data.update(root_ancestry=common.proof_tree((root,)),
                r5_rule_used_in_root_ancestry=True, r5_verified_prior=True,
                r5_root_step_count=len(used))
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    base = Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir()) / 'EHPProofTracerAudit' / PACKAGE
    base.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix='attempt_', dir=base))
    report = {'gate': 'FAIL_PHASE179_R6', 'dry_run': args.dry_run, 'head': HEAD,
              'new_rules': 0, 'new_given': 0, 'full_pytest': 'NOT_RUN'}
    raw, updated = None, None
    applied = False
    try:
        common.require(not os.environ.get('PYTEST_ADDOPTS', '').strip(), 'PYTEST_ADDOPTS_REQUIRES_REVIEW')
        raw, updated = preflight()
        emit('HEAD', HEAD)
        for path in (ROOT / PACKAGE).rglob('*.py'):
            compile(path.read_bytes(), str(path), 'exec')
        common.require(all((ROOT / p.split('::', 1)[0]).is_file() for p in TESTS), 'TEST_MISSING')
        write_preview(folder, updated)
        emit('FULL_PROVIDER_PREVIEW', folder / 'shared_expansion_provider.py')
        emit('FULL_MODULE_PREVIEW', folder / TARGET)
        before = common.snapshot()
        if args.dry_run:
            common.require(common.snapshot() == before, 'DRYRUN_CHANGED_WORKTREE')
            report['gate'] = 'PASS_PHASE179_R6_DRYRUN'
        else:
            (ROOT / TARGET).write_bytes(updated)
            applied = True
            after = common.snapshot()
            common.require(common.git_text('diff', '--name-only', 'HEAD') == TARGET, 'UNEXPECTED_TRACKED_CHANGE')
            common.git('diff', '--check')
            cmd = [sys.executable, '-B', '-m', 'pytest', '-q', '-s', '--import-mode=importlib',
                   '-p', 'no:cacheprovider', *TESTS]
            report['focused_command'] = cmd
            with (folder / 'focused_pytest.txt').open('w', encoding='utf-8') as log:
                proc = subprocess.run(cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, timeout=240)
            print((folder / 'focused_pytest.txt').read_text(encoding='utf-8', errors='replace'), flush=True)
            common.require(proc.returncode == 0, 'FOCUSED_PYTEST_FAILED')
            data = observe()
            report['public_proof'] = data
            for key in ('status', 'web_key', 'trust_verified', 'open_goal_count', 'target_given_count',
                        'proven_step_count', 'model_citation_count'):
                emit(key.upper(), data[key])
            emit('R5_RULE_USED_IN_ROOT_ANCESTRY', 'VERIFIED')
            emit('R5_PRIOR_GIVEN', 'VERIFIED')
            for line in data['rendered_lines']:
                emit('WEB_LINE', line)
            common.require(common.snapshot() == after, 'AUDIT_CHANGED_WORKTREE_OR_INDEX')
            common.git('diff', '--check')
            report['gate'] = 'PASS_PHASE179_R6_ZERO_DOMAIN_IMAGE_PUBLIC_CONNECTION'
    except Exception as exc:
        report.update(error=repr(exc), traceback=traceback.format_exc())
        emit('ERROR', repr(exc))
        if applied and (ROOT / TARGET).read_bytes() == updated:
            (ROOT / TARGET).write_bytes(raw)
            report['provider_rolled_back'] = True
            emit('PROVIDER_ROLLBACK', 'VERIFIED')
        elif applied:
            report['provider_rolled_back'] = False
            emit('PROVIDER_ROLLBACK', 'SKIPPED_UNEXPECTED_CONTENT')
    common.store(folder / 'report.json', report)
    emit('REPORT', folder / 'report.json')
    emit('NEW_RULES', 0)
    emit('NEW_GIVEN', 0)
    emit('FULL_PYTEST', 'NOT_RUN')
    emit('GATE', report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__ == '__main__':
    raise SystemExit(main())
