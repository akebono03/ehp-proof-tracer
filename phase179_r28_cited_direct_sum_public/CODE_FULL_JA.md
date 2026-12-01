# R28 新規コード全文

既存の巨大な shared_expansion_provider の変更後全文は、固定 HEAD の実ソースから DryRun で出力します。apply.py に完全な置換条件と生成処理を収録。

## __init__.py

```python

"""Phase 179 R28 public connection for the R27 cited direct sum rule."""


```

## apply.py

```python

"""Pinned exact replacement; generate full changed functions from real source."""
import ast
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path(__file__).resolve().parent.name
SHARED = 'phase165_r52_r9_shared_math.py'
HISTORICAL = 'phase179_r27_cited_direct_sum_isolated/tests/test_rule.py'
NAMES = (SHARED, HISTORICAL)
OLD_SHARED = '''    return build_public_full_order_provider(
        previous, bridge=bridge, proof_target=proof_target,
    )'''
NEW_SHARED = '''    previous = build_public_full_order_provider(
        previous, bridge=bridge, proof_target=proof_target,
    )
    # Phase 179 R28: append the reviewed R27 direct-sum obligations.
    from phase179_r28_cited_direct_sum_public.provider import (
        build_public_direct_sum_provider,
    )
    return build_public_direct_sum_provider(
        previous, bridge=bridge, proof_target=proof_target,
    )'''
OLD_FIXTURE = '''    with patch.object(r1,'TARGETS',((4,3),(8,7))):
        row,context,result = capture_public_result(n,k)'''
NEW_FIXTURE = '''    from phase179_r28_cited_direct_sum_public.historical import without_r28_public_connection
    with without_r28_public_connection(), patch.object(r1,'TARGETS',((4,3),(8,7))):
        row,context,result = capture_public_result(n,k)'''


def normalize(data):
    return data.replace(b'\r\n', b'\n')


def replace_once(data, old, new):
    original = normalize(data)
    a,b = old.encode('utf-8'),new.encode('utf-8')
    if original.count(a) != 1:
        raise RuntimeError('EXACT_ANCHOR_REQUIRED')
    updated = original.replace(a,b,1)
    if b'\r\n' in data:
        if data.count(b'\r\n') != data.count(b'\n'):
            raise RuntimeError('MIXED_EOL')
        updated = updated.replace(b'\n',b'\r\n')
    compile(updated,'<planned source>','exec')
    return updated


def plan():
    changes = {}
    for path,old,new in ((SHARED,OLD_SHARED,NEW_SHARED),(HISTORICAL,OLD_FIXTURE,NEW_FIXTURE)):
        original = (ROOT/path).read_bytes()
        committed = subprocess.check_output(['git','show','HEAD:'+path],cwd=ROOT)
        if normalize(original) != normalize(committed):
            raise RuntimeError('WORKTREE_DIFFERS:'+path)
        changes[path] = (original,replace_once(original,old,new))
    return changes


def function_text(data,name):
    source = normalize(data).decode('utf-8-sig')
    tree = ast.parse(source)
    nodes = [node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name==name]
    if len(nodes)!=1:
        raise RuntimeError('FUNCTION_NOT_UNIQUE:'+name)
    node=nodes[0]
    start=min([node.lineno]+[d.lineno for d in node.decorator_list])
    return '\n'.join(source.splitlines()[start-1:node.end_lineno])


def write_full_code(changes,folder):
    parts=['# R28 変更後の関数全文','モジュール先頭の import は変更しない。変更関数内の import を含む。']
    for path,name in ((SHARED,'shared_expansion_provider'),(HISTORICAL,'case')):
        parts.extend(('## '+path,'```python',function_text(changes[path][1],name),'```'))
    (folder/'CHANGED_FUNCTIONS_FULL_JA.md').write_text('\n\n'.join(parts)+'\n',encoding='utf-8')


```

## audit.py

