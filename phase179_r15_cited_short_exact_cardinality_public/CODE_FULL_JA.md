# Phase 179 R15 — 新規実装コード全文

既存の共有ファイルおよび R14 テストの完全な置換ファイルは、DryRun が照合済み Git Blob から作成します。出力先は `PHASE179_R15_FULL_CODE` と `PHASE179_R15_FULL_REPLACEMENTS` に表示されます。

## __init__.py

```python
"""Phase 179 R15: public connection of the isolated cited cardinality rule."""
```

## apply.py

```python
"""Prepare complete function/file replacements from the exact reviewed R14 blobs."""
import ast
import hashlib
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path(__file__).resolve().parent.name
HEAD = '0ecdb5ed847c850df4edec3fddf0209bdd55d57c'
MERGE = '8712983b0598d25ecbe01a8d77a9f64a333a0ca6'
SHARED = 'phase165_r52_r9_shared_math.py'
R14 = 'phase179_r14_cited_short_exact_cardinality_isolated'
HISTORICAL = R14 + '/tests/test_source_and_rule.py'
PINS = {
    SHARED: 'd8777b8462a6cf94ec8f3eb6b468c183fc7a246d',
    HISTORICAL: 'fbd1bccdbbf26bd6b3d632ef7db11aea5410b4f5',
    R14+'/rule.py': '3dbac2561dcd449dc52da47287820dc4bb194725',
    R14+'/source.py': 'e6ea38803f96ecded15f998e6082e46ee2f8d6cd',
    R14+'/source_contract.py': '56b55a55462b8a8f51b4e5a1bc6f6de74320bfbf',
    'sources/toda/Toda_05_2.tex': '579661138928499ba04a51327f686d9b971b5314',
    'phase163_r4_r94_output/manifest.json': '8f6fc9bdcb28e7eb038d2a01cedcbbbcc2bc2457',
    'phase165_r3_recursive_search.py': '34c63d520eb102d0d1e6340148f9b7a1dd9eaace',
    'phase169_r10e4_ordered_db_prior/db_prior.py': '2ff19f92e10608f210fdb5fd3718f9ef9c71d91d',
    'phase169_r10e2_unpositioned_citation/source_first.py': 'b91b97a74d65b843fa8f9c19ffd082f684e461a7',
    'phase171_r2j_r4_r5_short_exact_sequence/source.py': '6d3fea495910e836568d76309dcc91dc463ee001',
    'phase171_r2j_r4_r6_middle_cardinality/source.py': '5df4d3e247d1e3f9a578dd4fc9e7434c3d3f62eb',
    'phase171_r2j_r4_r9_r8_public_cardinality/source.py': '679e871a3fc4a554f55d900621d3849b92645e9e',
    'phase176_r3r48_cited_finite_delta_kernel/rule.py': '86cc4a468ffd4601337bbef589a37fa46b449263',
    'phase177_r15_finite_cyclic_delta_injective_public/provider.py': 'd22833c2ee5ad7c54c7690436e608e225c61a6e0',
    'phase178_r7_finite_group_cardinality_public/provider.py': '51b616d49ffed46d0589406a7e3856fed45c29b4',
    'phase179_r13_lemma514_public_source/tests/test_public.py': '30bc8336a3e62b82c9bc121cd79b356a7968273d',
    'phase179_r11_lemma513_public_completion/tests/test_public.py': 'f147907c27e4c96042a8cf11719a80baf77cb764',
    'data/sphere.csv': 'b7e98a4469e0dcf2c5ea16691a7225951fd36395',
    'data/HyoujiGen.csv': '26f33db0c83ba7f151433583fe861598399cbe6a',
}
BRIDGE_ANCHOR = '''        sources = sources + (build_cited_lemma514_source(),)
    registry = UnifiedStatementRegistry()'''
BRIDGE_REPLACEMENT = '''        sources = sources + (build_cited_lemma514_source(),)
    # Phase 179 R15: append the two reviewed Toda (5.14) short exact sequences.
    if default_sources:
        from phase179_r14_cited_short_exact_cardinality_isolated.source import (
            build_cited_514_source,
        )
        sources = sources + (build_cited_514_source(),)
    registry = UnifiedStatementRegistry()'''
PROVIDER_ANCHOR = '        return retain_ordered_root_expansions(proof_target, goal, merged)'
PROVIDER_REPLACEMENT = '''        # Phase 179 R15: reuse R14 with the already screened source context.
        # All three premises remain ordinary subgoals; keep existing priority.
        from phase179_r14_cited_short_exact_cardinality_isolated.rule import (
            expand_cited_short_exact_cardinality,
        )
        for option in expand_cited_short_exact_cardinality(
            goal, bridge=bridge, proof_target=proof_target,
        ):
            if not any(old.rule.name == option.rule.name and old.subgoals == option.subgoals
                       for old in merged):
                merged += (option,)
        return retain_ordered_root_expansions(proof_target, goal, merged)'''
HISTORICAL_REPLACEMENT = '''def test_isolated_merge_and_default_boundary(isolated):
    from unittest.mock import patch
    from phase179_r14_cited_short_exact_cardinality_isolated import source

    merged = build_shared_typed_bridge(sources=(isolated,))
    for seq in canonical_514():
        assert len(linked_cited_steps(merged,seq)) == 1
    # Replay the R14 default-source boundary, before R15's append.
    # The empty bridge preserves all earlier shared source indices.
    with patch.object(source, 'build_cited_514_source',
                      side_effect=lambda *a, **k: RegistryBridgeResult(UnifiedStatementRegistry(), (), ())):
        public = build_shared_typed_bridge()
    assert not any(a.assertion_id.endswith(ASSERTION_IDS) for a in public.registry._assertions.values())
    # A pre-existing exact typed source would require a duplicate-source review.
    for seq in canonical_514():
        assert not linked_cited_steps(public,seq)
    for i in (0,1):
        bridge,target,goal,_ = case(merged,i)
        assert len(expand_cited_short_exact_cardinality(goal,bridge=bridge,proof_target=target)) == 1
    print('PHASE179_R14_HISTORICAL_PUBLIC_NEW_GIVEN_COUNT=0')'''


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def gt(*args):
    return git(*args).decode('utf-8').strip()


def blob(raw):
    return hashlib.sha1(b'blob '+str(len(raw)).encode('ascii')+b'\0'+raw).hexdigest()


def normalize(raw):
    return raw.replace(b'\r\n', b'\n')


def function_span(source, name):
    nodes = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == name]
    require(len(nodes) == 1, 'FUNCTION_NOT_UNIQUE:'+name)
    node = nodes[0]
    require(not node.decorator_list, 'UNEXPECTED_DECORATORS:'+name)
    lines = source.splitlines(keepends=True)
    return sum(map(len, lines[:node.lineno-1])), sum(map(len, lines[:node.end_lineno]))


def replace_anchor(source, name, anchor, replacement):
    start, end = function_span(source, name)
    old = source[start:end]
    require(old.count(anchor)==1, 'ANCHOR_NOT_UNIQUE:'+name)
    return source[:start]+old.replace(anchor,replacement,1)+source[end:]


def replace_function(source, name, replacement):
    start, end = function_span(source, name)
    return source[:start]+replacement.rstrip('\n')+'\n'+source[end:]


def planned_text(path, source):
    if path == SHARED:
        updated = replace_anchor(source, 'build_shared_typed_bridge', BRIDGE_ANCHOR, BRIDGE_REPLACEMENT)
        updated = replace_anchor(updated, 'shared_expansion_provider', PROVIDER_ANCHOR, PROVIDER_REPLACEMENT)
    elif path == HISTORICAL:
        updated = replace_function(source,'test_isolated_merge_and_default_boundary',HISTORICAL_REPLACEMENT)
    else:
        raise ValueError('UNEXPECTED_REPLACEMENT_PATH:'+path)
    compile(updated,path,'exec')
    return updated


def verify_pins():
    for path,pin in PINS.items():
        committed = git('show','HEAD:'+path)
        require(blob(committed)==pin, 'COMMITTED_BLOB_CHANGED:'+path)
        require(normalize((ROOT/path).read_bytes())==normalize(committed), 'WORKTREE_BLOB_CHANGED:'+path)


def plan():
    changes = {}
    for path in (SHARED,HISTORICAL):
        original = (ROOT/path).read_bytes()
        committed = git('show','HEAD:'+path)
        require(blob(committed)==PINS[path], 'COMMITTED_BLOB_CHANGED:'+path)
        require(normalize(original)==normalize(committed), 'UNREVIEWED_WORKTREE_BYTES:'+path)
        source = normalize(original).decode('utf-8')
        updated = planned_text(path,source)
        eol = '\r\n' if b'\r\n' in original else '\n'
        require(b'\r' not in normalize(original), 'UNEXPECTED_LINE_ENDINGS:'+path)
        if eol=='\r\n':
            require(b'\n' not in original.replace(b'\r\n',b''), 'MIXED_LINE_ENDINGS:'+path)
        changes[path] = (original,updated.replace('\n',eol).encode('utf-8'))
    return changes


def write_full_code(changes, folder):
    """Write entire changed files, import blocks and function bodies, without omissions."""
    full = folder/'full'
    full.mkdir(parents=True,exist_ok=True)
    sections = ['# Phase 179 R15 — 完全な置換コード\n']
    names = {SHARED: ('build_shared_typed_bridge','shared_expansion_provider'),
             HISTORICAL: ('test_isolated_merge_and_default_boundary',)}
    for path,(_,raw) in changes.items():
        out = full/path
        out.parent.mkdir(parents=True,exist_ok=True)
        out.write_bytes(raw)
        source = normalize(raw).decode('utf-8')
        nodes = ast.parse(source).body
        imports = [ast.get_source_segment(source,n) for n in nodes if isinstance(n,(ast.Import,ast.ImportFrom))]
        sections.append('## '+path+' — import 全文\n\n```python\n'+'\n'.join(imports)+'\n```\n')
        for name in names[path]:
            start,end = function_span(source,name)
            sections.append('## '+name+'\n\n```python\n'+source[start:end].rstrip('\n')+'\n```\n')
    for path in sorted((ROOT/PACKAGE).rglob('*.py')):
        sections.append('## '+str(path.relative_to(ROOT)).replace('\\','/')+'\n\n```python\n'+path.read_text(encoding='utf-8').rstrip('\n')+'\n```\n')
    (folder/'CODE_FULL_JA.md').write_text('\n'.join(sections),encoding='utf-8')
```

