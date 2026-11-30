# Phase 179 R16 — 実装コード全文
既存ファイルの変更なし。次の新規ファイルをリポジトリ直下の `phase179_r16_cited_short_exact_nonzero_isolated/` に追加する。各ファイルは省略なし。

## `__init__.py`
```python
"""Phase 179 R16: isolated cited nonzero-element inference."""
```

## `audit.py`
```python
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
```

## `rule.py`
```python
"""Isolated source-bound adapters for the existing Phase 171 nonzero theorems."""
from dataclasses import replace

from expression import MapApplication, Multiple, Suspension
from homotopy_groups import FiniteCyclicGroup, TodaPrimaryGroup, TodaSuspensionMap, TodaHopfInvariantMap
from map_facts import EHP_E_MAP
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r14_r6_generic_iso import MapInjective
from phase165_r3_recursive_search import GoalExpansion
from phase169_r10e4_ordered_db_prior.db_prior import group_coordinates, verified_db_step
from phase171_r2j_r4_r5_short_exact_sequence.source import EHPShortExactSequence, expand_ehp_short_exact
from phase171_r2j_r4_r7_nonzero_nu_order.source import (
    NonZeroGroupElement, injected_generator_nonzero_rule,
    nonzero_cyclic_generator_image, nonzero_double_from_equality,
)
from phase176_r3r48_cited_finite_delta_kernel.rule import linked_cited_steps
from phase177_r15_finite_cyclic_delta_injective_public.provider import presentation_candidates
from proof import InferenceRule, PremisePattern, ProofRule, ProofStep, Relation, RelationType

INJECTION_RULE = 'verified cited short exact sequence implies suspension injectivity'
IMAGE_RULE = 'verified finite cyclic generator has nonzero image under cited short exact injection'
DOUBLE_RULE = 'verified cited suspension equality transfers nonzeroness to double'
RULE_NAMES = (INJECTION_RULE, IMAGE_RULE, DOUBLE_RULE)


def unique_cited(bridge, claim):
    """Use only exact, unique, positioned linked leaves from the screened context."""
    if not isinstance(bridge, RegistryBridgeResult):
        return None
    try:
        steps = linked_cited_steps(bridge, claim)
    except (KeyError, ValueError):
        return None
    return steps[0] if len(steps) == 1 else None


def injection_from_sequence(sequence):
    """Extract the first monomorphism, with the existing EHP geometry check."""
    if type(sequence) is not EHPShortExactSequence:
        return None
    for group in (sequence.source_group, sequence.middle_group, sequence.target_group):
        if (type(group) is not TodaPrimaryGroup or type(group.group_dimension) is not int
                or type(group.sphere_dimension) is not int
                or group.group_dimension < group.sphere_dimension or group.sphere_dimension < 2):
            return None
    if (type(sequence.injection) is not TodaSuspensionMap
            or type(sequence.projection) is not TodaHopfInvariantMap
            or len(expand_ehp_short_exact(sequence)) != 1):
        return None
    return MapInjective(sequence.injection)


def cited_injection_rule(goal, sequence, *, bridge):
    if type(goal) is not MapInjective or injection_from_sequence(sequence) != goal:
        raise ValueError('invalid cited short exact injection')

    def guard(premises, bindings):
        cited = unique_cited(bridge, sequence)
        return (len(premises) == 1 and cited is not None and premises[0] == cited
                and injection_from_sequence(premises[0].conclusion) == goal)

    return InferenceRule(
        name=INJECTION_RULE,
        description='The first map of a verified short exact sequence is injective.',
        premise_patterns=(PremisePattern(statement_type=EHPShortExactSequence,
                                         statement_pattern=sequence, proof_rule=ProofRule.GIVEN),),
        conclusion_pattern=goal, match_guard=guard,
    )


def verified_injection(step, *, bridge):
    """Check the actual cited ancestor, not merely an INFERENCE label."""
    if (not isinstance(step, ProofStep) or step.rule is not ProofRule.INFERENCE
            or step.inference_rule is None or step.inference_rule.name != INJECTION_RULE
            or len(step.premises) != 1 or type(step.conclusion) is not MapInjective):
        return False
    leaf = step.premises[0]
    if not isinstance(leaf, ProofStep):
        return False
    cited = unique_cited(bridge, leaf.conclusion)
    return (cited is not None and cited == leaf
            and injection_from_sequence(leaf.conclusion) == step.conclusion)


def verified_presentation(step, *, bridge, proof_target):
    """Admit only earlier DB leaves or exact screened source leaves in this route."""
    if (not isinstance(step, ProofStep) or group_coordinates(proof_target) is None
            or group_coordinates(step.conclusion) is None
            or group_coordinates(step.conclusion) == group_coordinates(proof_target)):
        return False
    cited = unique_cited(bridge, step.conclusion)
    return (verified_db_step(step, proof_target=proof_target, bridge=bridge)
            or (cited is not None and step == cited))


def valid_image(goal, source, injection):
    """Reuse the old mathematical constructor, requiring exact typed generator identity."""
    if (type(goal) is not NonZeroGroupElement or type(source) is not Relation
            or type(source.rhs) is not FiniteCyclicGroup or type(goal.element) is not MapApplication
            or source.rhs.generator != goal.element.expression or type(injection) is not MapInjective):
        return False
    return nonzero_cyclic_generator_image(source, injection, goal.element) == goal


def cited_image_rule(goal, source, injection, *, bridge, proof_target):
    if not valid_image(goal, source, injection):
        raise ValueError('invalid injected generator')
    base = injected_generator_nonzero_rule(goal, source, injection)

    def guard(premises, bindings):
        return (len(premises) == 2 and base.match_guard(premises, bindings)
                and verified_presentation(premises[0], bridge=bridge, proof_target=proof_target)
                and verified_injection(premises[1], bridge=bridge))

    return replace(base, name=IMAGE_RULE, match_guard=guard)


def image_from_equality(goal, equality):
    """Read literal E(y) as MapApplication(E,y) for the existing constructor.

    The original Suspension equality remains the actual cited proof premise.
    No synthetic GIVEN or unproved normalization premise is introduced.
    """
    if (type(goal) is not NonZeroGroupElement or type(goal.group) is not TodaPrimaryGroup
            or type(equality) is not Relation or equality.relation_type is not RelationType.EQUALITY
            or type(equality.lhs) is not Multiple or equality.lhs != goal.element
            or type(equality.rhs) is not Suspension):
        return None
    from phase169_r10e5_composite_generator_image.rule import _endpoints
    source = _endpoints(equality.rhs.expression)
    if source is None or (source[0]+1, source[1]+1) != (
            goal.group.group_dimension, goal.group.sphere_dimension):
        return None
    normalized = replace(equality, rhs=MapApplication(EHP_E_MAP, equality.rhs.expression))
    image = NonZeroGroupElement(goal.group, normalized.rhs)
    return image if nonzero_double_from_equality(normalized, image) == goal else None


def verified_image(step, *, bridge, proof_target):
    if (not isinstance(step, ProofStep) or step.rule is not ProofRule.INFERENCE
            or step.inference_rule is None or step.inference_rule.name != IMAGE_RULE
            or len(step.premises) != 2):
        return False
    source, injection = step.premises
    return (verified_presentation(source, bridge=bridge, proof_target=proof_target)
            and verified_injection(injection, bridge=bridge)
            and valid_image(step.conclusion, source.conclusion, injection.conclusion))


def cited_double_rule(goal, equality, image, *, bridge, proof_target):
    if image_from_equality(goal, equality) != image or image is None:
        raise ValueError('invalid cited double equality')

    def guard(premises, bindings):
        cited = unique_cited(bridge, equality)
        return (len(premises) == 2 and cited is not None and premises[0] == cited
                and premises[1].conclusion == image
                and image_from_equality(goal, premises[0].conclusion) == image
                and verified_image(premises[1], bridge=bridge, proof_target=proof_target))

    return InferenceRule(
        name=DOUBLE_RULE,
        description='The literal cited suspension equality transfers a proved nonzero image to its double.',
        premise_patterns=(PremisePattern(statement_type=Relation, statement_pattern=equality,
                                         proof_rule=ProofRule.GIVEN),
                          PremisePattern(statement_type=NonZeroGroupElement, statement_pattern=image,
                                         proof_rule=ProofRule.INFERENCE)),
        conclusion_pattern=goal, match_guard=guard,
    )


def expand_cited_short_exact_nonzero(goal, *, bridge, proof_target):
    """Only backward obligations; no registry changes and no accepted proof steps."""
    if not isinstance(bridge, RegistryBridgeResult) or group_coordinates(proof_target) is None:
        return ()
    if type(goal) not in (MapInjective, NonZeroGroupElement):
        return ()
    options = []
    for link in bridge.proof_links:
        step = link.step
        if not isinstance(step, ProofStep):
            continue
        claim = step.conclusion
        if type(goal) is MapInjective or type(goal.element) is MapApplication:
            injection = injection_from_sequence(claim)
            if injection is None or unique_cited(bridge, claim) != step:
                continue
            if type(goal) is MapInjective:
                if injection == goal:
                    options.append(GoalExpansion(cited_injection_rule(goal, claim, bridge=bridge), (claim,)))
                continue
            if injection.map.target_group != goal.group:
                continue
            for source in presentation_candidates(injection.map.source_group, bridge=bridge, proof_target=proof_target):
                if (group_coordinates(source) == group_coordinates(proof_target)
                        or not valid_image(goal, source, injection)):
                    continue
                options.append(GoalExpansion(cited_image_rule(goal, source, injection,
                    bridge=bridge, proof_target=proof_target), (source, injection)))
        else:
            image = image_from_equality(goal, claim)
            if image is None or unique_cited(bridge, claim) != step:
                continue
            options.append(GoalExpansion(cited_double_rule(goal, claim, image,
                bridge=bridge, proof_target=proof_target), (claim, image)))
    distinct = []
    for option in options:
        if not any(old.rule.name == option.rule.name and old.subgoals == option.subgoals for old in distinct):
            distinct.append(option)
    return tuple(distinct)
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
    $arguments = @('-B', '-m', 'phase179_r16_cited_short_exact_nonzero_isolated.audit')
    if ($DryRun) { $arguments += '--dry-run' }
    & python @arguments
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
```