```python

"""Apply the R28 connection only to the pinned R27 commit; rollback on failure."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback

from .apply import ROOT,PACKAGE,NAMES,normalize,plan,write_full_code

HEAD='e975a92e450a9443f7e8ed02a6bc882acb201ec0'
TESTS=(PACKAGE+'/tests/test_public.py',
       'phase179_r27_cited_direct_sum_isolated/tests/test_rule.py',
       'phase173_r4_r1_source_bound_56/tests/test_rule.py',
       'phase179_r3_hopf_splitting_public/tests/test_public.py',
       'phase179_r13_lemma514_public_source/tests/test_public.py',
       'phase179_r25_concise_full_order_renderer/tests/test_display.py')
CHECKED=('phase179_r27_cited_direct_sum_isolated/rule.py',
         'phase168_r3_41p13_trust_boundary/verification.py',
         'phase165_r57_r11_proof_order_gate.py','phase165_r3_recursive_search.py',
         'phase179_r24_finite_cyclic_full_order_public/provider.py',
         'phase169_r10e4_ordered_db_prior/db_prior.py','data/sphere.csv',
         'sources/toda/Toda_04_2.tex','sources/toda/Toda_05_2.tex')


def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT)


def gt(*args):
    return git(*args).decode('utf-8').strip()


def require(condition,message):
    if not condition:
        raise RuntimeError(message)


def emit(key,value):
    print('PHASE179_R28_'+key+'='+str(value),flush=True)


def snapshot():
    return git('status','--porcelain','-z'),git('diff','--binary','HEAD'),git('diff','--cached','--binary')


def preflight():
    require(Path(gt('rev-parse','--show-toplevel')).resolve()==ROOT,'WRONG_ROOT')
    require(gt('branch','--show-current')=='develop','DEVELOP_REQUIRED')
    require(gt('rev-parse','HEAD')==gt('rev-parse','origin/develop')==HEAD,'REVIEWED_HEAD_REQUIRED:'+HEAD)
    require(not git('status','--porcelain','--untracked-files=no'),'TRACKED_WORKTREE_NOT_CLEAN')
    require(not os.environ.get('PYTEST_ADDOPTS','').strip(),'PYTEST_ADDOPTS_REQUIRES_REVIEW')
    untracked=[os.fsdecode(p) for p in git('ls-files','--others','--exclude-standard','-z').split(b'\0') if p]
    require(all(p.startswith(PACKAGE+'/') for p in untracked),'UNRELATED_UNTRACKED_FILES')
    for path in CHECKED+NAMES:
        require(normalize((ROOT/path).read_bytes())==normalize(git('show','HEAD:'+path)),'WORKTREE_CHANGED:'+path)
    for path in (ROOT/PACKAGE).rglob('*.py'):
        compile(path.read_bytes(),str(path),'exec')
    require(all((ROOT/path).is_file() for path in TESTS),'FOCUSED_TEST_MISSING')
    git('diff','--check')


def measure(folder):
    from phase176_r3r46r1_prior_group_availability.pytest_runner import canonical_hopf_modules
    canonical_hopf_modules()
    from .tests.test_public import capture,verify_n8_public
    row,context,result=capture(8,7)
    root=verify_n8_public(row,context,result)
    for key in ('status','web_key','trust_verified','open_goal_count','target_given_count','model_citation_count'):
        emit('N8_'+key.upper(),row[key])
    emit('N8_ROOT_RULE',root.inference_rule.name)
    emit('N8_ROOT_STEPS',1+len(root.premises))
    emit('N8_ROOT_ANCESTRY','VERIFIED')
    (folder/'n8_public.json').write_text(json.dumps(row,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run',action='store_true')
    parser.add_argument('--measure',type=Path)
    args=parser.parse_args()
    if args.measure is not None:
        measure(args.measure)
        return 0
    base=Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir())/'EHPProofTracerAudit'/PACKAGE
    base.mkdir(parents=True,exist_ok=True)
    folder=Path(tempfile.mkdtemp(prefix='attempt_',dir=base))
    report={'head':HEAD,'gate':'FAIL_PHASE179_R28','full_pytest':'NOT_RUN'}
    changes={}
    applied=False
    try:
        before=snapshot()
        preflight()
        changes=plan()
        require(set(changes)==set(NAMES),'CHANGE_SCOPE_MISMATCH')
        write_full_code(changes,folder)
        emit('FULL_CHANGED_FUNCTIONS',folder/'CHANGED_FUNCTIONS_FULL_JA.md')
        if args.dry_run:
            require(snapshot()==before,'DRYRUN_CHANGED_REPOSITORY')
            report['gate']='PASS_PHASE179_R28_DRYRUN'
        else:
            applied=True
            for path,(_,updated) in changes.items():
                (ROOT/path).write_bytes(updated)
            subprocess.run([sys.executable,'-B','-m',PACKAGE+'.audit','--measure',str(folder)],cwd=ROOT,check=True,timeout=600)
            for i,path in enumerate(TESTS,1):
                emit('TEST_GROUP',path)
                log=folder/f'focused_{i:02d}.txt'
                with log.open('w',encoding='utf-8') as stream:
                    proc=subprocess.run([sys.executable,'-B','-m','phase176_r3r46r1_prior_group_availability.pytest_runner',path],cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,timeout=600)
                print(log.read_text(encoding='utf-8',errors='replace'),flush=True)
                require(proc.returncode==0,'FOCUSED_PYTEST_FAILED:'+path)
            require(set(gt('diff','--name-only','HEAD').splitlines())==set(NAMES),'CHANGE_SCOPE_MISMATCH')
            require(not git('diff','--cached','--binary'),'UNEXPECTED_STAGING')
            require(all((ROOT/path).read_bytes()==updated for path,(_,updated) in changes.items()),'APPLIED_BYTES_CHANGED')
            git('diff','--check')
            report['gate']='PASS_PHASE179_R28_CITED_DIRECT_SUM_PUBLIC'
        emit('PRODUCTION_FILES_CHANGED',0 if args.dry_run else 1)
        emit('HISTORICAL_TEST_FILES_CHANGED',0 if args.dry_run else 1)
        emit('NEW_MATH_RULES',0)
        emit('NEW_GIVEN_COUNT',0)
        emit('NEW_PUBLIC_PROPOSERS',0 if args.dry_run else 1)
    except Exception as exc:
        report.update(error=repr(exc),traceback=traceback.format_exc())
        emit('ERROR',repr(exc))
        if applied:
            for path,(original,_) in changes.items():
                (ROOT/path).write_bytes(original)
            report['rolled_back']=snapshot()==before
            emit('ROLLBACK','VERIFIED' if report['rolled_back'] else 'REQUIRES_REVIEW')
    (folder/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    emit('REPORT',folder/'report.json')
    emit('FULL_PYTEST','NOT_RUN')
    emit('GATE',report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__=='__main__':
    raise SystemExit(main())


```