## audit.py

```python
"""Apply only the reviewed R15 connection and run isolated focused regression gates."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback

from .apply import HEAD, MERGE, HISTORICAL, PACKAGE, ROOT, SHARED, git, gt, plan, require, verify_pins, write_full_code

TESTS = (
    PACKAGE+'/tests/test_apply.py',
    'phase179_r14_cited_short_exact_cardinality_isolated/tests/test_source_contract.py',
    HISTORICAL,
    'phase179_r13_lemma514_public_source/tests/test_apply.py',
    'phase179_r13_lemma514_public_source/tests/test_public.py',
    'phase179_r11_lemma513_public_completion/tests/test_public.py',
    PACKAGE+'/tests/test_public.py',
)


def emit(key,value):
    print('PHASE179_R15_'+key+'='+str(value),flush=True)


def store(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def preflight():
    require(Path(gt('rev-parse','--show-toplevel')).resolve()==ROOT,'WRONG_ROOT')
    require(gt('branch','--show-current')=='develop','DEVELOP_REQUIRED')
    head=gt('rev-parse','HEAD')
    require(head==gt('rev-parse','origin/develop'),'LOCAL_REMOTE_HEAD_MISMATCH')
    require(head in (HEAD,MERGE),'REVIEWED_R14_HEAD_REQUIRED:'+HEAD)
    require(not git('status','--porcelain','--untracked-files=no'),'TRACKED_WORKTREE_NOT_CLEAN')
    require(not os.environ.get('PYTEST_ADDOPTS','').strip(),'PYTEST_ADDOPTS_REQUIRES_REVIEW')
    untracked=[os.fsdecode(p) for p in git('ls-files','--others','--exclude-standard','-z').split(b'\0') if p]
    require(all(p.startswith(PACKAGE+'/') for p in untracked),'UNRELATED_UNTRACKED_FILES')
    verify_pins()
    require(all((ROOT/p).is_file() for p in TESTS),'FOCUSED_TEST_MISSING')
    for path in (ROOT/PACKAGE).rglob('*.py'):
        compile(path.read_bytes(),str(path),'exec')
    git('diff','--check')
    emit('HEAD',head)
    emit('SOURCE_PINS','VERIFIED')
    return head


def run_focused(folder):
    records=[]
    for i,path in enumerate(TESTS,1):
        emit('TEST_GROUP',path)
        command=[sys.executable,'-B','-m','phase176_r3r46r1_prior_group_availability.pytest_runner',path]
        log=folder/('focused_%02d.txt'%i)
        with log.open('w',encoding='utf-8') as stream:
            proc=subprocess.run(command,cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,timeout=300)
        print(log.read_text(encoding='utf-8',errors='replace'),flush=True)
        records.append({'test':path,'exit_code':proc.returncode,'log':str(log)})
        require(proc.returncode==0,'FOCUSED_PYTEST_FAILED:'+path)
    return records


def observe(folder):
    from phase176_r3r46r1_prior_group_availability.pytest_runner import canonical_hopf_modules
    canonical_hopf_modules()
    from phase179_r1_source_first_audit.audit import observe as public_observe
    from phase179_r15_cited_short_exact_cardinality_public.historical import without_514_public_connection
    from phase179_r14_cited_short_exact_cardinality_isolated.rule import RULE_NAME
    with without_514_public_connection():
        before=public_observe(5,7)
    after=public_observe(5,7)
    store(folder/'r11_before.json',before)
    store(folder/'r11_after.json',after)
    for key in ('status','web_key','trust_verified','open_goal_count','target_given_count',
                'proven_step_count','conclusion','tree','references','model_citation_count','rendered_lines'):
        require(before[key]==after[key],'R11_REGRESSION:'+key)
    require(after['status']=='complete' and after['trust_verified'],'R11_NOT_VERIFIED')
    emit('R11_PROOF_AND_RENDERER','UNCHANGED')
    row=public_observe(6,7)
    store(folder/'n6_k7_public.json',row)
    require(row['status'] in ('partial','complete') and row['target_given_count']==0,'PUBLIC_SEARCH_INVALID')
    nodes=row['tree']['nodes']
    card_nodes=[n for n in nodes if n['conclusion']['type']=='FiniteGroupCardinality'
                and n['inference_rule']==RULE_NAME and n['rule']=='INFERENCE']
    require(len(card_nodes)==1,'CARDINALITY_ANCESTRY_MISSING_OR_AMBIGUOUS')
    card=card_nodes[0]
    require(len(card['premises'])==3,'CARDINALITY_PREMISE_COUNT_CHANGED')
    require(nodes[card['premises'][1]]['conclusion']['type']=='EHPShortExactSequence'
            and nodes[card['premises'][1]]['rule']=='GIVEN','SHORT_EXACT_GIVEN_MISSING')
    require(not any(g['goal']['type']=='FiniteGroupCardinality' and
                    g['goal']==card['conclusion'] for g in row['frontier']),'CARDINALITY_REMAINS_UNRESOLVED')
    emit('CARDINALITY_ANCESTRY','VERIFIED')
    emit('CARDINALITY_N6',4)
    emit('STATUS',row['status'])
    emit('WEB_KEY',row['web_key'])
    emit('TRUST_VERIFIED',row['trust_verified'])
    emit('OPEN_GOAL_COUNT',row['open_goal_count'])
    emit('PROVEN_STEP_COUNT',row['proven_step_count'])
    emit('TARGET_GROUP_GIVEN_COUNT',row['target_given_count'])
    for goal in row['frontier']:
        emit('NEXT_GOAL',json.dumps(goal,ensure_ascii=False))
    return row


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run',action='store_true')
    args=parser.parse_args()
    base=Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir())/'EHPProofTracerAudit'/PACKAGE
    base.mkdir(parents=True,exist_ok=True)
    folder=Path(tempfile.mkdtemp(prefix='attempt_',dir=base))
    report={'gate':'FAIL_PHASE179_R15','dry_run':args.dry_run,'full_pytest':'NOT_RUN','new_math_rules':0}
    changes={}
    applied=[]
    try:
        report['head']=preflight()
        changes=plan()
        write_full_code(changes,folder)
        emit('FULL_CODE',folder/'CODE_FULL_JA.md')
        emit('FULL_REPLACEMENTS',folder/'full')
        if args.dry_run:
            report['gate']='PASS_PHASE179_R15_DRYRUN'
        else:
            for path,(original,updated) in changes.items():
                require((ROOT/path).read_bytes()==original,'WORKTREE_CHANGED_BEFORE_APPLY:'+path)
                applied.append(path)
                (ROOT/path).write_bytes(updated)
            git('diff','--check')
            report['focused']=run_focused(folder)
            report['public_search']=observe(folder)
            require(set(gt('diff','--name-only').splitlines())=={SHARED,HISTORICAL},'UNEXPECTED_TRACKED_CHANGE')
            require(not git('diff','--cached','--name-only'),'UNEXPECTED_STAGED_CHANGE')
            require(all((ROOT/path).read_bytes()==updated for path,(_,updated) in changes.items()),'VALIDATION_CHANGED_FILES')
            git('diff','--check')
            report['gate']='PASS_PHASE179_R15_CITED_SHORT_EXACT_CARDINALITY_PUBLIC'
            emit('PUBLIC_SEQUENCE_GIVEN_COUNT',2)
            emit('PUBLICATION_POSITION',10300)
            emit('CARDINALITY_GIVEN_COUNT',0)
            emit('NEW_MATH_RULES',0)
    except Exception as exc:
        report.update(gate='FAIL_PHASE179_R15',error=repr(exc),traceback=traceback.format_exc())
        emit('ERROR',repr(exc))
        # Only restore our own exact outputs. Never overwrite a concurrent edit.
        restored=[]
        for path in reversed(applied):
            original,updated=changes[path]
            if (ROOT/path).read_bytes()==updated:
                (ROOT/path).write_bytes(original)
                restored.append(path)
            else:
                emit('MANUAL_REVIEW_REQUIRED',path)
        report['restored']=restored
    store(folder/'report.json',report)
    emit('REPORT',folder/'report.json')
    emit('FULL_PYTEST','NOT_RUN')
    emit('GATE',report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__=='__main__':
    raise SystemExit(main())
```

