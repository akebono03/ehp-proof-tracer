# Phase 179 R30 全コード

新規監査パッケージのみ。既存ファイルの変更なし。各 import・関数・テスト関数の全文。

## DESIGN_JA.md

````markdown
# Phase 179 R30 — σ-family 等式監査

## 目的

R29 完了後の HEAD `04c6d3136ac5686e5c5af76a9826e14f56d09299` を固定する。7-stem の最後の未完成群 $\pi_{16}^9=\mathbb Z/16\{\sigma_9\}$ について、既存の数学的規則と出典から等式をどこまで再現できるかを測定する。

R28 で完成した $\pi_{15}^8=\mathbb Z\{\sigma_8\}\oplus\mathbb Z/8\{E\sigma'\}$ を対照群とする。5 ProofStep・4 出典・信頼検証済みを確認する。

## 調査対象

- `phase169_r10d2_general_family_definition/family_citation.py`：出典付き定義、具体化、連続する生成元の像。
- `phase177_r5_general_suspension_equality_isolated/rule.py` と R6 public provider：GeneratorImage から懸垂等式への変換。
- `relation_rules.py`：等式の対称律・整数倍による保存・推移律。
- `phase174_r3_r5_finite_cyclic_extension/rule.py`：指数2の巡回群拡大。
- `phase179_r12_lemma514_source_isolated/source.py`：既存の Lemma 5.14 の型付き等式。
- `phase169_r10eq_r1_universal_stable_definition/definition.py`：安定範囲に限った別規則との差異。

採用 TeX の σ-family 定義は Lemma 5.14 の後の $\sigma_n:=E^{n-8}\sigma_8$（$n\geq8$）。既存の位置検証では定義の位置は 10450、Lemma 5.14 は 10400。原版照合を新たに行ったものではない。

## 測定方法

実際の Web 探索から得た screened bridge と provider を使用する。旧監査補助関数の測定対象 whitelist だけを一時的に変更する。探索・台帳・DB・信頼検証を差し替えない。対象群自身の DB 採用と GIVEN を拒否する。先行 DB の $\pi_{14}^7=\mathbb Z/8\{\sigma'\}$ は既存の採用条件で再検証する。

各段階の公開候補、実際の探索での訪問・採用、同一規則・同一順序の前提による候補再実行、および独立した既存規則による再実行を区別する。

1. 定義の具体化（8,9）。
2. GeneratorImage の導出。
3. $E\sigma_8=\sigma_9$ とその逆向き。
4. $2\sigma_9=2E\sigma_8$（整数倍の保存）。
5. $2\sigma_9=E^2\sigma'$（既存 Lemma 5.14 と推移律）。
6. 実際の探索で採用済みの指数2条件、先行 DB、上記等式から巡回群構造を再実行。
7. 既存の公開候補が巡回群構造を群等式へ変換できるかを測定する。

各再実行は実際の ProofStep を保持する。既存の型付き推論を再実行していない新たな GIVEN は作成しない。数学的前提を欠いた段階は未再現として記録する。再実行済みの証明木については、出典付き葉・先行 DB と全推論の一致を再検査する。これを公開証明の認証・完成とは扱わない。

## 完了条件

- n=8 の公開完成証明を維持する。
- n=9 の公開未完成状態と対象群自己参照の不在を確認する。
- 各段階の候補と再実行成否を JSON に保存する。
- 最初の不足接続を `FIRST_MISSING_PUBLIC_CONNECTION` として報告する。
- 限定 pytest がすべて成功し、追跡済みファイルに変更がない。

監査 PASS は測定の成功を意味する。等式の再現が未成功であっても、その理由を記録できれば監査として正常な結果である。`DOUBLE_EQUALITY_REPLAY_VERIFIED`、`CYCLIC_REPLAY_VERIFIED`、`ROOT_REPLAY_VERIFIED` は実測値であり、真とは事前に決めない。

## 境界

新規数学規則・GIVEN・公開 Provider・Renderer 変更なし。R31 で必要な最小限の探索接続を選択し、R32 で公開完成を検証する。全体 pytest は Phase の終了時だけ実施する。
````

## README.md

````markdown
# Phase 179 R30 — Stable Family Equality Audit

Read-only audit of the actual source-screened public search for `(n,k)=(9,7)`, with `(8,7)` as a completed control. This package does not install an inference, a provider, a source or a renderer. It measures the missing equality route and separately replays existing rules using actual linked source leaves. A replay is not a completed public search result.

Run from the repository root at commit `04c6d3136ac5686e5c5af76a9826e14f56d09299` on `develop`, with `origin/develop` synchronized and no unrelated worktree changes.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\phase179_r30_stable_family_equality_audit\run.ps1 -DryRun
powershell -NoProfile -ExecutionPolicy Bypass -File .\phase179_r30_stable_family_equality_audit\run.ps1
```

The audit checks HEAD, selected source files and focused tests. It writes measurement JSON and logs under `%LOCALAPPDATA%/EHPProofTracerAudit/phase179_r30_stable_family_equality_audit/attempt_*`, outside the repository. A missing source or replay connection is reported as such; the audit PASS indicates a successful measurement and passing focused tests, not a successful proof of n=9. No full pytest run is performed. See `DESIGN_JA.md` and `CODE_FULL_JA.md`.
````

## __init__.py

```python
"""Phase 179 R30: read-only stable-family equality audit."""
```

## audit.py

```python
"""Pinned R30 measurement and focused tests; no production installation."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path(__file__).resolve().parent.name
HEAD = '04c6d3136ac5686e5c5af76a9826e14f56d09299'
PINS = {
    'relation_rules.py': '0da057f35b7ebd51b31c247e04bc4b15b1dcff9e',
    'phase169_r10d2_general_family_definition/tests/test_r10d2_general_family.py': '3b1255e9942d95dae06d104df38ac750c201e452',
    'phase174_r3_r5_finite_cyclic_extension/tests/test_rule.py': '74a26df0cfbf6c02cec30f1eccef80eeeb057fe7',
    'phase177_r6_general_suspension_public/tests/test_public.py': '5da873f103314b83e751dae6e7d8b7c988984a66',
    'phase179_r29_common_direct_sum_renderer/tests/test_display.py': 'ba8ab0d0384597883b88e869884374d1cb31a026',
}
HEAD_CHECKED_PATHS = (
    'data/sphere.csv', 'sources/toda/Toda_05_2.tex',
    'phase163_r4_r94_output/manifest.json', 'proof.py',
    'phase165_r3_recursive_search.py', 'phase165_r52_r9_shared_math.py',
    'phase169_r10d2_general_family_definition/family_citation.py',
    'phase169_r10e4_ordered_db_prior/db_prior.py',
    'phase169_r10eq_r1_universal_stable_definition/definition.py',
    'phase174_r3_r5_finite_cyclic_extension/rule.py',
    'phase176_r3r48_cited_finite_delta_kernel/rule.py',
    'phase176_r3r46r1_prior_group_availability/pytest_runner.py',
    'phase177_r5_general_suspension_equality_isolated/rule.py',
    'phase177_r6_general_suspension_public/provider.py',
    'phase179_r12_lemma514_source_isolated/source.py',
    'phase179_r13_lemma514_public_source/tests/test_public.py',
    'phase179_r17_cited_short_exact_nonzero_public/tests/test_public.py',
    'phase179_r28_cited_direct_sum_public/tests/test_public.py',
)
TESTS = (
    PACKAGE + '/tests/test_audit.py',
    'phase169_r10d2_general_family_definition/tests/test_r10d2_general_family.py',
    'phase177_r6_general_suspension_public/tests/test_public.py',
    'phase174_r3_r5_finite_cyclic_extension/tests/test_rule.py',
    'phase179_r13_lemma514_public_source/tests/test_public.py',
    'phase179_r29_common_direct_sum_renderer/tests/test_display.py',
)


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def gt(*args):
    return git(*args).decode('utf-8').strip()


def emit(key, value):
    print('PHASE179_R30_' + key + '=' + str(value), flush=True)


def store(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def snapshot():
    return (git('status', '--porcelain', '-z'), git('diff', '--binary', 'HEAD'),
            git('diff', '--cached', '--binary'))


def normalize(data):
    return data.replace(b'\r\n', b'\n')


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
        require(gt('rev-parse', 'HEAD:' + path) == pin, 'COMMITTED_BLOB_CHANGED:' + path)
        require(normalize((ROOT / path).read_bytes()) == normalize(git('show', 'HEAD:' + path)),
                'WORKTREE_BLOB_CHANGED:' + path)
    for path in HEAD_CHECKED_PATHS:
        require(normalize((ROOT / path).read_bytes()) == normalize(git('show', 'HEAD:' + path)),
                'WORKTREE_BLOB_CHANGED:' + path)
    for path in (ROOT / PACKAGE).rglob('*.py'):
        compile(path.read_bytes(), str(path), 'exec')
    require(all((ROOT / path).is_file() for path in TESTS), 'FOCUSED_TEST_MISSING')
    git('diff', '--check')
    emit('HEAD', HEAD)
    emit('SOURCE_PINS', 'VERIFIED')


def run_focused(folder):
    records = []
    for i, test in enumerate(TESTS, 1):
        emit('TEST_GROUP', test)
        log = folder / f'focused_{i:02d}.txt'
        with log.open('w', encoding='utf-8') as stream:
            proc = subprocess.run([sys.executable,'-B','-m',
                'phase176_r3r46r1_prior_group_availability.pytest_runner',test],
                cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,timeout=600)
        print(log.read_text(encoding='utf-8',errors='replace'),flush=True)
        records.append({'test':test,'exit_code':proc.returncode,'log':str(log)})
        require(proc.returncode == 0,'FOCUSED_PYTEST_FAILED:'+test)
    return records


def observe(folder):
    from phase176_r3r46r1_prior_group_availability.pytest_runner import canonical_hopf_modules
    canonical_hopf_modules()
    from phase179_r30_stable_family_equality_audit.measurement import inspect_n8, inspect_n9
    control = inspect_n8()
    require(control['root_steps']==5 and control['public']['model_citation_count']==4,'N8_CONTROL_CHANGED')
    store(folder/'n8_control.json',control)
    emit('N8_CONTROL','VERIFIED_COMPLETE_5_STEPS_4_CITATIONS')
    report = inspect_n9()
    store(folder/'n9_measurement.json',report)
    for key in ('status','web_key','trust_verified','open_goal_count','target_given_count','proven_step_count','model_citation_count'):
        emit('N9_'+key.upper(),report['public'][key])
    for key,value in report['sources'].items():
        emit('SOURCE_'+key.upper(),json.dumps(value,ensure_ascii=False))
    for key,value in report['probes'].items():
        emit('PROBE_'+key,json.dumps(value,ensure_ascii=False))
    for key,value in report['stages'].items():
        emit('STAGE_'+key,json.dumps({k:v for k,v in value.items() if k!='tree'},ensure_ascii=False))
    for key in ('family_source_position','stable_range_definition_accepts_image','accepted_index_verified',
                'first_missing_public_connection','double_equality_replay_verified','cyclic_replay_verified','root_replay_verified'):
        emit(key.upper(),report[key])
    emit('REPLAY_IS_PUBLIC_PROOF','NO')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run',action='store_true')
    parser.add_argument('--measure',type=Path)
    args = parser.parse_args()
    if args.measure is not None:
        require(args.measure.is_dir(),'MEASUREMENT_DIRECTORY_REQUIRED')
        observe(args.measure)
        return 0
    base = Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir())/'EHPProofTracerAudit'/PACKAGE
    base.mkdir(parents=True,exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix='attempt_',dir=base))
    report = {'gate':'FAIL_PHASE179_R30','head':HEAD,'dry_run':args.dry_run,'full_pytest':'NOT_RUN'}
    try:
        before = snapshot()
        preflight()
        if args.dry_run:
            report['gate']='PASS_PHASE179_R30_DRYRUN'
        else:
            subprocess.run([sys.executable,'-B','-m',PACKAGE+'.audit','--measure',str(folder)],cwd=ROOT,check=True,timeout=600)
            report['measurement']=str(folder/'n9_measurement.json')
            report['focused']=run_focused(folder)
            report['gate']='PASS_PHASE179_R30_STABLE_FAMILY_EQUALITY_AUDIT'
        require(snapshot()==before,'AUDIT_CHANGED_REPOSITORY')
        git('diff','--check')
        for key in ('TRACKED_FILES_CHANGED','PRODUCTION_FILES_CHANGED','NEW_MATH_RULES','NEW_GIVEN_COUNT','NEW_PUBLIC_RULES'):
            emit(key,0)
    except Exception as exc:
        report.update(gate='FAIL_PHASE179_R30',error=repr(exc),traceback=traceback.format_exc())
        emit('ERROR',repr(exc))
    store(folder/'report.json',report)
    emit('REPORT',folder/'report.json')
    emit('FULL_PYTEST','NOT_RUN')
    emit('GATE',report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__=='__main__':
    sys.exit(main())
```

## measurement.py

```python
"""Read-only probes and explicit replays of already existing rules.

Nothing here is installed as a public provider. A successful replay is not a
public proof or a new GIVEN. Keep the original result and its open goals.
"""
from unittest.mock import patch

from expression import IteratedSuspension, Multiple, Suspension
from homotopy_groups import FiniteCyclicGroup, FreeCyclicGroup, DirectSumGroup, TodaIteratedSuspensionMap
from phase165_r12_r2_quotient_rules import CyclicStructureStatement
from phase165_r3_recursive_search import _typed_reference_steps
from phase169_r10d2_general_family_definition.family_citation import (
    CitedStableFamilyDefinition, canonical_member, expand_cited_stable_family,
    verified_source_positions,
)
from phase169_r10e4_ordered_db_prior.db_prior import (
    admitted_prior_group_step, exact_prior_database_result, verified_db_step,
)
from phase169_r10eq_r1_universal_stable_definition.definition import is_defined_stable_image
from phase174_r3_r5_finite_cyclic_extension.rule import (
    Toda48IndexTwoDoubleSuspensionStatement, expand_finite_index_two_cyclic_structure,
)
from phase176_r3r48_cited_finite_delta_kernel.rule import linked_cited_steps
from phase177_r5_general_suspension_equality_isolated.rule import (
    IMAGE_RULE, expand_suspension_image_equality, suspension_image_input,
)
from phase178_r1_k6_source_first_audit.audit import proof_tree, statement
from phase179_r1_source_first_audit import audit as r1
from phase179_r12_lemma514_source_isolated.source import canonical_lemma514
from phase179_r17_cited_short_exact_nonzero_public.tests.test_public import capture_public_result
from phase179_r28_cited_direct_sum_public.tests.test_public import verify_n8_public
from proof import ProofRule, ProofStep, Relation, RelationType, apply_inference_match, find_inference_matches_for_rule
from relation_rules import (
    equality_preserved_under_multiple_inference_rule, equality_symmetry_inference_rule,
    equality_transitivity_inference_rule,
)

CASES = ((8, 7), (9, 7))
FAMILY = CitedStableFamilyDefinition(9, 8, 7)
MEMBER_RULE = 'specialize cited stable-family definition'
FAMILY_RULE = 'consecutive cited stable-family instances imply generator image'
MULTIPLE_RULE = 'equality preserved under multiple'
SYMMETRY_RULE = 'equality symmetry'
TRANSITIVITY_RULE = 'equality transitivity'
CYCLIC_RULE = 'finite cyclic extension by an index-two injective image'


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def capture(n, k):
    require((n, k) in CASES, 'AUDIT_CASE_OUTSIDE_SCOPE')
    # Only the old audit helper's measurement whitelist is extended.
    with patch.object(r1, 'TARGETS', CASES):
        return capture_public_result(n, k)


def signature(options):
    return tuple((o.rule.name, o.subgoals) for o in options)


def exact_candidate(options, rule_name, subgoals):
    return any(name == rule_name and parents == subgoals
               for name, parents in signature(options))


def replay(rule, parents, goal):
    """Use first successful ordered match; never manufacture a proof leaf."""
    if any(not isinstance(p, ProofStep) for p in parents):
        return None
    for match in find_inference_matches_for_rule(rule, parents):
        if len(match.premises) != len(parents) or not all(a is b for a,b in zip(match.premises,parents)):
            continue
        step = apply_inference_match(match)
        if (step.rule is ProofRule.INFERENCE and type(step.conclusion) is type(goal)
                and step.conclusion == goal and step.premises == parents):
            return step
    return None


def replay_option(options, name, parents, goal):
    if any(not isinstance(p, ProofStep) for p in parents):
        return None
    required = tuple(p.conclusion for p in parents)
    for option in options:
        if option.rule.name == name and option.subgoals == required:
            step = replay(option.rule, parents, goal)
            if step is not None:
                return step
    return None


def source_record(bridge, claim):
    leaves = linked_cited_steps(bridge, claim)
    refs = []
    for leaf in leaves:
        for link in bridge.proof_links:
            if link.step is leaf:
                assertion = bridge.registry.assertion(link.assertion_id)
                ref = bridge.registry.reference(assertion.reference_id)
                refs.append({'assertion_id':link.assertion_id,'reference_id':assertion.reference_id,
                             'locator':ref.locator,'position':ref.publication_position})
    return (leaves[0] if len(leaves) == 1 else None,
            {'claim':statement(claim),'count':len(leaves),'references':refs})


def audit_ancestry(step, bridge, target):
    """Recheck the actual tree for audit only; no transferable certificate."""
    seen, active = set(), set()
    def visit(node):
        key = id(node)
        if key in active:
            return False
        if key in seen:
            return True
        active.add(key)
        try:
            if node.rule is ProofRule.GIVEN:
                valid = not node.premises and (verified_db_step(node, proof_target=target, bridge=bridge)
                         or any(s == node for s in linked_cited_steps(bridge,node.conclusion)))
            elif node.rule is ProofRule.INFERENCE and node.inference_rule is not None:
                valid = all(visit(p) for p in node.premises) and replay(node.inference_rule,node.premises,node.conclusion) is not None
            else:
                valid = False
            if valid:
                seen.add(key)
            return valid
        finally:
            active.remove(key)
    return visit(step)


def inspect_n8():
    row, context, result = capture(8,7)
    root = verify_n8_public(row,context,result)
    return {'public':row,'root_steps':len(proof_tree((root,))['nodes']),
            'root_tree':proof_tree((root,))}


def inspect_n9():
    row, context, result = capture(9,7)
    bridge, target, provider = context['bridge'], context['goal'], context['expansion_provider']
    require(target == exact_prior_database_result(9,7) and result.target == target.lhs,'TARGET_CHANGED')
    require(row['status'] in ('partial','search_failed') and row['web_key']=='generic-partial-proof'
            and not row['trust_verified'] and result.conclusion is None,'N9_BASELINE_CHANGED')
    require(row['target_given_count']==0 and not _typed_reference_steps(bridge,target)
            and admitted_prior_group_step(target.lhs,proof_target=target,bridge=bridge) is None,'TARGET_GIVEN_PRESENT')
    lower, mixed = exact_prior_database_result(7,7), exact_prior_database_result(8,7)
    require(type(target.rhs) is FiniteCyclicGroup and target.rhs.order==16
            and type(lower.rhs) is FiniteCyclicGroup and lower.rhs.order==8
            and type(mixed.rhs) is DirectSumGroup,'TARGET_PRESENTATION_CHANGED')
    free, = [s for s in mixed.rhs.summands if type(s) is FreeCyclicGroup]
    hopf, literal = canonical_lemma514()[:2]
    eq = Relation(Suspension(free.generator),target.rhs.generator,RelationType.EQUALITY)
    reverse = Relation(eq.rhs,eq.lhs,RelationType.EQUALITY)
    alias = Relation(Multiple(2,reverse.lhs),Multiple(2,reverse.rhs),RelationType.EQUALITY)
    named = Relation(alias.lhs,literal.rhs,RelationType.EQUALITY)
    require(literal.lhs==alias.rhs and literal.rhs==IteratedSuspension(lower.rhs.generator,2)
            and hopf.lhs.expression==free.generator,'LITERAL_SOURCE_MISMATCH')
    image = suspension_image_input(eq)
    member8, member9 = canonical_member(FAMILY,8),canonical_member(FAMILY,9)
    require(image is not None and member8 is not None and member9 is not None,'FAMILY_INPUT_MISSING')
    require(member8.suspension_exponent==0 and member9.suspension_exponent==1,'MEMBER_EXPONENT_CHANGED')
    index = Toda48IndexTwoDoubleSuspensionStatement(TodaIteratedSuspensionMap(2,lower.lhs,target.lhs))
    cyclic = CyclicStructureStatement(target.lhs,target.rhs.generator,16)
    goals = {'SOURCE':FAMILY,'MEMBER8':member8,'MEMBER9':member9,'IMAGE':image,
             'EQUALITY':eq,'REVERSE':reverse,'DOUBLE_ALIAS':alias,
             'DOUBLE_ALIAS_REVERSE':Relation(alias.rhs,alias.lhs,RelationType.EQUALITY),
             'DOUBLE_LITERAL':literal,'DOUBLE_NAMED':named,
             'DOUBLE_NAMED_REVERSE':Relation(named.rhs,named.lhs,RelationType.EQUALITY),
             'INDEX_TWO':index,'PRIOR':lower,'CYCLIC':cyclic,'ROOT':target}
    options = {key:tuple(provider(goal)) for key,goal in goals.items()}
    probes = {}
    for key,goal in goals.items():
        probes[key] = {'goal':statement(goal),'candidates':[{'rule':o.rule.name,'subgoals':[statement(g) for g in o.subgoals]} for o in options[key]],
                       'accepted_in_public_search':any(s.conclusion==goal for s in result.proven_steps),
                       'observed_in_public_search':any(c['goal']==statement(goal) for c in row['provider_calls']),
                       'exact_cited_count':len(_typed_reference_steps(bridge,goal))}
    family_leaf, family_report = source_record(bridge,FAMILY)
    literal_leaf, literal_report = source_record(bridge,literal)
    source_positions = dict(verified_source_positions())
    require(source_positions.get(9)==10450,'FAMILY_SOURCE_POSITION_CHANGED')
    if family_leaf is not None:
        require(len(family_report['references'])==1 and family_report['references'][0]['position']==source_positions[9],
                'SCREENED_FAMILY_POSITION_MISMATCH')
    if literal_leaf is not None:
        require(len(literal_report['references'])==1 and literal_report['references'][0]['locator']=='Lemma 5.14'
                and literal_report['references'][0]['position']==10400,'SCREENED_LEMMA514_POSITION_MISMATCH')
    prior = admitted_prior_group_step(lower.lhs,proof_target=target,bridge=bridge)
    require(prior is not None and prior.conclusion==lower and verified_db_step(prior,proof_target=target,bridge=bridge),'LOWER_DB_NOT_VERIFIED')
    accepted_index = next((s for s in result.proven_steps if s.conclusion==index and s.rule is ProofRule.INFERENCE),None)
    steps = {'SOURCE':family_leaf,'DOUBLE_LITERAL':literal_leaf,'INDEX_TWO':accepted_index,'PRIOR':prior}
    stages = {}

    def record(key, name, parent_keys, isolated_options=None, rule=None):
        parents = tuple(steps.get(k) for k in parent_keys)
        subgoals = tuple(goals[k] for k in parent_keys)
        public = exact_candidate(options[key],name,subgoals)
        from_public = replay_option(options[key],name,parents,goals[key])
        if rule is not None:
            isolated = replay(rule,parents,goals[key])
        else:
            isolated = replay_option(isolated_options or (),name,parents,goals[key])
        step = from_public if from_public is not None else isolated
        steps[key] = step
        valid = step is not None and audit_ancestry(step,bridge,target)
        require(step is None or valid,'REPLAY_ANCESTRY_REJECTED:'+key)
        stages[key] = {'rule':name,'public_exact_candidate':public,
                       'public_candidate_replay':from_public is not None,
                       'existing_rule_replay':isolated is not None,
                       'verified_replay':valid,
                       'missing_parent_keys':[k for k,p in zip(parent_keys,parents) if p is None],
                       'tree':proof_tree((step,)) if valid else None}

    available = (FAMILY,) if family_leaf is not None else ()
    for key in ('MEMBER8','MEMBER9'):
        record(key,MEMBER_RULE,('SOURCE',),expand_cited_stable_family(goals[key],available))
    record('IMAGE',FAMILY_RULE,('MEMBER8','MEMBER9'),expand_cited_stable_family(image,available))
    record('EQUALITY',IMAGE_RULE,('IMAGE',),expand_suspension_image_equality(eq))
    record('REVERSE',SYMMETRY_RULE,('EQUALITY',),rule=equality_symmetry_inference_rule())
    record('DOUBLE_ALIAS',MULTIPLE_RULE,('REVERSE',),rule=equality_preserved_under_multiple_inference_rule(2))
    record('DOUBLE_NAMED',TRANSITIVITY_RULE,('DOUBLE_ALIAS','DOUBLE_LITERAL'),rule=equality_transitivity_inference_rule())
    record('CYCLIC',CYCLIC_RULE,('INDEX_TWO','PRIOR','DOUBLE_NAMED'),expand_finite_index_two_cyclic_structure(cyclic))
    # Inspect the public root conversion without declaring a new complete result.
    record('ROOT','finite cyclic structure gives group relation',('CYCLIC',))
    return {'public':row,'probes':probes,'sources':{'family':family_report,'literal':literal_report},
            'family_source_position':source_positions[9],
            'stable_range_definition_accepts_image':is_defined_stable_image(image),
            'accepted_index_verified':accepted_index is not None and audit_ancestry(accepted_index,bridge,target),
            'stages':stages,'first_missing_public_connection':next((k for k,v in stages.items() if not v['public_exact_candidate']),None),
            'double_equality_replay_verified':stages['DOUBLE_NAMED']['verified_replay'],
            'cyclic_replay_verified':stages['CYCLIC']['verified_replay'],
            'root_replay_verified':stages['ROOT']['verified_replay']}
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
    $arguments = @('-B', '-m', 'phase179_r30_stable_family_equality_audit.audit')
    if ($DryRun) { $arguments += '--dry-run' }
    & python @arguments
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
```

## tests/test_audit.py

```python
"""Audit contract and real screened proof replays, never a new public route."""
from types import SimpleNamespace

from phase179_r30_stable_family_equality_audit.audit import HEAD, PINS, TESTS, normalize
from phase179_r30_stable_family_equality_audit.measurement import (
    CASES, exact_candidate, inspect_n9, replay, signature,
)
from expression import HomotopyElement, Multiple
from proof import ProofRule, ProofStep, Relation, RelationType
from relation_rules import equality_preserved_under_multiple_inference_rule


def test_scope():
    assert CASES==((8,7),(9,7)) and len(HEAD)==40
    assert all(len(pin)==40 for pin in PINS.values())
    assert len(set(TESTS))==len(TESTS) and all('/tests/' in path for path in TESTS)
    assert normalize(b'a\r\nb\r\n')==b'a\nb\n'
    assert normalize(b'a\rb')==b'a\rb'


def test_exact_candidate_and_order():
    a=SimpleNamespace(rule=SimpleNamespace(name='first'),subgoals=('a','b'))
    b=SimpleNamespace(rule=SimpleNamespace(name='second'),subgoals=('b','a'))
    assert signature((a,b))==(('first',('a','b')),('second',('b','a')))
    assert exact_candidate((a,b),'first',('a','b'))
    assert not exact_candidate((a,b),'first',('b','a'))
    assert not exact_candidate((),'first',('a','b'))


def test_replay_uses_exact_conclusion_and_real_parents():
    # Synthetic algebra fixture only, not a source or proof of a sphere group.
    a,b=HomotopyElement('a',3,6,3),HomotopyElement('b',3,6,3)
    parent=ProofStep(Relation(a,b,RelationType.EQUALITY),(),ProofRule.GIVEN)
    rule=equality_preserved_under_multiple_inference_rule(2)
    wanted=Relation(Multiple(2,a),Multiple(2,b),RelationType.EQUALITY)
    step=replay(rule,(parent,),wanted)
    assert step is not None and step.premises[0] is parent
    assert replay(rule,(None,),wanted) is None
    assert replay(rule,(parent,),Relation(Multiple(3,a),Multiple(3,b),RelationType.EQUALITY)) is None


def test_actual_source_first_measurement():
    report=inspect_n9()
    assert report['public']['target_given_count']==0
    assert report['public']['status'] in ('partial','search_failed')
    assert report['family_source_position']==10450
    assert set(report['stages'])=={'MEMBER8','MEMBER9','IMAGE','EQUALITY','REVERSE','DOUBLE_ALIAS','DOUBLE_NAMED','CYCLIC','ROOT'}
    for stage in report['stages'].values():
        assert type(stage['public_exact_candidate']) is bool
        assert type(stage['verified_replay']) is bool
        assert (stage['tree'] is not None)==stage['verified_replay']
    assert report['double_equality_replay_verified']==report['stages']['DOUBLE_NAMED']['verified_replay']
    assert report['cyclic_replay_verified']==report['stages']['CYCLIC']['verified_replay']
    assert report['root_replay_verified']==report['stages']['ROOT']['verified_replay']
```
