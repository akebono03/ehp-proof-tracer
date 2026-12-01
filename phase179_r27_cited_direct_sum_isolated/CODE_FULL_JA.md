# Phase 179 R27R1 全コード

R27 の修正版。既存リポジトリの本番ファイル変更なし。R27 からの変更は `tests/test_rule.py` の fixture `case` と説明文書のみ。

## `__init__.py`

```python
"""Isolated source-bound direct sum rule; no public registration."""
```

## `rule.py`

```python
"""Cited Proposition 4.4, restricted to the positive identity and two cyclic summands."""
from dataclasses import replace

from expression import GeneratorSymbol, HomotopyElement, IteratedSuspension, MapApplication, Suspension
from homotopy_groups import DirectSumGroup, FiniteCyclicGroup, FreeCyclicGroup, TodaPrimaryGroup
from map_facts import EHP_H_MAP
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r3_recursive_search import GoalExpansion
from phase165_r52_r27_r5_literature import TodaProp44UniversalStatement
from phase169_r10e4_ordered_db_prior.db_prior import admitted_prior_group_step, verified_db_step
from phase169_r10e5_composite_generator_image.rule import _endpoints
from phase173_r4_r1_lemma54_source_bridge.source import expand_cited_lemma54_hopf
from phase179_r16_cited_short_exact_nonzero_isolated.rule import unique_cited
from proof import (InferenceRule, LiteratureReference, PremisePattern, ProofRule, ProofStep,
                   Relation, RelationType, apply_inference_match, find_inference_matches_for_rule)

RULE_NAME = 'cited Proposition 4.4 transports free and finite cyclic direct sum'
SOURCE = TodaProp44UniversalStatement()


def direct_sum_inputs(goal):
    """Check concrete geometry and literal suspension syntax, not generator names."""
    if (type(goal) is not Relation or goal.relation_type is not RelationType.EQUALITY
            or type(goal.lhs) is not TodaPrimaryGroup or type(goal.rhs) is not DirectSumGroup
            or len(goal.rhs.summands) != 2):
        return None
    i, n = goal.lhs.group_dimension, goal.lhs.sphere_dimension
    if type(i) is not int or type(n) is not int or n < 3 or i != 2*n-1:
        return None
    free, finite = goal.rhs.summands
    if (type(free) is not FreeCyclicGroup or type(finite) is not FiniteCyclicGroup
            or type(finite.order) is not int or finite.order < 2
            or type(free.generator) is not HomotopyElement
            or _endpoints(free.generator) != (i, n)):
        return None
    image = finite.generator
    if type(image) is IteratedSuspension:
        if type(image.exponent) is not int or image.exponent != 1:
            return None
    elif type(image) is not Suspension:
        return None
    beta = image.expression
    if _endpoints(beta) != (i-1, n-1):
        return None
    return free.generator, beta, finite.order


def identity_generator(element, i):
    return (type(element) is HomotopyElement and type(element.generator) is GeneratorSymbol
            and element.generator.family == 'ι' and type(element.generator.index) is int
            and element.generator.index == i and element.dimension == i
            and element.source == i and element.target == i)


def direct_sum_conclusion(source, lower, diagonal, hopf, *, requested):
    """Conditional mathematical constructor. No proof or citation is created here."""
    data = direct_sum_inputs(requested)
    if data is None or type(source) is not TodaProp44UniversalStatement or source != SOURCE:
        return None
    alpha, beta, order = data
    i, n = requested.lhs.group_dimension, requested.lhs.sphere_dimension
    if lower != Relation(TodaPrimaryGroup(i-1,n-1), FiniteCyclicGroup(order,beta), RelationType.EQUALITY):
        return None
    if (type(diagonal) is not Relation or diagonal.relation_type is not RelationType.EQUALITY
            or diagonal.lhs != TodaPrimaryGroup(i,i) or type(diagonal.rhs) is not FreeCyclicGroup
            or not identity_generator(diagonal.rhs.generator,i)):
        return None
    if hopf != Relation(MapApplication(EHP_H_MAP,alpha), diagonal.rhs.generator, RelationType.EQUALITY):
        return None
    return requested


def source_options(bridge, claim):
    """Reuse existing one-clause Lemma 5.4 inference, not a new Hopf theorem."""
    available = tuple(link.step.conclusion for link in bridge.proof_links
                      if isinstance(link.step, ProofStep) and link.step.rule is ProofRule.GIVEN)
    return tuple(option for option in expand_cited_lemma54_hopf(claim, available)
                 if len(option.subgoals) == 1 and unique_cited(bridge, option.subgoals[0]) is not None)


def replay_source(bridge, claim):
    """Find the exact direct source or replay the existing source-clause rule."""
    direct = unique_cited(bridge, claim)
    if direct is not None:
        return direct
    options = source_options(bridge, claim)
    if len(options) != 1:
        return None
    option = options[0]
    leaf = unique_cited(bridge, option.subgoals[0])
    matches = find_inference_matches_for_rule(option.rule, (leaf,))
    if len(matches) != 1:
        return None
    return apply_inference_match(matches[0])


def same_rule(actual, expected):
    """Compare rule metadata apart from freshly constructed guard closures."""
    return (type(actual) is InferenceRule and type(expected) is InferenceRule
            and replace(actual, match_guard=None) == replace(expected, match_guard=None))


def verified_hopf(step, *, bridge):
    if not isinstance(step, ProofStep):
        return False
    expected = replay_source(bridge, step.conclusion)
    if expected is None:
        return False
    if expected.rule is ProofRule.GIVEN:
        return step == expected
    return (step.rule is ProofRule.INFERENCE and step.conclusion == expected.conclusion
            and step.premises == expected.premises and step.note == expected.note
            and step.foundational_reference == expected.foundational_reference
            and same_rule(step.inference_rule, expected.inference_rule))


def cited_direct_sum_rule(goal, lower, diagonal, hopf, *, bridge, proof_target):
    if direct_sum_conclusion(SOURCE, lower, diagonal, hopf, requested=goal) != goal:
        raise ValueError('invalid Proposition 4.4 direct sum premises')
    expected = (SOURCE,lower,diagonal,hopf)

    def guard(premises, bindings):
        if (not isinstance(bridge, RegistryBridgeResult) or goal != proof_target
                or len(premises) != 4 or tuple(p.conclusion for p in premises) != expected):
            return False
        source = unique_cited(bridge,SOURCE)
        return (source is not None and premises[0] == source
                and verified_db_step(premises[1], proof_target=proof_target, bridge=bridge)
                and verified_db_step(premises[2], proof_target=proof_target, bridge=bridge)
                and verified_hopf(premises[3], bridge=bridge))

    return InferenceRule(name=RULE_NAME,
        description=('Specialize Proposition 4.4 using the proved positive Hopf identity. '
                     'Transport the finite cyclic generator by suspension and the free '
                     'identity generator by composition with alpha.'),
        premise_patterns=tuple(PremisePattern(statement_type=type(p),statement_pattern=p) for p in expected),
        conclusion_pattern=goal,match_guard=guard,
        literature_reference=LiteratureReference(label='Toda Proposition 4.4',locator='Proposition 4.4'))


def expand_cited_direct_sum(goal, *, bridge, proof_target):
    data = direct_sum_inputs(goal)
    if (data is None or goal != proof_target or not isinstance(bridge, RegistryBridgeResult)
            or unique_cited(bridge,SOURCE) is None):
        return ()
    alpha, beta, order = data
    i,n = goal.lhs.group_dimension,goal.lhs.sphere_dimension
    lower = admitted_prior_group_step(TodaPrimaryGroup(i-1,n-1),proof_target=proof_target,bridge=bridge)
    diagonal = admitted_prior_group_step(TodaPrimaryGroup(i,i),proof_target=proof_target,bridge=bridge)
    if lower is None or diagonal is None or type(diagonal.conclusion.rhs) is not FreeCyclicGroup:
        return ()
    hopf = Relation(MapApplication(EHP_H_MAP,alpha),diagonal.conclusion.rhs.generator,RelationType.EQUALITY)
    if (direct_sum_conclusion(SOURCE,lower.conclusion,diagonal.conclusion,hopf,requested=goal) != goal
            or replay_source(bridge,hopf) is None):
        return ()
    premises = (SOURCE,lower.conclusion,diagonal.conclusion,hopf)
    return (GoalExpansion(cited_direct_sum_rule(goal,*premises[1:],bridge=bridge,proof_target=proof_target),premises),)


def verified_direct_sum(step, *, bridge, proof_target):
    if (not isinstance(step,ProofStep) or step.rule is not ProofRule.INFERENCE
            or step.conclusion != proof_target or len(step.premises) != 4
            or step.note is not None or step.foundational_reference is not None):
        return False
    options = expand_cited_direct_sum(step.conclusion,bridge=bridge,proof_target=proof_target)
    if len(options) != 1 or not same_rule(step.inference_rule,options[0].rule):
        return False
    matches = find_inference_matches_for_rule(options[0].rule,step.premises)
    return len(matches) == 1 and apply_inference_match(matches[0]).conclusion == step.conclusion
```

