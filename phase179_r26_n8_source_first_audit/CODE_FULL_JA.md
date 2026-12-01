# Phase 179 R26 — 全追加コード・監査文書

既存ファイルの変更はありません。以下は新規監査パッケージの全文です。

## `phase179_r26_n8_source_first_audit/AUDIT_PLAN_JA.md`

````markdown
# Phase 179 R26 — Source-first 監査

## 範囲

- $(4,3)$ と $(7,7)$：完成済み対照の公開 Proof Tree と root rule。
- $(8,7)$：未完成直和目標、型付き出典、先行 DB、懸垂単射性、H の全射性。
- $(9,7)$：安定接続の未完成目標、(4.8)、生成元記法、倍元等式。
- 本番変更、既存テスト変更、新規数学規則、新規 GIVEN、公開 Provider 変更は全て 0。

## 数学的な候補経路

Proposition 4.4 の仮定 $H(\alpha)=\pm\iota_{2n-1}$ は Lemma 5.14 の $H(\sigma_8)=\iota_{15}$ によって満たされる。(5.15) はこの特殊化。

$$
\pi_{14}^{7}\oplus\pi_{15}^{15}\xrightarrow{\cong}\pi_{15}^{8},\qquad
(a,b)\mapsto Ea+\sigma_8\circ b.
$$