## `tests/test_rule.py`
```python
"""Exercise the real repository's cited and ordered-DB premise contracts."""
from dataclasses import replace

import pytest

from expression import MapApplication, Multiple, Suspension
from homotopy_groups import TodaPrimaryGroup, TodaSuspensionMap
from map_facts import EHP_E_MAP
from phase165_r3_recursive_search import _typed_reference_steps
from phase165_r14_r6_generic_iso import MapInjective
from phase165_r52_r9_shared_math import build_shared_typed_bridge, shared_expansion_provider
from phase169_r10e2_unpositioned_citation.source_first import screen_independent_sources_for_derived_goal
from phase169_r10e4_ordered_db_prior.db_prior import admitted_prior_group_step, exact_prior_database_result, verified_db_step
from phase171_r2j_r4_r7_nonzero_nu_order.source import (
    NonZeroGroupElement, FiniteElementOrder,
    expand_public_order_four_from_nonzero_double,
)
from phase179_r12_lemma514_source_isolated.source import canonical_lemma514
from phase179_r14_cited_short_exact_cardinality_isolated.source import canonical_514
from phase179_r16_cited_short_exact_nonzero_isolated.rule import (
    INJECTION_RULE, IMAGE_RULE, DOUBLE_RULE, RULE_NAMES,
    cited_injection_rule, cited_image_rule, cited_double_rule,
    expand_cited_short_exact_nonzero, image_from_equality, injection_from_sequence,
    unique_cited, valid_image,
)
from proof import ProofRule, ProofStep, apply_inference_match, find_inference_matches_for_rule


def derive(option, parents):
    assert option.subgoals == tuple(p.conclusion for p in parents)
    match, = find_inference_matches_for_rule(option.rule, parents)
    step = apply_inference_match(match)
    assert step.rule is ProofRule.INFERENCE and step.premises == parents
    return step


@pytest.fixture(scope='module')
def public():
    return build_shared_typed_bridge()


@pytest.fixture(params=(0, 1))
def case(public, request):
    index = request.param
    seq = canonical_514()[index]
    eq = canonical_lemma514()[5 if index == 0 else 3]
    target = exact_prior_database_result(6+index, 7)
    assert target.lhs == seq.middle_group
    active = screen_independent_sources_for_derived_goal(public, goal=target)
    prior = admitted_prior_group_step(seq.source_group, proof_target=target, bridge=active)
    assert prior is not None and verified_db_step(prior, proof_target=target, bridge=active)
    assert prior.conclusion.rhs.generator == eq.rhs.expression
    seq_leaf = unique_cited(active, seq)
    eq_leaf = unique_cited(active, eq)
    assert seq_leaf is not None and eq_leaf is not None
    assert seq_leaf.inference_rule.literature_reference.locator == '(5.14)'
    assert eq_leaf.inference_rule.literature_reference.locator == 'Lemma 5.14'
    goal = NonZeroGroupElement(seq.middle_group, eq.lhs)
    image = NonZeroGroupElement(seq.middle_group, MapApplication(EHP_E_MAP, eq.rhs.expression))
    injection = MapInjective(seq.injection)
    return active, target, prior, seq_leaf, eq_leaf, goal, image, injection


def replay(case):
    active, target, prior, seq, eq, goal, image, injection = case

    def option(statement, name, expected):
        matches = tuple(o for o in expand_cited_short_exact_nonzero(
            statement, bridge=active, proof_target=target,
        ) if o.rule.name == name and o.subgoals == expected)
        assert len(matches) == 1
        return matches[0]

    inject_option = option(injection, INJECTION_RULE, (seq.conclusion,))
    inject_step = derive(inject_option, (seq,))
    image_option = option(image, IMAGE_RULE, (prior.conclusion, injection))
    image_step = derive(image_option, (prior, inject_step))
    double_option = option(goal, DOUBLE_RULE, (eq.conclusion, image))
    double_step = derive(double_option, (eq, image_step))
    assert (inject_step.conclusion, image_step.conclusion, double_step.conclusion) == (injection, image, goal)
    return (inject_option, image_option, double_option), (inject_step, image_step, double_step)


def test_real_cited_nonzero_ancestry(case):
    active, target, prior, seq, eq, goal, image, injection = case
    options, steps = replay(case)
    assert steps[0].premises == (seq,)
    assert steps[1].premises == (prior, steps[0])
    assert steps[2].premises == (eq, steps[1])
    assert all(s.rule is ProofRule.GIVEN for s in (prior, seq, eq))
    for claim in (goal, image, injection, target):
        assert not _typed_reference_steps(active, claim)
    # R16 does not add an element-order rule. For a group of cardinality four,
    # the unchanged Phase 171 provider already consumes this exact nonzero goal.
    if target.rhs.order == 4:
        order = FiniteElementOrder(target.lhs, target.rhs.generator, 4)
        old, = expand_public_order_four_from_nonzero_double(order)
        assert old.subgoals[1] == goal
    assert not expand_cited_short_exact_nonzero(target, bridge=active, proof_target=target)
    print('PHASE179_R16_ISOLATED_DOUBLE_NONZERO_N'+str(goal.group.sphere_dimension)+'=VERIFIED')


def test_forged_or_missing_cited_leaves_rejected(case):
    active, target, prior, seq, eq, goal, image, injection = case
    options, steps = replay(case)
    for index, leaf in ((0, seq), (2, eq)):
        option = options[index]
        parents = steps[index].premises
        for forged in (ProofStep(leaf.conclusion, (), ProofRule.GIVEN),
                       replace(leaf, note='forged'), replace(leaf, rule=ProofRule.INFERENCE),
                       replace(leaf, premises=(prior,))):
            assert not find_inference_matches_for_rule(option.rule, (forged,)+parents[1:])
        link, = [l for l in active.proof_links if l.step == leaf]
        for modified in (replace(active, proof_links=tuple(l for l in active.proof_links if l != link)),
                         replace(active, proof_links=active.proof_links+(link,))):
            statement = steps[index].conclusion
            assert not any(o.rule.name == option.rule.name for o in expand_cited_short_exact_nonzero(
                statement, bridge=modified, proof_target=target))
            if index == 0:
                rule = cited_injection_rule(injection, seq.conclusion, bridge=modified)
            else:
                rule = cited_double_rule(goal, eq.conclusion, image, bridge=modified, proof_target=target)
            assert not find_inference_matches_for_rule(rule, parents)


def test_forged_db_or_inference_ancestors_rejected(case):
    active, target, prior, seq, eq, goal, image, injection = case
    options, steps = replay(case)
    for forged in (ProofStep(prior.conclusion, (), ProofRule.GIVEN),
                   replace(prior, note='forged'), replace(prior, rule=ProofRule.INFERENCE),
                   ProofStep(prior.conclusion, (seq,), ProofRule.INFERENCE)):
        assert not find_inference_matches_for_rule(options[1].rule, (forged, steps[0]))
    for forged in (ProofStep(injection, (), ProofRule.INFERENCE),
                   replace(steps[0], rule=ProofRule.GIVEN),
                   replace(steps[0], premises=(eq,)),
                   replace(steps[0], premises=(replace(seq, note='forged'),))):
        assert not find_inference_matches_for_rule(options[1].rule, (prior, forged))
    for forged in (ProofStep(image, (), ProofRule.INFERENCE),
                   replace(steps[1], rule=ProofRule.GIVEN),
                   replace(steps[1], premises=(replace(prior, note='forged'),steps[0])),
                   replace(steps[1], premises=(prior,replace(steps[0], premises=(eq,))))):
        assert not find_inference_matches_for_rule(options[2].rule, (eq, forged))
    for option, step in zip(options, steps):
        for i in range(len(step.premises)):
            assert not find_inference_matches_for_rule(option.rule, step.premises[:i]+step.premises[i+1:])
    # The actual target group can never be adopted as its own prior.
    assert not expand_cited_short_exact_nonzero(image, bridge=active, proof_target=prior.conclusion)


def test_wrong_geometry_generator_and_coefficient_rejected(case):
    active, target, prior, seq, eq, goal, image, injection = case
    statement = seq.conclusion
    assert injection_from_sequence(replace(statement, injection=statement.projection)) is None
    assert injection_from_sequence(replace(statement, middle_group=statement.source_group)) is None
    assert not valid_image(image, replace(prior.conclusion, rhs=replace(prior.conclusion.rhs, order=1)), injection)
    assert not valid_image(image, replace(prior.conclusion, rhs=replace(prior.conclusion.rhs, order=True)), injection)
    assert not valid_image(image, replace(prior.conclusion, rhs=replace(
        prior.conclusion.rhs, generator=eq.conclusion.lhs.expression)), injection)
    assert not valid_image(image, prior.conclusion, MapInjective(TodaSuspensionMap(
        statement.source_group, TodaPrimaryGroup(20, 10))))
    wrong = replace(eq.conclusion, rhs=Suspension(eq.conclusion.lhs.expression))
    assert image_from_equality(goal, wrong) is None
    for coefficient in (0, 1, 3, True):
        altered = Multiple(coefficient, eq.conclusion.lhs.expression)
        assert image_from_equality(replace(goal, element=altered), replace(eq.conclusion, lhs=altered)) is None
    assert image_from_equality(replace(goal, group=statement.source_group), eq.conclusion) is None
    assert not expand_cited_short_exact_nonzero(goal, bridge=active, proof_target=None)


def test_default_provider_remains_unconnected(case):
    active, target, prior, seq, eq, goal, image, injection = case
    provider = shared_expansion_provider(active, proof_target=target)
    assert not any(o.rule.name in RULE_NAMES for o in provider(goal))
    assert not any(o.rule.name in RULE_NAMES for o in provider(injection))
    assert not any(o.rule.name in RULE_NAMES for o in provider(image))
```