## historical.py

```python

"""Test-only historical reconstruction; never used by public search."""
from contextlib import contextmanager
from unittest.mock import patch

from phase179_r28_cited_direct_sum_public import provider


@contextmanager
def without_r28_public_connection():
    # Disable at construction: captured historical providers remain historical.
    with patch.object(provider, 'build_public_direct_sum_provider',
                      side_effect=lambda original, **kwargs: original):
        yield


```

## provider.py

```python

"""Connect the reviewed R27 rule without new mathematical premises."""
from phase165_r57_r11_proof_order_gate import retain_ordered_root_expansions
from phase179_r27_cited_direct_sum_isolated.rule import expand_cited_direct_sum


def public_direct_sum_options(goal, *, bridge, proof_target):
    options = expand_cited_direct_sum(goal, bridge=bridge, proof_target=proof_target)
    return retain_ordered_root_expansions(proof_target, goal, options)


def build_public_direct_sum_provider(original, *, bridge, proof_target):
    """Append new obligations without replacing or reordering old candidates."""
    def expand(goal):
        previous = original(goal)
        for candidate in public_direct_sum_options(goal, bridge=bridge, proof_target=proof_target):
            if not any(old.rule.name == candidate.rule.name and old.subgoals == candidate.subgoals
                       for old in previous):
                previous += (candidate,)
        return previous
    return expand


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
    $arguments = @('-B', '-m', 'phase179_r28_cited_direct_sum_public.audit')
    if ($DryRun) { $arguments += '--dry-run' }
    & python @arguments
    exit $LASTEXITCODE
} finally {
    Pop-Location
}


```

## tests/test_public.py