## `audit.py`

```python
"""Run isolated tests only against the reviewed R26 commit."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path(__file__).resolve().parent.name
HEAD = 'a92d23a5a406977a097ae7056357140b7a833990'
TESTS = (
    PACKAGE + '/tests/test_rule.py',
    'phase173_r4_r1_source_bound_56/tests/test_rule.py',
    'phase179_r3_hopf_splitting_public/tests/test_public.py',
    'phase179_r13_lemma514_public_source/tests/test_public.py',
)


def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT)


def require(condition,message):
    if not condition:
        raise RuntimeError(message)


def snapshot():
    return (git('status','--porcelain','-z'),git('diff','--binary','HEAD'),
            git('diff','--cached','--binary'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run',action='store_true')
    args = parser.parse_args()
    require(Path(os.fsdecode(git('rev-parse','--show-toplevel').strip())).resolve()==ROOT,'WRONG_ROOT')
    require(git('branch','--show-current').strip()==b'develop','DEVELOP_REQUIRED')
    require(git('rev-parse','HEAD').decode().strip()==git('rev-parse','origin/develop').decode().strip()==HEAD,
            'REVIEWED_HEAD_REQUIRED:'+HEAD)
    require(not git('status','--porcelain','--untracked-files=no'),'TRACKED_WORKTREE_NOT_CLEAN')
    require(not os.environ.get('PYTEST_ADDOPTS','').strip(),'PYTEST_ADDOPTS_REQUIRES_REVIEW')
    untracked = [os.fsdecode(p) for p in git('ls-files','--others','--exclude-standard','-z').split(b'\0') if p]
    require(all(p.startswith(PACKAGE+'/') for p in untracked),'UNRELATED_UNTRACKED_FILES')
    for p in (ROOT/PACKAGE).rglob('*.py'):
        compile(p.read_bytes(),str(p),'exec')
    require(all((ROOT/p).is_file() for p in TESTS),'FOCUSED_TEST_MISSING')
    before = snapshot()
    git('diff','--check')
    if args.dry_run:
        print('PHASE179_R27_GATE=PASS_PHASE179_R27_DRYRUN',flush=True)
        return 0
    for path in TESTS:
        print('PHASE179_R27_TEST_GROUP='+path,flush=True)
        subprocess.run([sys.executable,'-B','-m',
            'phase176_r3r46r1_prior_group_availability.pytest_runner',path],cwd=ROOT,check=True)
    require(snapshot()==before,'WORKTREE_CHANGED_DURING_TESTS')
    for key,value in (('TARGET_GIVEN_COUNT',0),('PRODUCTION_FILES_CHANGED',0),('NEW_MATH_RULES',1),
                      ('NEW_GIVEN_COUNT',0),('NEW_PUBLIC_RULES',0),('FULL_PYTEST','NOT_RUN')):
        print('PHASE179_R27_'+key+'='+str(value),flush=True)
    print('PHASE179_R27_GATE=PASS_PHASE179_R27_CITED_DIRECT_SUM_ISOLATED',flush=True)
    return 0


if __name__=='__main__':
    sys.exit(main())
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
    $arguments = @('-B', '-m', 'phase179_r27_cited_direct_sum_isolated.audit')
    if ($DryRun) { $arguments += '--dry-run' }
    & python @arguments
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
```

