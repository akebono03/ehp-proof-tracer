"""Read-only isolated R16 audit with exact reviewed-HEAD and focused test gates."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback

from phase179_r15_cited_short_exact_cardinality_public.apply import blob

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path(__file__).resolve().parent.name
HEAD = '242056596dd091a069375b86135ecc0880e2fff3'
PINS = {
    'phase165_r52_r9_shared_math.py': 'd079a2f4bb727f385b627974c88640952ff966a3',
    'phase171_r2j_r4_r7_nonzero_nu_order/source.py': '5862ffaa1cc4a6c1046bc153eb8893a75ced3e7a',
    'phase171_r2j_r4_r7_nonzero_nu_order/tests/test_audit.py': '5ddee449a2dfd14f0dbb1eeecc6bb6afe7f617c1',
    'phase171_r2j_r4_r5_short_exact_sequence/source.py': '6d3fea495910e836568d76309dcc91dc463ee001',
    'phase168_r2_8_3_generator_identity/identity.py': '9052b3d75809a4a45e026d93da80f6d4aaad8b62',
    'phase169_r10e5_composite_generator_image/rule.py': '01acace3eb273d47091421a61291ee54b51c369f',
    'phase169_r10e4_ordered_db_prior/db_prior.py': '2ff19f92e10608f210fdb5fd3718f9ef9c71d91d',
    'phase169_r10e2_unpositioned_citation/source_first.py': 'b91b97a74d65b843fa8f9c19ffd082f684e461a7',
    'phase176_r3r48_cited_finite_delta_kernel/rule.py': '86cc4a468ffd4601337bbef589a37fa46b449263',
    'phase177_r15_finite_cyclic_delta_injective_public/provider.py': 'd22833c2ee5ad7c54c7690436e608e225c61a6e0',
    'phase179_r12_lemma514_source_isolated/source.py': '474bc8e3a23b3fa7b1bd3a8843a9f86549b6748c',
    'phase179_r10_lemma513_hopf_image_isolated/source.py': 'cc9e58124717b34b5637c3c209eee09f4d368ad5',
    'phase179_r14_cited_short_exact_cardinality_isolated/source.py': 'e6ea38803f96ecded15f998e6082e46ee2f8d6cd',
    'phase179_r14_cited_short_exact_cardinality_isolated/rule.py': '3dbac2561dcd449dc52da47287820dc4bb194725',
    'phase179_r14_cited_short_exact_cardinality_isolated/source_contract.py': '56b55a55462b8a8f51b4e5a1bc6f6de74320bfbf',
    'phase179_r15_cited_short_exact_cardinality_public/tests/test_public.py': '22766629dd55b0db16e3df98078097e253805abc',
    'phase179_r15_cited_short_exact_cardinality_public/apply.py': '558cd06f3d271d60400deb750ec75547ac2292d4',
    'phase179_r11_lemma513_public_completion/tests/test_public.py': 'f147907c27e4c96042a8cf11719a80baf77cb764',
    'phase179_r1_source_first_audit/audit.py': '8bc6a616e466803836623fd20b5a5a9f4b9ae201',
    'phase176_r3r46r1_prior_group_availability/pytest_runner.py': 'd1837d266f4a288dacc7ccbfa70671f537600b76',
    'phase165_r3_recursive_search.py': '34c63d520eb102d0d1e6340148f9b7a1dd9eaace',
    'expression.py': '7f7cd97468cd753643369f54774ee9892968c345',
    'proof.py': '2eb683053eaf7146bd89afbc581a386af08b8060',
    'sources/toda/Toda_05_2.tex': '579661138928499ba04a51327f686d9b971b5314',
    'phase163_r4_r94_output/manifest.json': '8f6fc9bdcb28e7eb038d2a01cedcbbbcc2bc2457',
    'data/sphere.csv': 'b7e98a4469e0dcf2c5ea16691a7225951fd36395',
    'data/HyoujiGen.csv': '26f33db0c83ba7f151433583fe861598399cbe6a',
}
TESTS = (
    PACKAGE+'/tests/test_rule.py',
    'phase171_r2j_r4_r7_nonzero_nu_order/tests/test_audit.py',
    'phase179_r15_cited_short_exact_cardinality_public/tests/test_public.py',
    'phase179_r11_lemma513_public_completion/tests/test_public.py',
)


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def gt(*args):
    return os.fsdecode(git(*args)).strip()


def emit(key, value):
    print('PHASE179_R16_'+key+'='+str(value), flush=True)


def store(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


def snapshot():
    return (git('status', '--porcelain', '-z'), git('diff', '--binary', 'HEAD'),
            git('diff', '--cached', '--binary'))


def preflight():
    require(Path(gt('rev-parse', '--show-toplevel')).resolve() == ROOT, 'WRONG_ROOT')
    require(gt('branch', '--show-current') == 'develop', 'DEVELOP_REQUIRED')
    require(gt('rev-parse', 'HEAD') == gt('rev-parse', 'origin/develop') == HEAD,
            'REVIEWED_HEAD_REQUIRED:'+HEAD)
    require(not git('status', '--porcelain', '--untracked-files=no'), 'TRACKED_WORKTREE_NOT_CLEAN')
    require(not os.environ.get('PYTEST_ADDOPTS', '').strip(), 'PYTEST_ADDOPTS_REQUIRES_REVIEW')
    untracked = [os.fsdecode(p) for p in git('ls-files', '--others', '--exclude-standard', '-z').split(b'\0') if p]
    require(all(p.startswith(PACKAGE+'/') for p in untracked), 'UNRELATED_UNTRACKED_FILES')
    for path, pin in PINS.items():
        raw = (ROOT/path).read_bytes()
        lf = raw.replace(b'\r\n', b'\n')
        require(gt('rev-parse', 'HEAD:'+path) == pin and pin in
                {blob(raw), blob(lf), blob(lf.replace(b'\n', b'\r\n'))}, 'PIN_CHANGED:'+path)
    for path in (ROOT/PACKAGE).rglob('*.py'):
        compile(path.read_bytes(), str(path), 'exec')
    require(all((ROOT/p).is_file() for p in TESTS), 'FOCUSED_TEST_MISSING')
    git('diff', '--check')
    from phase176_r3r46r1_prior_group_availability.pytest_runner import canonical_hopf_modules
    canonical_hopf_modules()
    from phase179_r12_lemma514_source_isolated.source import build_cited_lemma514_source
    from phase179_r14_cited_short_exact_cardinality_isolated.source import build_cited_514_source
    for builder, count, position in ((build_cited_lemma514_source, 6, 10400), (build_cited_514_source, 2, 10300)):
        bridge = builder()
        require(len(bridge.proof_links) == count, 'SOURCE_LEAF_COUNT_CHANGED')
        require({r.publication_position for r in bridge.registry._references.values()} == {position},
                'SOURCE_POSITION_CHANGED')
    emit('HEAD', HEAD)
    emit('SOURCE_PINS', 'VERIFIED')
    emit('SOURCE_POSITIONS', '10300,10400')


def run_focused(folder):
    results = []
    for index, path in enumerate(TESTS, 1):
        emit('TEST_GROUP', path)
        log = folder/('focused_%02d.txt'%index)
        with log.open('w', encoding='utf-8') as stream:
            proc = subprocess.run([sys.executable, '-B', '-m',
                'phase176_r3r46r1_prior_group_availability.pytest_runner', path],
                cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT, timeout=300)
        print(log.read_text(encoding='utf-8', errors='replace'), flush=True)
        results.append({'test': path, 'exit_code': proc.returncode, 'log': str(log)})
        require(proc.returncode == 0, 'FOCUSED_PYTEST_FAILED:'+path)
    return results


def observe_public(folder):
    from phase179_r1_source_first_audit.audit import observe
    from phase179_r14_cited_short_exact_cardinality_isolated.rule import RULE_NAME as CARD_RULE
    from phase179_r16_cited_short_exact_nonzero_isolated.rule import RULE_NAMES
    row = observe(6, 7)
    store(folder/'n6_k7_public.json', row)
    require(row['status'] == 'partial' and row['web_key'] == 'generic-partial-proof'
            and row['open_goal_count'] == 5 and row['proven_step_count'] == 4
            and row['target_given_count'] == 0 and not row['trust_verified'], 'R15_FRONTIER_CHANGED')
    nodes = row['tree']['nodes']
    require(sum(n['inference_rule'] == CARD_RULE and n['rule'] == 'INFERENCE' for n in nodes) == 1,
            'R15_CARDINALITY_CHANGED')
    frontier = [f for f in row['frontier'] if f['goal']['type'] == 'NonZeroGroupElement']
    require(len(frontier) == 1 and frontier[0]['observed_options'] and
            all(not o['options'] for o in frontier[0]['observed_options']), 'R15_NONZERO_FRONTIER_CHANGED')
    require(not any(o['rule'] in RULE_NAMES for c in row['provider_calls'] for o in c['options']),
            'ISOLATED_RULE_CONNECTED_TO_PUBLIC_PROVIDER')
    emit('PUBLIC_FRONTIER', 'UNCHANGED')
    emit('PUBLIC_STATUS', row['status'])
    emit('PUBLIC_OPEN_GOAL_COUNT', row['open_goal_count'])
    emit('PUBLIC_NONZERO_CANDIDATE_COUNT', 0)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    base = Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir())/'EHPProofTracerAudit'/PACKAGE
    base.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix='attempt_', dir=base))
    report = {'gate': 'FAIL_PHASE179_R16', 'head': HEAD, 'dry_run': args.dry_run,
              'full_pytest': 'NOT_RUN', 'public_provider_changed': False}
    try:
        before = snapshot()
        preflight()
        if args.dry_run:
            report['gate'] = 'PASS_PHASE179_R16_DRYRUN'
        else:
            report['focused'] = run_focused(folder)
            report['public'] = observe_public(folder)
            report['gate'] = 'PASS_PHASE179_R16_CITED_SHORT_EXACT_NONZERO_ISOLATED'
        require(snapshot() == before, 'AUDIT_CHANGED_REPOSITORY')
        git('diff', '--check')
    except Exception as exc:
        report.update(gate='FAIL_PHASE179_R16', error=repr(exc), traceback=traceback.format_exc())
        emit('ERROR', repr(exc))
    store(folder/'report.json', report)
    if report['gate'] == 'PASS_PHASE179_R16_CITED_SHORT_EXACT_NONZERO_ISOLATED':
        emit('ISOLATED_DOUBLE_NONZERO_N6', 'VERIFIED')
        emit('ISOLATED_DOUBLE_NONZERO_N7', 'VERIFIED')
        emit('NEW_GIVEN_COUNT', 0)
        emit('TARGET_GROUP_GIVEN_COUNT', 0)
        emit('NEW_ELEMENT_ORDER_RULES', 0)
        emit('PUBLIC_PROVIDER_CHANGED', 'NO')
    emit('REPORT', folder/'report.json')
    emit('FULL_PYTEST', 'NOT_RUN')
    emit('GATE', report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__ == '__main__':
    raise SystemExit(main())