```python

"""Actual public proof, historical priority, and rejection of forged evidence."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase165_r3_recursive_search import _typed_reference_steps
from phase165_r52_r9_shared_math import shared_expansion_provider
from phase169_r10e4_ordered_db_prior.db_prior import exact_prior_database_result, verified_db_step
from phase178_r1_k6_source_first_audit.audit import statement
from phase179_r1_source_first_audit import audit as r1
from phase179_r16_cited_short_exact_nonzero_isolated.rule import unique_cited
from phase179_r17_cited_short_exact_nonzero_public.tests.test_public import capture_public_result
from phase179_r24_finite_cyclic_full_order_public.tests.test_public import verify_n7_public
from phase179_r27_cited_direct_sum_isolated.rule import RULE_NAME, SOURCE, verified_direct_sum
from phase179_r28_cited_direct_sum_public.historical import without_r28_public_connection
from phase179_r28_cited_direct_sum_public.provider import public_direct_sum_options
from proof import ProofRule, ProofStep, apply_inference_match, find_inference_matches_for_rule


def capture(n,k):
    with patch.object(r1,'TARGETS',((4,3),(7,7),(8,7),(9,7))):
        return capture_public_result(n,k)


def signature(options):
    return tuple((o.rule.name,o.subgoals) for o in options)


def verify_n8_public(row,context,result):
    active,target=context['bridge'],context['goal']
    assert target==exact_prior_database_result(8,7)==result.conclusion
    assert result.target==target.lhs
    assert row['status']=='complete' and row['web_key']=='generic-complete-proof'
    assert row['trust_verified'] and row['open_goal_count']==row['target_given_count']==0
    assert not result.open_goals and row['model_citation_count']>0
    root,=[s for s in result.proven_steps if s.conclusion==target]
    assert root.rule is ProofRule.INFERENCE and root.inference_rule.name==RULE_NAME
    assert verified_direct_sum(root,bridge=active,proof_target=target)
    source,lower,diagonal,hopf=root.premises
    assert source==unique_cited(active,SOURCE)
    assert source.inference_rule.literature_reference.locator=='Proposition 4.4'
    assert lower.conclusion==exact_prior_database_result(7,7)
    assert diagonal.conclusion==exact_prior_database_result(15,0)
    assert all(verified_db_step(p,bridge=active,proof_target=target) for p in (lower,diagonal))
    assert hopf==unique_cited(active,hopf.conclusion)
    assert hopf.inference_rule.literature_reference.locator=='Lemma 5.14'
    assert not _typed_reference_steps(active,target)
    assert all(p.rule is ProofRule.GIVEN and not p.premises for p in root.premises)
    assert all(any(s is p for s in result.proven_steps) for p in root.premises)
    assert any(c['goal']==statement(target) and any(o['rule']==RULE_NAME for o in c['options'])
               for c in row['provider_calls'])
    match,=find_inference_matches_for_rule(root.inference_rule,root.premises)
    assert apply_inference_match(match).conclusion==target
    return root


@pytest.fixture(scope='module')
def actual():
    row,context,result=capture(8,7)
    root=verify_n8_public(row,context,result)
    return row,context,result,root


def test_public_actual_ancestry(actual):
    row,context,result,root=actual
    assert len(root.premises)==4
    print('PHASE179_R28_N8_ROOT_ANCESTRY=VERIFIED')


def test_append_only_and_historical(actual):
    row,context,result,root=actual
    active,target=context['bridge'],context['goal']
    current=shared_expansion_provider(active,proof_target=target)
    with without_r28_public_connection():
        previous=shared_expansion_provider(active,proof_target=target)
        old,_,old_result=capture(8,7)
    assert old['status'] in ('partial','search_failed')
    assert old['web_key']=='generic-partial-proof' and not old['trust_verified']
    assert old_result.conclusion is None and old['target_given_count']==0
    added=public_direct_sum_options(target,bridge=active,proof_target=target)
    assert len(added)==1 and added[0].rule.name==RULE_NAME
    assert signature(current(target))==signature(previous(target))+signature(added)
    for parent in root.premises:
        assert signature(current(parent.conclusion))==signature(previous(parent.conclusion))
    assert not public_direct_sum_options(target,bridge=active,proof_target=None)


def test_citations_and_forged_parents(actual):
    row,context,result,root=actual
    active,target=context['bridge'],context['goal']
    for leaf in (root.premises[0],root.premises[3]):
        link,=[l for l in active.proof_links if l.step==leaf]
        for changed in (replace(active,proof_links=tuple(l for l in active.proof_links if l!=link)),
                        replace(active,proof_links=active.proof_links+(link,))):
            provider=shared_expansion_provider(changed,proof_target=target)
            assert not any(o.rule.name==RULE_NAME for o in provider(target))
            assert not verified_direct_sum(root,bridge=changed,proof_target=target)
    for i,p in enumerate(root.premises):
        bad=ProofStep(p.conclusion,(),ProofRule.GIVEN)
        parents=root.premises[:i]+(bad,)+root.premises[i+1:]
        assert not find_inference_matches_for_rule(root.inference_rule,parents)
        assert not verified_direct_sum(replace(root,premises=parents),bridge=active,proof_target=target)


def test_existing_n4_and_n7_preserved():
    row,context,result=capture(4,3)
    with without_r28_public_connection():
        old,_,old_result=capture(4,3)
    assert row['status']==old['status']=='complete' and row['trust_verified'] and old['trust_verified']
    assert result.conclusion==old_result.conclusion
    root,=[s for s in result.proven_steps if s.conclusion==result.conclusion]
    old_root,=[s for s in old_result.proven_steps if s.conclusion==old_result.conclusion]
    assert root.inference_rule.name==old_root.inference_rule.name
    row,context,result=capture(7,7)
    counts=verify_n7_public(row,context,result)
    assert counts['root_ancestry_count']==11


```