## `tests/test_rule.py`

```python
"""Independent replay using the actual R26 public source contexts."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase165_r3_recursive_search import _typed_reference_steps
from phase169_r10e4_ordered_db_prior.db_prior import admitted_prior_group_step, verified_db_step
from phase179_r1_source_first_audit import audit as r1
from phase179_r16_cited_short_exact_nonzero_isolated.rule import unique_cited
from phase179_r17_cited_short_exact_nonzero_public.tests.test_public import capture_public_result
from phase179_r27_cited_direct_sum_isolated.rule import (
    RULE_NAME, SOURCE, direct_sum_conclusion, direct_sum_inputs, expand_cited_direct_sum,
    replay_source, verified_direct_sum,
)
from proof import ProofRule, ProofStep, apply_inference_match, find_inference_matches_for_rule


@pytest.fixture(scope='module',params=((4,3),(8,7)))
def case(request):
    n,k = request.param
    with patch.object(r1,'TARGETS',((4,3),(8,7))):
        row,context,result = capture_public_result(n,k)
    active,target,provider = context['bridge'],context['goal'],context['expansion_provider']
    if n == 4:
        assert row['status'] == 'complete'
        assert row['web_key'] == 'generic-complete-proof'
        assert row['trust_verified'] and row['open_goal_count'] == 0
        assert result.conclusion == target
    else:
        # R26 permits both genuine incomplete search outcomes before R28.
        assert row['status'] in ('partial', 'search_failed')
        assert row['web_key'] == 'generic-partial-proof'
        assert not row['trust_verified'] and result.conclusion is None
    print(f"PHASE179_R27_N{n}_PUBLIC_BASELINE={row['status']}")
    assert row['target_given_count'] == 0 and not _typed_reference_steps(active,target)
    option, = expand_cited_direct_sum(target,bridge=active,proof_target=target)
    source,lower,diagonal,hopf = option.subgoals
    parents = (unique_cited(active,source),
               admitted_prior_group_step(lower.lhs,proof_target=target,bridge=active),
               admitted_prior_group_step(diagonal.lhs,proof_target=target,bridge=active),
               replay_source(active,hopf))
    assert all(p is not None for p in parents)
    match, = find_inference_matches_for_rule(option.rule,parents)
    step = apply_inference_match(match)
    return active,target,provider,option,parents,step


def test_real_cited_direct_sum(case):
    active,target,provider,option,parents,step = case
    assert step.conclusion == target and step.rule is ProofRule.INFERENCE
    assert step.premises == parents and verified_direct_sum(step,bridge=active,proof_target=target)
    assert all(verified_db_step(p,proof_target=target,bridge=active) for p in parents[1:3])
    assert parents[0].inference_rule.literature_reference.locator == 'Proposition 4.4'
    assert not any(o.rule.name == RULE_NAME for o in provider(target))
    assert admitted_prior_group_step(target.lhs,proof_target=target,bridge=active) is None
    print('PHASE179_R27_N'+str(target.lhs.sphere_dimension)+'_DIRECT_SUM_REPLAY=VERIFIED')


def test_wrong_dimensions_orders_and_generators(case):
    active,target,provider,option,parents,step = case
    free,finite = target.rhs.summands
    source,lower,diagonal,hopf = option.subgoals
    for altered in (replace(target,lhs=replace(target.lhs,group_dimension=target.lhs.group_dimension+1)),
                    replace(target,rhs=replace(target.rhs,summands=(finite,free))),
                    replace(target,rhs=replace(target.rhs,summands=(free,replace(finite,order=True)))),
                    replace(target,rhs=replace(target.rhs,summands=(free,replace(finite,order=finite.order*2)))),
                    replace(target,rhs=replace(target.rhs,summands=(free,replace(finite,generator=free.generator))))):
        assert not expand_cited_direct_sum(altered,bridge=active,proof_target=altered)
    assert direct_sum_conclusion(source,lower,diagonal,replace(hopf,rhs=free.generator),requested=target) is None
    assert direct_sum_inputs(target) is not None
    assert not expand_cited_direct_sum(target,bridge=active,proof_target=lower)


def test_missing_duplicate_citations(case):
    active,target,provider,option,parents,step = case
    hopf_leaf = parents[3] if parents[3].rule is ProofRule.GIVEN else parents[3].premises[0]
    for leaf in (parents[0],hopf_leaf):
        link, = [l for l in active.proof_links if l.step == leaf]
        for modified in (replace(active,proof_links=tuple(l for l in active.proof_links if l != link)),
                         replace(active,proof_links=active.proof_links+(link,))):
            assert not expand_cited_direct_sum(target,bridge=modified,proof_target=target)
            assert not verified_direct_sum(step,bridge=modified,proof_target=target)


def test_forged_or_missing_parents(case):
    active,target,provider,option,parents,step = case
    for i,p in enumerate(parents):
        for forged in (ProofStep(p.conclusion,(),ProofRule.GIVEN),replace(p,note='forged')):
            bad = parents[:i]+(forged,)+parents[i+1:]
            assert not find_inference_matches_for_rule(option.rule,bad)
            assert not verified_direct_sum(replace(step,premises=bad),bridge=active,proof_target=target)
        assert not find_inference_matches_for_rule(option.rule,parents[:i]+parents[i+1:])
    assert not verified_direct_sum(replace(step,rule=ProofRule.GIVEN),bridge=active,proof_target=target)
    assert not verified_direct_sum(replace(step,inference_rule=replace(step.inference_rule,description='forged')),
                                   bridge=active,proof_target=target)
```

