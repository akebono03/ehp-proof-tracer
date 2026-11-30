"""Read-only Phase 179 R7: inspect the actual finite cyclic kernel frontier."""
from __future__ import annotations

import argparse
import json
from math import gcd
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback
from unittest.mock import patch

from phase178_r1_k6_source_first_audit import audit as common
from phase179_r1_source_first_audit import audit as r1

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path(__file__).resolve().parent.name
HEAD = 'a3e7c399d6728a3ca2d6ab7ef14acbd72f74d7ca'
PINS = {
    'sources/toda/Toda_05_2.tex': '579661138928499ba04a51327f686d9b971b5314',
    'data/sphere.csv': 'b7e98a4469e0dcf2c5ea16691a7225951fd36395',
    'phase165_r52_r9_shared_math.py': '12da77deb35b850ac5b5c7d43ab5af52d1fad6dc',
    'phase165_r55_nk_only_goal.py': 'e436879f578148fe5c30f5a34974bea3425108b2',
    'phase179_r1_source_first_audit/audit.py': '8bc6a616e466803836623fd20b5a5a9f4b9ae201',
    'phase178_r1_k6_source_first_audit/audit.py': '4990d6ab37de46860a375d4d7a17207ed2daeb05',
    'phase169_r10e4_ordered_db_prior/db_prior.py': '2ff19f92e10608f210fdb5fd3718f9ef9c71d91d',
    'phase176_r3r48_cited_finite_delta_kernel/rule.py': '86cc4a468ffd4601337bbef589a37fa46b449263',
    'phase176_r3r48_cited_finite_delta_kernel/provider.py': '93c39c235ea1d1fd3b6b29e6440ea3027ab22b64',
    'phase176_r3r48_cited_finite_delta_kernel/tests/test_rule.py': '70a8369b3550f4d71db06088e5fe39756142f5bf',
    'phase174_r3_r7_r35_isolated_cyclic_delta_kernel/rule.py': 'fac88c852cd4c18e8d013e3dc12ab95ad57d7b03',
    'phase174_r3_r7_r32_lower_delta_kernel_audit/kernel_contract.py': 'c2357859b00ed0b446bac7a060a6d0c134fc7de5',
    'phase178_r16_toda513_isolated/source.py': '8253f312efdf7bf8d3ee0c18b4984193a0bf55e1',
    'phase178_r16_toda513_isolated/source_contract.py': '8e6aa8beac6bc3c5f490f64b262aaa83d33a829b',
    'phase178_r16r2_toda513_public/tests/test_public.py': '899921187c460276f3089bd3b2a80621a06139b3',
    'phase176_r3r43r1_finite_cyclic_subgroup_lift_isolated/rule.py': 'a2021644163c56cf20ff1899190f3f0330bd8275',
    'phase176_r3r44_public_subgroup_lift/provider.py': 'f1c73f7691045871382ec278bbcdc47d9aa99564',
    'phase176_r3r44_public_subgroup_lift/tests/test_public_subgroup_lift.py': 'f8bf9d8535673d41726bccc29d191bb244a053ab',
    'phase176_r3r27r1_toda55_quadruple_isolated/source.py': '3e174ff8ffb656f069e1318591785bb7697c7736',
    'phase178_r17_finite_cyclic_quotient_isolated/rule.py': 'd743fda8b347910fe0d7ab6873d35f68973bcbf4',
    'phase178_r17_finite_cyclic_quotient_isolated/tests/test_rule.py': 'abd744232ca7c4de0656d13105d3fd5e1e5bf238',
}
TESTS = (
    PACKAGE + '/tests/test_audit.py',
    'phase176_r3r48_cited_finite_delta_kernel/tests/test_rule.py::test_generic_typed_inputs',
    'phase176_r3r48_cited_finite_delta_kernel/tests/test_rule.py::test_public_candidate_and_verified_ancestry',
    'phase178_r16r2_toda513_public/tests/test_public.py::test_derived_group_screen_and_exact_lookup',
    'phase176_r3r44_public_subgroup_lift/tests/test_public_subgroup_lift.py::test_actual_db_root_candidate_requires_same_typed_goal',
    'phase178_r17_finite_cyclic_quotient_isolated/tests/test_rule.py::test_general_quotient_replays',
)


def emit(key, value):
    print('PHASE179_R7_' + key + '=' + str(value), flush=True)