先行群 $\pi_{14}^7=\mathbb Z/8\{\sigma'\}$ と $\pi_{15}^{15}=\mathbb Z\{\iota_{15}\}$ から、生成元の像を確認して直和表示を決定できる。一般の Hopf fibration の写像を無条件に $\sigma_8$ と同一視しない。

Phase 173 の `source_bound_toda56_rule` は n=4, k=3, 位数4, 特定生成元に限定されている。一般化された core も n=4 限定。既存の型付き Proposition 4.4 と一般同型移送を利用できるか監査し、必要な一般化のみ後続で実装する。

## 安定接続

既存 (4.8) ルートは $E^2:\pi_{14}^7\hookrightarrow\pi_{16}^9$ と指数2を導く。Lemma 5.14 の $2E\sigma_8=E^2\sigma'$ と、Lemma 5.14 の直後の定義 $\sigma_n=E^{n-8}\sigma_8$ から $E\sigma_8=\sigma_9$ を導く。後者は n=8 が安定範囲でないため、安定範囲に限定された名称規則を無条件に拡張しない。必要ならこの定義の型付き登録・既存等式規則との接続を別工程で扱う。H の全射性が実際の成功経路の必須条件かは候補順序と実測により区別する。

## 出典注意

採用済み `Toda_05_2.tex` の Lemma 5.14 直後には n≥8 と安定巡回群の記述がある一方、直後に n=8 を例外扱いしている。また Proposition 5.15 の n=8 の第2成分が `\mathbb Z` と転記されている。(5.15) と下位群からは位数8の成分となる。原版は未照合。R26 では訂正せず、出典誤記疑いとして記録し、対象群の結論を直接 GIVEN にしない。CSV の H の出典表記にも Lemma 5.13 と Lemma 5.14 の不一致があるため、実際の型付き出典を用いる。

## 監査完了条件

全4ケースの実測・公開候補列・出典・先行 DB 判定・別途 E 単射性再生・限定 pytest を記録し、既存ファイルが不変であること。候補が存在することと実際の公開探索が採用したことを区別する。全体 pytest は Phase 終了時のみ。
````

## `phase179_r26_n8_source_first_audit/README.md`

````markdown
# Phase 179 R26 — n=8 Source-first Audit

Reviewed develop HEAD: `1612d09cd94c9a5fc580b8364f144f923de51f0d`.

Read-only measurements of (n,k)=(4,3), (7,7), (8,7), and (9,7). The former two are completed controls; the latter two are the pending nonstable target and stable-boundary comparison. No production code, source text, existing test, mathematical rule, GIVEN, public provider or renderer is changed. No full pytest run.

The R1 observation helper's audit-only whitelist is temporarily expanded so that its existing actual public route and trust measurement can be reused. Direct provider probes are separate from the observed DFS. Earlier DB admission is measured, not silently turned into an accepted public step. The cited E-injectivity replay is kept outside the public result. The runner refuses unexpected baseline changes rather than claiming a new completion.

Run `run.ps1 -DryRun` and then `run.ps1` from a clean reviewed develop checkout. Each case and focused test file is run in a separate Python process. Reports are stored outside the repository in `%LOCALAPPDATA%/EHPProofTracerAudit/phase179_r26_n8_source_first_audit/attempt_*` (temporary directory fallback).

Expected gates: `PASS_PHASE179_R26_DRYRUN`, `PASS_PHASE179_R26_N8_SOURCE_FIRST_AUDIT`. These are audit gates only. An audit PASS is not a new mathematical proof.

The package was syntax-checked and its audit-only unit tests were run in isolation. The real repository-integrated measurements and focused regression tests must be executed in the reviewed local checkout.
````

## `phase179_r26_n8_source_first_audit/__init__.py`

````python
"""Phase 179 R26 read-only audit package."""
````

## `phase179_r26_n8_source_first_audit/audit.py`

````python
"""Read-only public search and source-first frontier audit; no proof installation."""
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

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path(__file__).resolve().parent.name
HEAD = '1612d09cd94c9a5fc580b8364f144f923de51f0d'
CASES = ((4, 3), (7, 7), (8, 7), (9, 7))
PINS = {
    'data/sphere.csv': 'b7e98a4469e0dcf2c5ea16691a7225951fd36395',
    'sources/toda/Toda_04_2.tex': '4d0c32b196f4bd51c04650dd26b0fd7133b6d4f7',
    'sources/toda/Toda_05_2.tex': '579661138928499ba04a51327f686d9b971b5314',
    'phase165_r52_r9_shared_math.py': '96be04c87bb8ff0b12daf57c0b27e855a30a66cd',
    'phase165_r55_nk_only_goal.py': 'e436879f578148fe5c30f5a34974bea3425108b2',
    'phase169_r10eq_r1_universal_stable_definition/definition.py': '0c74d121419b6755e947a367d7de465d81193174',
    'phase171_r2j_r2_cyclic_hopf_surjective/source.py': 'ebe53bc49872bd12b8c6eb0649e853726d7d45fe',
    'phase173_r4_r1_public_connection/route.py': 'fa79655aa24a88d5e7dd46d8c7a00ae04aeb15d4',
    'phase173_r4_r1_source_bound_56/rule.py': 'e9921f6ae5c575e86ec4b7647133382ec613fb5f',
    'phase173_r4_r1_source_bound_56/tests/test_rule.py': '6213374d6084a5ed61c4050e703736dee2a89b1c',
    'phase174_r3_r6_r2_prop44_lemma54/source.py': '0f4a020a9f571bbfa17e7d5210e7e7cc192875c2',
    'phase174_r3_r5_finite_cyclic_extension/rule.py': '875c56675d480b04aac808d11818b7efe0b8bd23',
    'phase174_r3_r5_finite_cyclic_extension/tests/test_rule.py': '74a26df0cfbf6c02cec30f1eccef80eeeb057fe7',
    'phase176_r3r46r1_prior_group_availability/pytest_runner.py': 'd1837d266f4a288dacc7ccbfa70671f537600b76',
    'phase177_r6_general_suspension_public/provider.py': 'd996b74261f3bd6cc439cb6baaf70579b8435bc9',
    'phase179_r1_source_first_audit/audit.py': '8bc6a616e466803836623fd20b5a5a9f4b9ae201',
    'phase179_r2_hopf_splitting_injectivity_isolated/rule.py': '0a2e085ddbfbba182791719f608ad12eada2351b',
    'phase179_r3_hopf_splitting_public/tests/test_public.py': '89d268d6921d1729716f5f2bf1f924ae8ef37cf8',
    'phase179_r12_lemma514_source_isolated/source.py': '474bc8e3a23b3fa7b1bd3a8843a9f86549b6748c',
    'phase179_r13_lemma514_public_source/tests/test_public.py': '30bc8336a3e62b82c9bc121cd79b356a7968273d',
    'phase179_r17_cited_short_exact_nonzero_public/tests/test_public.py': 'aa9d2033606a8224639218eb56620170ed58c4f0',
    'phase179_r25_concise_full_order_renderer/tests/test_display.py': '8ab5ab5664213f643b32a51166fb3f7a818d4e52',
}
HEAD_CHECKED_PATHS = (
    'phase169_r10e4_ordered_db_prior/db_prior.py',
)
TESTS = (
    PACKAGE + '/tests/test_audit.py',
    'phase173_r4_r1_source_bound_56/tests/test_rule.py',
    'phase179_r3_hopf_splitting_public/tests/test_public.py',
    'phase179_r13_lemma514_public_source/tests/test_public.py',
    'phase174_r3_r5_finite_cyclic_extension/tests/test_rule.py',
    'phase179_r25_concise_full_order_renderer/tests/test_display.py',
)


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def gt(*args):
    return git(*args).decode('utf-8').strip()


def emit(key, value):
    print('PHASE179_R26_' + key + '=' + str(value), flush=True)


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


def options_record(goal, provider, statement):
    options = tuple(provider(goal))
    return {'goal': statement(goal), 'candidate_count': len(options),
            'candidates': [{'rule': item.rule.name,
                            'subgoals': [statement(g) for g in item.subgoals]}
                           for item in options]}


def root_ancestry(result, target):
    from proof import ProofRule
    roots = [s for s in result.proven_steps if s.conclusion == target]
    if result.conclusion != target:
        return None
    require(len(roots) == 1 and roots[0].rule is ProofRule.INFERENCE, 'ROOT_NOT_UNIQUE_INFERENCE')
    accepted = {id(s) for s in result.proven_steps}
    seen = set()
    nodes = []

    def visit(step):
        if id(step) in seen:
            return
        require(id(step) in accepted, 'ROOT_ANCESTOR_NOT_ACCEPTED')
        seen.add(id(step))
        nodes.append(step)
        for parent in step.premises:
            visit(parent)

    visit(roots[0])
    from phase178_r1_k6_source_first_audit.audit import proof_tree
    return {'count': len(nodes), 'root_rule': roots[0].inference_rule.name,
            'tree': proof_tree((roots[0],))}


def inspect_case(n, k, folder):
    from expression import IteratedSuspension, Multiple, Suspension
    from homotopy_groups import (DirectSumGroup, FiniteCyclicGroup, FreeCyclicGroup,
        TodaSuspensionMap, TodaHopfInvariantMap, TodaIteratedSuspensionMap)
    from phase165_r14_r6_generic_iso import GeneratorImage, MapInjective, MapSurjective
    from phase165_r3_recursive_search import _typed_reference_steps
    from phase165_r52_r27_r5_literature import TodaProp44UniversalStatement
    from phase165_r12_r2_quotient_rules import CyclicStructureStatement
    from phase169_r10e4_ordered_db_prior.db_prior import (admitted_prior_group_step,
        exact_prior_database_result, verified_db_step, precedes_db_goal)
    from phase169_r10eq_r1_universal_stable_definition.definition import is_defined_stable_image
    from phase174_r3_r5_finite_cyclic_extension.rule import Toda48IndexTwoDoubleSuspensionStatement
    from phase176_r3r48_cited_finite_delta_kernel.rule import linked_cited_steps
    from phase178_r1_k6_source_first_audit.audit import statement, proof_tree
    from phase179_r1_source_first_audit import audit as r1
    from phase179_r2_hopf_splitting_injectivity_isolated.rule import (SOURCE,
        RULE_NAME, screened_splitting_steps)
    from phase179_r12_lemma514_source_isolated.source import canonical_lemma514
    from phase179_r17_cited_short_exact_nonzero_public.tests.test_public import capture_public_result
    from proof import ProofRule, Relation, RelationType, apply_inference_match, find_inference_matches_for_rule

    require((n,k) in CASES, 'AUDIT_CASE_OUTSIDE_SCOPE')
    # Expand only the old audit helper's measurement whitelist. Production
    # bridge/provider, source order, search and trust verification are untouched.
    with patch.object(r1, 'TARGETS', CASES):
        row, context, result = capture_public_result(n, k)
    store(folder / f'n{n}_k{k}_public.json', row)
    active, target, provider = context['bridge'], context['goal'], context['expansion_provider']
    require(target == exact_prior_database_result(n,k), 'REGISTERED_TARGET_MISMATCH')
    require(row['target_given_count'] == 0 and not _typed_reference_steps(active, target), 'TARGET_GIVEN_PRESENT')
    require(admitted_prior_group_step(target.lhs, proof_target=target, bridge=active) is None, 'SELF_DB_ADMITTED')
    require(result.target == target.lhs, 'SEARCH_TARGET_MISMATCH')
    ancestry = root_ancestry(result, target)
    if (n,k) in ((4,3),(7,7)):
        require(row['status'] == 'complete' and row['web_key'] == 'generic-complete-proof'
                and row['trust_verified'] and row['open_goal_count'] == 0 and ancestry is not None,
                'COMPLETED_CONTROL_REGRESSION')
    else:
        require(row['status'] in ('partial','search_failed') and row['web_key'] == 'generic-partial-proof'
                and not row['trust_verified'] and result.conclusion is None,
                'REVIEWED_PENDING_BASELINE_CHANGED')
    label = f'N{n}_K{k}'
    for key in ('status','web_key','trust_verified','open_goal_count','target_given_count','proven_step_count','model_citation_count'):
        emit(label + '_' + key.upper(), row[key])
    if ancestry:
        emit(label + '_ROOT_RULE', ancestry['root_rule'])
        emit(label + '_ROOT_STEPS', ancestry['count'])
    for item in row['frontier']:
        emit(label + '_FRONTIER', json.dumps(item, ensure_ascii=False))

    goals = {'ROOT': target}
    prior_reports = {}
    source_reports = {}
    independent_replay = None
    if (n,k) in ((8,7),(9,7)):
        lower = exact_prior_database_result(7,7)
        diagonal = exact_prior_database_result(15,0)
        mixed = exact_prior_database_result(8,7)
        require(type(lower.rhs) is FiniteCyclicGroup and lower.rhs.order == 8, 'LOWER_SHAPE')
        require(type(diagonal.rhs) is FreeCyclicGroup and type(mixed.rhs) is DirectSumGroup, 'DIAGONAL_OR_MIXED_SHAPE')
        free, = [p for p in mixed.rhs.summands if type(p) is FreeCyclicGroup]
        finite, = [p for p in mixed.rhs.summands if type(p) is FiniteCyclicGroup]
        require(finite.order == 8 and finite.generator in (Suspension(lower.rhs.generator), IteratedSuspension(lower.rhs.generator,1)), 'MIXED_GENERATOR_SHAPE')
        hopf_eq, doubled_eq = canonical_lemma514()[:2]
        require(hopf_eq.lhs.expression == free.generator and hopf_eq.rhs == diagonal.rhs.generator, 'HOPF_IDENTITY_SHAPE')
        E = TodaSuspensionMap(lower.lhs, mixed.lhs)
        H = TodaHopfInvariantMap(mixed.lhs, diagonal.lhs)
        injection = MapInjective(E)
        goals.update(LOWER=lower, DIAGONAL=diagonal, E_INJECTIVE=injection,
                     E_GENERATOR_IMAGE=GeneratorImage(E, lower.rhs.generator, finite.generator),
                     H_SURJECTIVE=MapSurjective(H), H_EQUALITY=hopf_eq,
                     H_GENERATOR_IMAGE=GeneratorImage(H, free.generator, diagonal.rhs.generator),
                     PROP44= TodaProp44UniversalStatement(), SPLITTING=SOURCE)
        for key, relation in (('LOWER',lower),('DIAGONAL',diagonal),('MIXED',mixed)):
            step = admitted_prior_group_step(relation.lhs, proof_target=target, bridge=active)
            coords = (relation.lhs.sphere_dimension, relation.lhs.group_dimension-relation.lhs.sphere_dimension)
            verified = step is not None and verified_db_step(step, proof_target=target, bridge=active)
            require(step is None or (verified and step.conclusion == relation), 'PRIOR_NOT_VERIFIED:'+key)
            prior_reports[key] = {'goal': statement(relation), 'precedes': precedes_db_goal(*coords,n,k),
                                  'admitted': step is not None, 'verified': verified}
            emit(label+'_DB_'+key, json.dumps(prior_reports[key], ensure_ascii=False))
        for key, claim in (('PROP44',TodaProp44UniversalStatement()),('SPLITTING',SOURCE),
                           ('H_EQUALITY',hopf_eq),('DOUBLE_EQUALITY',doubled_eq)):
            leaves = linked_cited_steps(active, claim)
            source_reports[key] = {'goal': statement(claim), 'linked_count': len(leaves),
                'locators': [s.inference_rule.literature_reference.locator for s in leaves]}
            emit(label+'_SOURCE_'+key, json.dumps(source_reports[key], ensure_ascii=False))
        if n == 8:
            leaves = screened_splitting_steps(active)
            matches = [o for o in provider(injection) if o.rule.name == RULE_NAME and o.subgoals == (SOURCE,)]
            if len(leaves) == len(matches) == 1:
                match, = find_inference_matches_for_rule(matches[0].rule, leaves)
                derived = apply_inference_match(match)
                require(derived.rule is ProofRule.INFERENCE and derived.conclusion == injection
                        and derived.premises == leaves, 'SPLITTING_INJECTION_REPLAY_FAILED')
                independent_replay = proof_tree((derived,))
                emit(label+'_E_INJECTIVITY_REPLAY', 'VERIFIED_SEPARATE_FROM_PUBLIC_SEARCH')
            else:
                emit(label+'_E_INJECTIVITY_REPLAY', 'NOT_AVAILABLE_IN_SCREENED_CONTEXT')
        else:
            sigma9 = target.rhs.generator
            E2 = TodaIteratedSuspensionMap(2, lower.lhs, target.lhs)
            E89 = TodaSuspensionMap(mixed.lhs, target.lhs)
            eq = Relation(Suspension(free.generator), sigma9, RelationType.EQUALITY)
            image = GeneratorImage(E89, free.generator, sigma9)
            goals.update(CYCLIC_STRUCTURE=CyclicStructureStatement(target.lhs,sigma9,16),
                         INDEX_TWO=Toda48IndexTwoDoubleSuspensionStatement(E2),
                         E_SIGMA8_EQUALITY=eq, E_SIGMA8_IMAGE=image,
                         DOUBLE_LITERAL=doubled_eq,
                         DOUBLE_NAMED=Relation(Multiple(2,sigma9),doubled_eq.rhs,RelationType.EQUALITY),
                         DOUBLE_ALIAS=Relation(Multiple(2,sigma9),doubled_eq.lhs,RelationType.EQUALITY),
                         DOUBLE_ALIAS_REVERSE=Relation(doubled_eq.lhs,Multiple(2,sigma9),RelationType.EQUALITY))
            emit(label+'_STABLE_DEFINITION_ADMITS_E_SIGMA8', is_defined_stable_image(image))
    probes = {}
    for key, goal in goals.items():
        record = options_record(goal, provider, statement)
        record['exact_cited_step_count'] = len(_typed_reference_steps(active,goal))
        record['accepted_in_actual_search'] = any(s.conclusion == goal for s in result.proven_steps)
        record['observed_in_actual_search'] = any(c['goal'] == record['goal'] for c in row['provider_calls'])
        probes[key] = record
        emit(label+'_PROBE_'+key,json.dumps(record,ensure_ascii=False))
    report = {'public':row,'root_ancestry':ancestry,'provider_probes':probes,
              'prior_admission':prior_reports,'screened_sources':source_reports,
              'separate_injectivity_replay':independent_replay}
    store(folder / f'n{n}_k{k}_measurement.json', report)
    return report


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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run',action='store_true')
    parser.add_argument('--worker',nargs=2,type=int)
    parser.add_argument('--output',type=Path)
    args = parser.parse_args()
    if args.worker is not None:
        require(args.output is not None and args.output.is_dir(),'WORKER_OUTPUT_REQUIRED')
        from phase176_r3r46r1_prior_group_availability.pytest_runner import canonical_hopf_modules
        canonical_hopf_modules()
        inspect_case(*args.worker,args.output)
        return 0
    base = Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir()) / 'EHPProofTracerAudit' / PACKAGE
    base.mkdir(parents=True,exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix='attempt_',dir=base))
    report = {'gate':'FAIL_PHASE179_R26','head':HEAD,'dry_run':args.dry_run,'full_pytest':'NOT_RUN'}
    try:
        before = snapshot()
        preflight()
        if args.dry_run:
            report['gate'] = 'PASS_PHASE179_R26_DRYRUN'
        else:
            report['measurements'] = {}
            for n,k in CASES:
                emit('CASE_START',f'{n},{k}')
                subprocess.run([sys.executable,'-B','-m',PACKAGE+'.audit','--worker',str(n),str(k),'--output',str(folder)],cwd=ROOT,check=True,timeout=600)
                report['measurements'][f'{n},{k}'] = str(folder / f'n{n}_k{k}_measurement.json')
            report['focused'] = run_focused(folder)
            report['gate'] = 'PASS_PHASE179_R26_N8_SOURCE_FIRST_AUDIT'
        require(snapshot() == before,'AUDIT_CHANGED_REPOSITORY')
        git('diff','--check')
        for key in ('TRACKED_FILES_CHANGED','PRODUCTION_FILES_CHANGED','NEW_MATH_RULES','NEW_GIVEN_COUNT','NEW_PUBLIC_RULES'):
            emit(key,0)
    except Exception as exc:
        report.update(gate='FAIL_PHASE179_R26',error=repr(exc),traceback=traceback.format_exc())
        emit('ERROR',repr(exc))
    store(folder / 'report.json',report)
    emit('REPORT',folder / 'report.json')
    emit('FULL_PYTEST','NOT_RUN')
    emit('GATE',report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__ == '__main__':
    raise SystemExit(main())
````

## `phase179_r26_n8_source_first_audit/run.ps1`

````powershell
param([switch]$DryRun)
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path -Parent $PSScriptRoot)
try {
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $env:PYTHONUTF8 = '1'
    $env:PYTHONIOENCODING = 'utf-8'
    $arguments = @('-B', '-m', 'phase179_r26_n8_source_first_audit.audit')
    if ($DryRun) { $arguments += '--dry-run' }
    & python @arguments
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
````

## `phase179_r26_n8_source_first_audit/tests/test_audit.py`

````python
"""Audit-only contract tests independent of the production prover."""
from types import SimpleNamespace

from phase179_r26_n8_source_first_audit.audit import CASES, PINS, TESTS, normalize, options_record


def test_scope_and_focused_tests():
    assert CASES == ((4,3),(7,7),(8,7),(9,7))
    assert all('tests/' in path for path in TESTS)
    assert len(set(TESTS)) == len(TESTS)
    assert all(len(value) == 40 for value in PINS.values())


def test_normalize_windows_eol_only():
    assert normalize(b'a\r\nb\r\n') == b'a\nb\n'
    assert normalize(b'a\rb') == b'a\rb'


def test_provider_order_and_zero_candidates_are_preserved():
    a = SimpleNamespace(rule=SimpleNamespace(name='first'),subgoals=('a','b'))
    b = SimpleNamespace(rule=SimpleNamespace(name='second'),subgoals=())
    assert options_record('g',lambda g:(a,b),str) == {
        'goal':'g','candidate_count':2,'candidates':[
            {'rule':'first','subgoals':['a','b']},{'rule':'second','subgoals':[]}]}
    assert options_record('g',lambda g:(),str) == {'goal':'g','candidate_count':0,'candidates':[]}
````