## `README.md`

```markdown
# Phase 179 R27R1 — Cited direct sum (isolated)

This package adds a conditional direct-sum inference for the positive Hopf identity case of Toda Proposition 4.4. It requires a screened proposition, two strictly earlier exact database presentations, and a verified Hopf identity. No new source leaf or public provider is installed. The existing Lemma 5.4 extraction is reused for the historical control; the already registered Lemma 5.14 equality supplies the second case. The rule is intentionally restricted to one free and one finite cyclic summand, in that order, with a literal single suspension of the finite generator.

Run `run.ps1 -DryRun`, then `run.ps1` on the reviewed develop commit. The focused tests independently replay the rule in the captured public contexts for (4,3) and (8,7). They do not make the latter public proof complete. Full pytest is deferred to phase closeout. The integration tests must be executed in the repository; this distribution has only been syntax-checked outside it.

R27R1 corrects only the public-baseline fixture: the unconnected (8,7) case may be `partial` or `search_failed`, consistently with R26. Both require the incomplete Web key, no verified completion, and no conclusion. The inference, negative tests, and execution gate remain unchanged.
```

## `DESIGN_JA.md`

```markdown
# Phase 179 R27R1 独立実装

## 数学的契約
Proposition 4.4 の正の恒等生成元の場合を扱う。
$H(\alpha)=\iota_{2n-1}$、$\pi_{2n-2}^{n-1}=\mathbb Z/m\{\beta\}$、$\pi_{2n-1}^{2n-1}=\mathbb Z\{\iota_{2n-1}\}$ のとき、同命題の同型 $(b,c)\mapsto Eb+\alpha\circ c$ により $\pi_{2n-1}^{n}=\mathbb Z\{\alpha\}\oplus\mathbb Z/m\{E\beta\}$ を得る。恒等写像との合成と懸垂による生成元の移送を同型の適用に含める。

## 制限と検証
- 直和の順序は自由、有限。負符号・他の直和型は今回対象外。
- 証明目標の型から候補を構成し、二つの先行 DB を厳密に再照合する。目標 DB 自身は採用しない。
- Proposition 4.4 と Hopf 等式は実際の screened bridge の唯一の出典を要求する。既存の Lemma 5.4 抽出の再現も認める。新規 GIVEN は追加しない。
- n=4,8 の実際の公開探索文脈を捕捉して独立適用。公開 Provider を変更しない。
- R28 で公開接続と trust gate、R29 で Renderer を扱う。n=9 には変更しない。
- ローカル統合実行は未確認。限定 pytest の成功をもって R27 の判定を行う。

## R27R1 修正
R26 の未完成判定と整合させ、n=8 の公開探索状態は `partial` または `search_failed` のみ許容する。Web の未完成キー、信頼検証未完了、結論なしを併せて要求する。n=4 は完成・信頼検証・未解決 Goal なし・結論一致を要求する。直和規則と全負例テストは変更しない。
```