def preflight():
    gt, require = common.git_text, common.require
    require(Path(gt('rev-parse', '--show-toplevel')).resolve() == ROOT, 'WRONG_ROOT')
    require(gt('branch', '--show-current') == 'develop', 'DEVELOP_REQUIRED')
    require(gt('rev-parse', 'HEAD') == gt('rev-parse', 'origin/develop') == HEAD,
            'REVIEWED_HEAD_REQUIRED:' + HEAD)
    require(not common.git('status', '--porcelain', '--untracked-files=no'), 'TRACKED_WORKTREE_NOT_CLEAN')
    require(not os.environ.get('PYTEST_ADDOPTS', '').strip(), 'PYTEST_ADDOPTS_REQUIRES_REVIEW')
    for path, pin in PINS.items():
        require(gt('rev-parse', 'HEAD:' + path) == pin and common.blob_matches(ROOT / path, pin),
                'SOURCE_PIN_CHANGED:' + path)
    common.git('diff', '--check')
    require(all((ROOT / p.split('::', 1)[0]).is_file() for p in TESTS), 'TEST_MISSING')
    for p in (ROOT / PACKAGE).rglob('*.py'):
        compile(p.read_bytes(), str(p), 'exec')
    from phase178_r16_toda513_isolated.source_contract import verify_clause
    source = (ROOT / 'sources/toda/Toda_05_2.tex').read_text(encoding='utf-8-sig')
    equation_line = verify_clause(source)
    start = r'\paragraph*{vii). The Group \(\pi^{n}_{n+7}\).}'
    end = r'\begin{lemma}\label{lemma:5.13}'
    require(source.count(start) == source.count(end) == 1, 'SOURCE_ANCHOR_CHANGED')
    section = source.split(start, 1)[1].split(end, 1)[0]
    require(r'4\nu_9=\eta_9^{3}' in section, 'KERNEL_SOURCE_CLAUSE_MISSING')
    lemma = source.split(end, 1)[1].split(r'\end{lemma}', 1)[0]
    require(r"H(\sigma''')=4\nu_9=\eta_9^3" in lemma, 'HOPF_SOURCE_CLAUSE_MISSING')
    return {'equation_513_line': equation_line, 'seven_stem_line': source[:source.index(start)].count('\n') + 1,
            'lemma_513_line': source[:source.index(end)].count('\n') + 1}