## historical.py

```python
"""Replay the R14 public state only in tests/audits."""
from contextlib import contextmanager
from unittest.mock import patch

from phase163_r4_registry_bridge import RegistryBridgeResult
from phase179_r14_cited_short_exact_cardinality_isolated import source, rule
from unified_statement_registry import UnifiedStatementRegistry


@contextmanager
def without_514_public_connection():
    with patch.object(source,'build_cited_514_source',
                      side_effect=lambda *a, **k: RegistryBridgeResult(UnifiedStatementRegistry(),(),())), \
         patch.object(rule,'expand_cited_short_exact_cardinality',return_value=()):
        yield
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
    $arguments = @('-B', '-m', 'phase179_r15_cited_short_exact_cardinality_public.audit')
    if ($DryRun) { $arguments += '--dry-run' }
    & python @arguments
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
```

## tests/test_apply.py

```python
"""Validate replacement boundaries without importing production modules."""
import pytest

from phase179_r15_cited_short_exact_cardinality_public.apply import (
    BRIDGE_ANCHOR, BRIDGE_REPLACEMENT, PROVIDER_ANCHOR, PROVIDER_REPLACEMENT,
    HISTORICAL, HISTORICAL_REPLACEMENT, SHARED, planned_text,
)


def test_shared_changes_only_reviewed_functions():
    original=('def build_shared_typed_bridge():\n    if True:\n'+BRIDGE_ANCHOR+
              '\n\ndef shared_expansion_provider():\n    def expand():\n'+PROVIDER_ANCHOR+
              '\n    return expand\n\ndef untouched():\n    return 1\n')
    expected=original.replace(BRIDGE_ANCHOR,BRIDGE_REPLACEMENT).replace(PROVIDER_ANCHOR,PROVIDER_REPLACEMENT)
    assert planned_text(SHARED,original)==expected
    with pytest.raises(RuntimeError,match='ANCHOR_NOT_UNIQUE'):
        planned_text(SHARED,original.replace(BRIDGE_ANCHOR,'        return None'))


def test_historical_full_function_replacement():
    original='import pytest\n\ndef test_isolated_merge_and_default_boundary(isolated):\n    return None\n\ndef untouched():\n    return 1\n'
    expected=original.replace('def test_isolated_merge_and_default_boundary(isolated):\n    return None',HISTORICAL_REPLACEMENT)
    assert planned_text(HISTORICAL,original)==expected
```