def observe():
    """Observe actual search context and compare the existing conditional contracts."""
    import phase165_r52_r9_shared_math as shared
    import phase165_r52_r2_search_adapter as adapter
    from expression import MapApplication, Multiple
    from homotopy_groups import FiniteCyclicGroup, TodaPrimaryGroup
    from map_facts import EHP_H_MAP
    from phase165_r12_r2_quotient_rules import KernelMultipleStatement, CyclicStructureStatement
    from phase169_r10e4_ordered_db_prior.db_prior import admitted_prior_group_step, verified_db_step, exact_prior_database_result
    from phase174_r3_r7_r32_lower_delta_kernel_audit.kernel_contract import valid_ehp_lower_delta
    from phase174_r3_r7_r35_isolated_cyclic_delta_kernel.rule import conditional_inputs as free_inputs
    from phase176_r3r48_cited_finite_delta_kernel.rule import conditional_inputs as finite_inputs, linked_cited_steps
    from phase176_r3r48_cited_finite_delta_kernel.provider import build_finite_delta_kernel_provider
    from phase176_r3r27r1_toda55_quadruple_isolated.source import canonical_quadruple_goal
    from phase178_r16_toda513_isolated.source import canonical_513
    from proof import Relation, RelationType

    captures = []

    def capture(real):
        def call(*args, **kwargs):
            result = real(*args, **kwargs)
            if (kwargs.get('n'), kwargs.get('k')) == (5, 7):
                captures.append((dict(kwargs), result))
            return result
        return call

    with patch.object(shared, 'search_registered_partial_proof', capture(shared.search_registered_partial_proof)), \
         patch.object(adapter, 'search_registered_partial_proof', capture(adapter.search_registered_partial_proof)):
        data = r1.observe(5, 7)
    require = common.require
    require(len(captures) == 1, 'ACTIVE_SEARCH_CONTEXT_MISSING_OR_AMBIGUOUS')
    active, result = captures[0]
    require(result.target == TodaPrimaryGroup(12, 5), 'WRONG_TARGET')
    require(data['status'] == 'partial' and data['web_key'] == 'generic-partial-proof'
            and data['target_given_count'] == 0, 'REVIEWED_PARTIAL_STATE_CHANGED')
    bridge, target, provider = active['bridge'], active['goal'], active['expansion_provider']
    signed = canonical_513()[0]
    kernels = tuple(g for g in result.open_goals if type(g) is KernelMultipleStatement)
    require(len(kernels) == 1, 'KERNEL_FRONTIER_MISSING_OR_AMBIGUOUS')
    kernel, = kernels
    require(kernel.map == signed.map and kernel.domain == signed.map.source_group
            and kernel.multiple == 4 and valid_ehp_lower_delta(kernel.map), 'KERNEL_GEOMETRY_CHANGED')
    require(any(call['goal'] == common.statement(kernel) for call in data['provider_calls']),
            'KERNEL_NOT_OBSERVED_IN_ACTUAL_SEARCH')
    domain = admitted_prior_group_step(signed.map.source_group, proof_target=target, bridge=bridge)
    codomain = admitted_prior_group_step(signed.map.target_group, proof_target=target, bridge=bridge)
    verified = [step is not None and verified_db_step(step, proof_target=target, bridge=bridge)
                for step in (domain, codomain)]
    cited = linked_cited_steps(bridge, signed)
    require(all(verified) and len(cited) == 1, 'ADMISSION_OR_SOURCE_SCREEN_BLOCKER')
    a, b = domain.conclusion, codomain.conclusion
    require(type(a) is Relation and type(b) is Relation
            and type(a.rhs) is FiniteCyclicGroup and type(b.rhs) is FiniteCyclicGroup,
            'PRESENTATIONS_NOT_FINITE_CYCLIC')
    require(a.rhs.order == b.rhs.order == 8 and a.rhs.generator == kernel.source_generator == signed.element
            and type(signed.positive_value) is Multiple and signed.positive_value.coefficient == 2
            and signed.positive_value.expression == b.rhs.generator, 'EXACT_GENERATOR_OR_ORDER_MISMATCH')
    N, M, t = a.rhs.order, b.rhs.order, signed.positive_value.coefficient
    multiple = M // gcd(M, t)
    require((N * t) % M == 0 and multiple == kernel.multiple, 'ARITHMETIC_MISMATCH')
    direct = build_finite_delta_kernel_provider(bridge=bridge, proof_target=target)(kernel)
    options = provider(kernel)
    observed_options = [c['options'] for c in data['provider_calls'] if c['goal'] == common.statement(kernel)]
    require(free_inputs(kernel, a, b, signed) is None and finite_inputs(kernel, a, b, signed) is None
            and not direct and not options and not any(observed_options), 'EXISTING_KERNEL_COVERAGE_CHANGED')
    root = exact_prior_database_result(5, 7)
    require(type(root) is Relation and type(root.rhs) is FiniteCyclicGroup and root.rhs.order == 2,
            'TARGET_PRESENTATION_CHANGED')
    image = Relation(MapApplication(EHP_H_MAP, root.rhs.generator),
                     Multiple(multiple, a.rhs.generator), RelationType.EQUALITY)
    quad = canonical_quadruple_goal(9)
    lift = CyclicStructureStatement(root.lhs, root.rhs.generator, root.rhs.order)
    def describe(goal):
        return {'goal': common.statement(goal),
                'linked_given_count': len(linked_cited_steps(bridge, goal)),
                'options': [{'rule': o.rule.name, 'subgoals': [common.statement(g) for g in o.subgoals]}
                            for o in provider(goal)]}
    data.update(kernel=common.statement(kernel), prior_domain=common.statement(a), prior_codomain=common.statement(b),
                signed_image=common.statement(signed), source_leaf_count=len(cited), verified_priors=verified,
                arithmetic={'domain_order': N, 'codomain_order': M, 'coefficient': t,
                            'image_order': multiple, 'kernel_order': N // multiple,
                            'kernel_multiple': multiple},
                existing_free_rule_accepts=False, existing_finite_rule_accepts=False,
                kernel_candidate_count=len(options), observed_kernel_options=observed_options,
                classification='SIGNED_PROPER_MULTIPLE_KERNEL_RULE_MISSING',
                downstream_diagnostic_only={'quadruple': describe(quad), 'hopf_image': describe(image),
                                            'subgroup_lift': describe(lift)})
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    base = Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir()) / 'EHPProofTracerAudit' / PACKAGE
    base.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix='attempt_', dir=base))
    report = {'gate': 'FAIL_PHASE179_R7', 'head': HEAD, 'dry_run': args.dry_run, 'full_pytest': 'NOT_RUN'}
    try:
        before = common.snapshot()
        report['source'] = preflight()
        emit('HEAD', HEAD)
        emit('SOURCE', json.dumps(report['source'], ensure_ascii=False))
        if args.dry_run:
            report['gate'] = 'PASS_PHASE179_R7_DRYRUN'
        else:
            data = observe()
            report['observation'] = data
            for key in ('status', 'web_key', 'open_goal_count', 'target_given_count', 'source_leaf_count',
                        'verified_priors', 'kernel_candidate_count', 'classification'):
                emit(key.upper(), data[key])
            emit('ARITHMETIC', json.dumps(data['arithmetic']))
            for key, value in data['downstream_diagnostic_only'].items():
                emit('DOWNSTREAM_' + key.upper(), json.dumps(value, ensure_ascii=False))
            cmd = [sys.executable, '-B', '-m', 'pytest', '-q', '-s', '--import-mode=importlib',
                   '-p', 'no:cacheprovider', *TESTS]
            report['focused_command'] = cmd
            subprocess.run(cmd, cwd=ROOT, check=True, timeout=240)
            report['gate'] = 'PASS_PHASE179_R7_FINITE_CYCLIC_SOURCE_FIRST_AUDIT'
        common.require(common.snapshot() == before, 'AUDIT_CHANGED_WORKTREE_OR_INDEX')
        common.git('diff', '--check')
    except Exception as exc:
        report.update(gate='FAIL_PHASE179_R7', error=repr(exc), traceback=traceback.format_exc())
        emit('ERROR', repr(exc))
    common.store(folder / 'report.json', report)
    emit('REPORT', folder / 'report.json')
    emit('NEW_RULES', 0)
    emit('NEW_GIVEN', 0)
    emit('PROVIDER_CHANGED', 'NO')
    emit('FULL_PYTEST', 'NOT_RUN')
    emit('GATE', report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__ == '__main__':
    raise SystemExit(main())