## tests/test_public.py

```python
"""Public source, checked candidates, and actual accepted search ancestry."""
from dataclasses import replace
from unittest.mock import patch

from phase165_r3_recursive_search import _typed_reference_steps
from phase165_r52_r9_shared_math import build_shared_typed_bridge, shared_expansion_provider
from phase169_r10e2_unpositioned_citation.source_first import screen_independent_sources_for_derived_goal
from phase169_r10e4_ordered_db_prior.db_prior import exact_prior_database_result, verified_db_step
from phase171_r2j_r4_r6_middle_cardinality.source import FiniteGroupCardinality
from phase176_r3r48_cited_finite_delta_kernel.rule import linked_cited_steps
from phase179_r13_lemma514_public_source.tests.test_public import link_signature
from phase179_r14_cited_short_exact_cardinality_isolated.rule import RULE_NAME
from phase179_r14_cited_short_exact_cardinality_isolated.source import ASSERTION_IDS, LOCATOR, canonical_514
from phase179_r14_cited_short_exact_cardinality_isolated.tests.test_source_and_rule import case
from phase179_r15_cited_short_exact_cardinality_public.historical import without_514_public_connection
from proof import ProofRule, ProofStep, apply_inference_match, find_inference_matches_for_rule
from unified_statement_registry import AssertionOrigin, ReferenceKind


def test_exactly_two_cited_sequences_appended():
    with without_514_public_connection():
        before = build_shared_typed_bridge()
    after = build_shared_typed_bridge()
    old_a,new_a = before.registry._assertions,after.registry._assertions
    old_r,new_r = before.registry._references,after.registry._references
    added = set(new_a)-set(old_a)
    refs = set(new_r)-set(old_r)
    assert len(added)==2 and len(refs)==1
    assert tuple(k for k in new_a if k not in added)==tuple(old_a)
    assert tuple(k for k in new_r if k not in refs)==tuple(old_r)
    assert all(new_a[k]==v for k,v in old_a.items())
    assert all(new_r[k]==v for k,v in old_r.items())
    assert after.records==before.records
    assert tuple(link_signature(l) for l in after.proof_links if l.assertion_id not in added)==tuple(link_signature(l) for l in before.proof_links)
    ref_id, = refs
    ref = after.registry.reference(ref_id)
    assert ref_id.endswith(':toda:(5.14)')
    assert ref.locator==LOCATOR and ref.publication_position==10300 and ref.kind is ReferenceKind.EQUATION
    for suffix,seq in zip(ASSERTION_IDS,canonical_514()):
        key, = [k for k in added if k.endswith(':'+suffix)]
        assertion = after.registry.assertion(key)
        assert assertion.content==seq and assertion.origin is AssertionOrigin.FIXED_STATEMENT
        assert assertion.reference_id==ref_id
        step, = linked_cited_steps(after,seq)
        assert step.rule is ProofRule.GIVEN and not step.premises
        assert step.inference_rule.literature_reference.locator==LOCATOR
    assert sum(l.assertion_id in added for l in after.proof_links)==2
    for index,seq in enumerate(canonical_514()):
        target=exact_prior_database_result(6+index,7)
        active=screen_independent_sources_for_derived_goal(after,goal=target)
        assert not _typed_reference_steps(active,target)
        assert not _typed_reference_steps(active,FiniteGroupCardinality(seq.middle_group,4 if index==0 else 8))
        assert len(linked_cited_steps(active,seq))==1
    empty=build_shared_typed_bridge(sources=())
    assert all(not linked_cited_steps(empty,seq) for seq in canonical_514())
    print('PHASE179_R15_PUBLIC_SEQUENCE_GIVEN_COUNT=2')
    print('PHASE179_R15_PUBLICATION_POSITION=10300')


def test_public_provider_preserves_premises_and_rejects_forgery():
    public=build_shared_typed_bridge()
    for index in (0,1):
        active,target,goal,parents=case(public,index)
        provider=shared_expansion_provider(active,proof_target=target)
        candidates=tuple(o for o in provider(goal) if o.rule.name==RULE_NAME)
        option, = candidates
        assert option.subgoals==tuple(p.conclusion for p in parents)
        match, = find_inference_matches_for_rule(option.rule,parents)
        derived=apply_inference_match(match)
        assert derived.rule is ProofRule.INFERENCE and derived.conclusion==goal
        for i in range(3):
            forged=ProofStep(parents[i].conclusion,(),ProofRule.GIVEN)
            assert not find_inference_matches_for_rule(option.rule,parents[:i]+(forged,)+parents[i+1:])
            assert not find_inference_matches_for_rule(option.rule,parents[:i]+parents[i+1:])
        seq=parents[1].conclusion
        links=tuple(l for l in active.proof_links if l.step is not None and l.step.conclusion==seq)
        assert len(links)==1
        for modified in (replace(active,proof_links=tuple(l for l in active.proof_links if l not in links)),
                         replace(active,proof_links=active.proof_links+links)):
            other=shared_expansion_provider(modified,proof_target=target)
            assert not any(o.rule.name==RULE_NAME for o in other(goal))
        assert not any(o.rule.name==RULE_NAME for o in provider(replace(goal,order=goal.order+1)))
    target=exact_prior_database_result(6,7)
    active=screen_independent_sources_for_derived_goal(public,goal=target)
    provider=shared_expansion_provider(active,proof_target=target)
    assert not any(o.rule.name==RULE_NAME for o in provider(FiniteGroupCardinality(canonical_514()[1].middle_group,8)))


def test_actual_public_search_cardinality_ancestry():
    import phase165_r52_r9_shared_math as shared
    import phase165_r52_r2_search_adapter as adapter
    from phase178_r1_k6_source_first_audit.audit import statement
    from phase179_r1_source_first_audit.audit import observe

    captures=[]

    def capture(real):
        def call(*args,**kwargs):
            result=real(*args,**kwargs)
            if (kwargs.get('n'),kwargs.get('k'))==(6,7):
                captures.append((dict(kwargs),result))
            return result
        return call

    with patch.object(shared,'search_registered_partial_proof',capture(shared.search_registered_partial_proof)), \
         patch.object(adapter,'search_registered_partial_proof',capture(adapter.search_registered_partial_proof)):
        data=observe(6,7)
    assert len(captures)==1
    context,result=captures[0]
    target,active=context['goal'],context['bridge']
    seq=canonical_514()[0]
    goal=FiniteGroupCardinality(seq.middle_group,4)
    assert target==exact_prior_database_result(6,7) and result.target==seq.middle_group
    step, = [s for s in result.proven_steps if s.conclusion==goal]
    assert step.rule is ProofRule.INFERENCE and step.inference_rule.name==RULE_NAME
    assert len(step.premises)==3
    left,cited,right=step.premises
    assert left.conclusion==exact_prior_database_result(5,7)
    assert right.conclusion==exact_prior_database_result(11,2)
    assert linked_cited_steps(active,seq)==(cited,) and cited.rule is ProofRule.GIVEN
    assert cited.inference_rule.literature_reference.locator==LOCATOR
    for parent in (left,right):
        assert verified_db_step(parent,proof_target=target,bridge=active) or linked_cited_steps(active,parent.conclusion)==(parent,)
    assert all(any(p is accepted for accepted in result.proven_steps) for p in step.premises)
    match, = find_inference_matches_for_rule(step.inference_rule,step.premises)
    assert apply_inference_match(match).conclusion==goal
    assert not _typed_reference_steps(active,goal) and not _typed_reference_steps(active,target)
    assert data['target_given_count']==0 and goal not in result.open_goals
    assert any(c['goal']==statement(goal) and any(o['rule']==RULE_NAME for o in c['options']) for c in data['provider_calls'])
    # Do not assert an unmeasured frontier shape or force an incomplete proof.
    if data['status']=='complete':
        assert data['trust_verified'] and data['web_key']=='generic-complete-proof'
    else:
        assert data['status']=='partial' and data['open_goal_count']>0
        assert not data['trust_verified'] and data['web_key']=='generic-partial-proof'
    print('PHASE179_R15_CARDINALITY_ANCESTRY=VERIFIED')
    print('PHASE179_R15_CARDINALITY_N6=4')
    print('PHASE179_R15_CARDINALITY_GIVEN_COUNT=0')
    print('PHASE179_R15_TARGET_GROUP_GIVEN_COUNT=0')
    print('PHASE179_R15_END_GROUP_DB_COUNT='+str(sum(verified_db_step(p,proof_target=target,bridge=active) for p in (left,right))))
    print('PHASE179_R15_NEXT_OPEN_GOALS='+repr(tuple(result.open_goals)))
```
