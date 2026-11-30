# Phase 179 R17 — 実装コード全文

既存ファイル2件の実際の置換後全文・共有関数全文・import全文は、対象コミットと作業ファイルを照合した DryRun により `FULL_CODE` および `FULL_REPLACEMENTS` に出力する。以下は新規ファイル全体と、歴史的テストの置換関数全体である。

## 既存 `shared_expansion_provider` の接続位置

```python
        return retain_ordered_root_expansions(proof_target, goal, merged)
    # Phase 179 R17: prefer the source-linked R16 chain, preserving old candidates.
    from phase179_r17_cited_short_exact_nonzero_public.provider import (
        build_public_cited_nonzero_provider,
    )
    return build_public_cited_nonzero_provider(
        expand, bridge=bridge, proof_target=proof_target,
    )
```

## 既存 `test_default_provider_remains_unconnected` の置換全文

```python
def test_default_provider_remains_unconnected(case):
    from phase179_r17_cited_short_exact_nonzero_public.historical import (
        without_r16_public_connection,
    )

    active, target, prior, seq, eq, goal, image, injection = case
    with without_r16_public_connection():
        provider = shared_expansion_provider(active, proof_target=target)
        assert not any(o.rule.name in RULE_NAMES for o in provider(goal))
        assert not any(o.rule.name in RULE_NAMES for o in provider(injection))
        assert not any(o.rule.name in RULE_NAMES for o in provider(image))
```

## __init__.py

```python
"""Phase 179 R17 public completion gate."""
```

## apply.py

```python
"""Exact reviewed R16 replacements; preserve every other production byte."""
import ast
import hashlib
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path(__file__).resolve().parent.name
HEAD = 'b86dfdb956e40c4393a5dc1002bf7b42420197f0'
SHARED = 'phase165_r52_r9_shared_math.py'
R16 = 'phase179_r16_cited_short_exact_nonzero_isolated'
HISTORICAL = R16 + '/tests/test_rule.py'
PINS = {
    SHARED: 'd079a2f4bb727f385b627974c88640952ff966a3',
    HISTORICAL: 'afb7c6c41a9f81b6693848b6383248210cd4e220',
    R16+'/rule.py': '1f180c2ed7e77265a919007e9d4cf6d22b12a1d9',
    'phase171_r2j_r4_r7_nonzero_nu_order/source.py': '5862ffaa1cc4a6c1046bc153eb8893a75ced3e7a',
    'phase171_r2j_r4_r7_nonzero_nu_order/tests/test_audit.py': '5ddee449a2dfd14f0dbb1eeecc6bb6afe7f617c1',
    'phase171_r2j_r4_r9_r9_public_cyclic_structure/source.py': 'bd9f28e6ccd93b343bc6124779e1b0fe08f8795b',
    'phase171_r2j_r4_r5_short_exact_sequence/source.py': '6d3fea495910e836568d76309dcc91dc463ee001',
    'phase165_r3_recursive_search.py': '34c63d520eb102d0d1e6340148f9b7a1dd9eaace',
    'phase165_r57_r11_proof_order_gate.py': '1ad9dfe8bb3da061cbee0dbd7a11c196f3f50604',
    'phase168_r3_41p13_trust_boundary/verification.py': '547464846ce574d227092a4aacb895d2e2dfefca',
    'phase169_r10e4_ordered_db_prior/db_prior.py': '2ff19f92e10608f210fdb5fd3718f9ef9c71d91d',
    'phase176_r3r48_cited_finite_delta_kernel/rule.py': '86cc4a468ffd4601337bbef589a37fa46b449263',
    'phase179_r12_lemma514_source_isolated/source.py': '474bc8e3a23b3fa7b1bd3a8843a9f86549b6748c',
    'phase179_r14_cited_short_exact_cardinality_isolated/source.py': 'e6ea38803f96ecded15f998e6082e46ee2f8d6cd',
    'phase179_r14_cited_short_exact_cardinality_isolated/rule.py': '3dbac2561dcd449dc52da47287820dc4bb194725',
    'phase179_r15_cited_short_exact_cardinality_public/tests/test_public.py': '22766629dd55b0db16e3df98078097e253805abc',
    'phase179_r11_lemma513_public_completion/tests/test_public.py': 'f147907c27e4c96042a8cf11719a80baf77cb764',
    'phase179_r1_source_first_audit/audit.py': '8bc6a616e466803836623fd20b5a5a9f4b9ae201',
    'phase176_r3r46r1_prior_group_availability/pytest_runner.py': 'd1837d266f4a288dacc7ccbfa70671f537600b76',
    'sources/toda/Toda_05_2.tex': '579661138928499ba04a51327f686d9b971b5314',
    'phase163_r4_r94_output/manifest.json': '8f6fc9bdcb28e7eb038d2a01cedcbbbcc2bc2457',
    'data/sphere.csv': 'b7e98a4469e0dcf2c5ea16691a7225951fd36395',
    'data/HyoujiGen.csv': '26f33db0c83ba7f151433583fe861598399cbe6a',
}
PROVIDER_ANCHOR = "        return retain_ordered_root_expansions(proof_target, goal, merged)\n    return expand"
PROVIDER_REPLACEMENT = """        return retain_ordered_root_expansions(proof_target, goal, merged)
    # Phase 179 R17: prefer the source-linked R16 chain, preserving old candidates.
    from phase179_r17_cited_short_exact_nonzero_public.provider import (
        build_public_cited_nonzero_provider,
    )
    return build_public_cited_nonzero_provider(
        expand, bridge=bridge, proof_target=proof_target,
    )"""
HISTORICAL_REPLACEMENT = """def test_default_provider_remains_unconnected(case):
    from phase179_r17_cited_short_exact_nonzero_public.historical import (
        without_r16_public_connection,
    )

    active, target, prior, seq, eq, goal, image, injection = case
    with without_r16_public_connection():
        provider = shared_expansion_provider(active, proof_target=target)
        assert not any(o.rule.name in RULE_NAMES for o in provider(goal))
        assert not any(o.rule.name in RULE_NAMES for o in provider(injection))
        assert not any(o.rule.name in RULE_NAMES for o in provider(image))"""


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
        updated = replace_anchor(source, 'shared_expansion_provider', PROVIDER_ANCHOR, PROVIDER_REPLACEMENT)
    elif path == HISTORICAL:
        updated = replace_function(source,'test_default_provider_remains_unconnected',HISTORICAL_REPLACEMENT)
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
    sections = ['# Phase 179 R17 — 完全な置換コード\n']
    names = {SHARED: ('shared_expansion_provider',),
             HISTORICAL: ('test_default_provider_remains_unconnected',)}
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
"""Apply only the reviewed R17 connection and run isolated focused regression gates."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback

from .apply import HEAD, HISTORICAL, PACKAGE, ROOT, SHARED, git, gt, plan, require, verify_pins, write_full_code

TESTS = (
    PACKAGE+'/tests/test_apply.py',
    HISTORICAL,
    'phase171_r2j_r4_r7_nonzero_nu_order/tests/test_audit.py',
    'phase179_r15_cited_short_exact_cardinality_public/tests/test_public.py',
    'phase179_r11_lemma513_public_completion/tests/test_public.py',
    PACKAGE+'/tests/test_public.py',
)


def emit(key,value):
    print('PHASE179_R17_'+key+'='+str(value),flush=True)


def store(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def preflight():
    require(Path(gt('rev-parse','--show-toplevel')).resolve()==ROOT,'WRONG_ROOT')
    require(gt('branch','--show-current')=='develop','DEVELOP_REQUIRED')
    head=gt('rev-parse','HEAD')
    require(head==gt('rev-parse','origin/develop'),'LOCAL_REMOTE_HEAD_MISMATCH')
    require(head == HEAD,'REVIEWED_R16_HEAD_REQUIRED:'+HEAD)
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
    from phase179_r17_cited_short_exact_nonzero_public.historical import without_r16_public_connection
    from phase179_r17_cited_short_exact_nonzero_public.tests.test_public import capture_public_result, verify_completed_ancestry
    with without_r16_public_connection():
        before = public_observe(5,7)
        baseline = public_observe(6,7)
    after = public_observe(5,7)
    store(folder/'r11_before.json',before)
    store(folder/'r11_after.json',after)
    store(folder/'r16_historical_n6.json',baseline)
    for key in ('status','web_key','trust_verified','open_goal_count','target_given_count',
                'proven_step_count','conclusion','tree','references','model_citation_count','rendered_lines'):
        require(before[key] == after[key], 'R11_REGRESSION:'+key)
    require(after['status']=='complete' and after['trust_verified'],'R11_NOT_VERIFIED')
    require(baseline['status']=='partial' and baseline['open_goal_count']==5
            and baseline['proven_step_count']==4 and baseline['target_given_count']==0,
            'R16_HISTORICAL_FRONTIER_CHANGED')
    emit('R11_PROOF_AND_RENDERER','UNCHANGED')
    emit('R16_HISTORICAL_FRONTIER','VERIFIED')
    row, context, result = capture_public_result(6,7)
    store(folder/'n6_k7_public.json',row)
    counts = verify_completed_ancestry(row,context,result)
    store(folder/'n6_k7_root_counts.json',counts)
    emit('ROOT_ANCESTRY','VERIFIED')
    emit('CARDINALITY_ANCESTRY','VERIFIED')
    emit('DOUBLE_NONZERO_ANCESTRY','VERIFIED')
    emit('ELEMENT_ORDER_ANCESTRY','VERIFIED')
    emit('CARDINALITY_N6',4)
    emit('ELEMENT_ORDER_N6',4)
    for key in ('status','web_key','trust_verified','open_goal_count','target_given_count',
                'proven_step_count','model_citation_count'):
        emit(key.upper(),row[key])
    for key,value in counts.items():
        emit(key.upper(),value)
    for line in row['rendered_lines']:
        emit('WEB_LINE',line)
    return row


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run',action='store_true')
    args=parser.parse_args()
    base=Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir())/'EHPProofTracerAudit'/PACKAGE
    base.mkdir(parents=True,exist_ok=True)
    folder=Path(tempfile.mkdtemp(prefix='attempt_',dir=base))
    report={'gate':'FAIL_PHASE179_R17','dry_run':args.dry_run,'full_pytest':'NOT_RUN','new_math_rules':0}
    changes={}
    applied=[]
    try:
        report['head']=preflight()
        changes=plan()
        write_full_code(changes,folder)
        emit('FULL_CODE',folder/'CODE_FULL_JA.md')
        emit('FULL_REPLACEMENTS',folder/'full')
        if args.dry_run:
            report['gate']='PASS_PHASE179_R17_DRYRUN'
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
            report['gate']='PASS_PHASE179_R17_CITED_SHORT_EXACT_NONZERO_PUBLIC_COMPLETION'
            emit('NEW_GIVEN_COUNT',0)
            emit('NEW_ELEMENT_ORDER_RULES',0)
            emit('NEW_MATH_RULES',0)
    except Exception as exc:
        report.update(gate='FAIL_PHASE179_R17',error=repr(exc),traceback=traceback.format_exc())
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
"""Test-only replay of the R16 unconnected provider boundary."""
from contextlib import contextmanager
from unittest.mock import patch

from phase179_r16_cited_short_exact_nonzero_isolated import rule


@contextmanager
def without_r16_public_connection():
    with patch.object(rule, 'expand_cited_short_exact_nonzero', return_value=()):
        yield
```

## provider.py

```python
"""Prefer checked R16 obligations; retain every pre-existing candidate."""
from phase165_r57_r11_proof_order_gate import retain_ordered_root_expansions


def build_public_cited_nonzero_provider(original, *, bridge, proof_target):
    """No new theorem or leaf. Prefer the linked chain needed by R16 guards."""
    def expand(goal):
        from phase179_r16_cited_short_exact_nonzero_isolated.rule import (
            expand_cited_short_exact_nonzero,
        )
        preferred = retain_ordered_root_expansions(
            proof_target, goal,
            expand_cited_short_exact_nonzero(goal, bridge=bridge, proof_target=proof_target),
        )
        previous = original(goal)
        if not preferred:
            return previous
        return preferred + tuple(
            option for option in previous
            if not any(option.rule.name == new.rule.name and option.subgoals == new.subgoals
                       for new in preferred)
        )
    return expand
```

## tests/test_apply.py

```python
"""Exact replacement and fail-closed patch boundary checks."""
import pytest

from phase179_r17_cited_short_exact_nonzero_public.apply import (
    HISTORICAL, HISTORICAL_REPLACEMENT, PROVIDER_ANCHOR, PROVIDER_REPLACEMENT,
    SHARED, planned_text,
)


def test_shared_replacement_is_local():
    original = ('def build_shared_typed_bridge():\n    return 1\n\n'
                'def shared_expansion_provider():\n    def expand():\n'
                + PROVIDER_ANCHOR + '\n\ndef untouched():\n    return 2\n')
    assert planned_text(SHARED, original) == original.replace(PROVIDER_ANCHOR, PROVIDER_REPLACEMENT)
    with pytest.raises(RuntimeError, match='ANCHOR_NOT_UNIQUE'):
        planned_text(SHARED, original.replace(PROVIDER_ANCHOR, '        return ()\n    return expand'))
    with pytest.raises(RuntimeError, match='ANCHOR_NOT_UNIQUE'):
        planned_text(SHARED, original.replace(PROVIDER_ANCHOR, PROVIDER_REPLACEMENT))


def test_historical_replacement_is_local():
    original = ('import pytest\n\ndef test_default_provider_remains_unconnected(case):\n'
                '    return None\n\ndef untouched():\n    return 1\n')
    expected = original.replace('def test_default_provider_remains_unconnected(case):\n    return None',
                                HISTORICAL_REPLACEMENT)
    assert planned_text(HISTORICAL, original) == expected
```

## tests/test_public.py

```python
"""Public connection, priority, negative admission, and real root ancestry."""
from dataclasses import replace
from unittest.mock import patch

from phase165_r3_recursive_search import _typed_reference_steps
from phase165_r52_r9_shared_math import build_shared_typed_bridge, shared_expansion_provider
from phase169_r10e4_ordered_db_prior.db_prior import exact_prior_database_result, verified_db_step
from phase171_r2j_r4_r6_middle_cardinality.source import FiniteGroupCardinality
from phase171_r2j_r4_r7_nonzero_nu_order.source import FiniteElementOrder, NonZeroGroupElement
from phase165_r12_r2_quotient_rules import CyclicStructureStatement
from phase179_r14_cited_short_exact_cardinality_isolated.rule import RULE_NAME as CARD_RULE
from phase179_r16_cited_short_exact_nonzero_isolated.rule import (
    INJECTION_RULE, IMAGE_RULE, DOUBLE_RULE, RULE_NAMES, expand_cited_short_exact_nonzero,
    unique_cited, verified_image, verified_injection,
)
from phase179_r16_cited_short_exact_nonzero_isolated.tests.test_rule import case, public, replay
from phase179_r17_cited_short_exact_nonzero_public.historical import without_r16_public_connection
from proof import ProofRule, ProofStep, apply_inference_match, find_inference_matches_for_rule

ORDER_RULE = 'finite order-four group and nonzero double imply order-four element'
CYCLIC_RULE = 'proved finite cardinality and full element order imply cyclic structure'


def signature(options):
    return tuple((o.rule.name, o.subgoals) for o in options)


def test_public_candidates_preferred_and_old_order_preserved(case):
    active, target, prior, seq, eq, goal, image, injection = case
    provider = shared_expansion_provider(active, proof_target=target)
    options, steps = replay(case)
    for option, step in zip(options, steps):
        actual = provider(step.conclusion)
        assert signature(actual)[0] == (option.rule.name, option.subgoals)
        with without_r16_public_connection():
            historical = provider(step.conclusion)
        assert signature(tuple(o for o in actual if o.rule.name not in RULE_NAMES)) == signature(historical)
        match, = find_inference_matches_for_rule(actual[0].rule, step.premises)
        assert apply_inference_match(match).conclusion == step.conclusion
        for i, parent in enumerate(step.premises):
            forged = ProofStep(parent.conclusion, (), ProofRule.GIVEN)
            assert not find_inference_matches_for_rule(actual[0].rule, step.premises[:i]+(forged,)+step.premises[i+1:])
            assert not find_inference_matches_for_rule(actual[0].rule, step.premises[:i]+step.premises[i+1:])
    with without_r16_public_connection():
        historical = signature(provider(target))
    assert signature(provider(target)) == historical
    for claim in (target, goal, image, injection):
        assert not _typed_reference_steps(active, claim)


def test_public_rejects_missing_or_duplicate_source_links(case):
    active, target, prior, seq, eq, goal, image, injection = case
    for leaf, statement, name in ((seq, injection, INJECTION_RULE), (seq, image, IMAGE_RULE),
                                  (eq, goal, DOUBLE_RULE)):
        link, = [l for l in active.proof_links if l.step == leaf]
        for modified in (replace(active, proof_links=tuple(l for l in active.proof_links if l != link)),
                         replace(active, proof_links=active.proof_links+(link,))):
            provider = shared_expansion_provider(modified, proof_target=target)
            assert not any(o.rule.name == name for o in provider(statement))
    # In the active context the actual proof target cannot be used as its own prior.
    provider = shared_expansion_provider(active, proof_target=prior.conclusion)
    assert not any(o.rule.name == IMAGE_RULE for o in provider(image))


def capture_public_result(n, k):
    import phase165_r52_r9_shared_math as shared
    import phase165_r52_r2_search_adapter as adapter
    from phase179_r1_source_first_audit.audit import observe

    captures = []

    def capture(real):
        def call(*args, **kwargs):
            result = real(*args, **kwargs)
            if (kwargs.get('n'), kwargs.get('k')) == (n, k):
                captures.append((dict(kwargs), result))
            return result
        return call

    with patch.object(shared, 'search_registered_partial_proof', capture(shared.search_registered_partial_proof)), \
         patch.object(adapter, 'search_registered_partial_proof', capture(adapter.search_registered_partial_proof)):
        row = observe(n, k)
    assert len(captures) == 1
    context, result = captures[0]
    return row, context, result


def verify_completed_ancestry(row, context, result):
    """Inspect only the canonical accepted root and its actual ancestors."""
    from phase179_r12_lemma514_source_isolated.source import canonical_lemma514
    from phase179_r14_cited_short_exact_cardinality_isolated.source import canonical_514
    from phase179_r16_cited_short_exact_nonzero_isolated.rule import image_from_equality, injection_from_sequence
    from phase178_r1_k6_source_first_audit.audit import statement

    target, active = context['goal'], context['bridge']
    seq, eq = canonical_514()[0], canonical_lemma514()[5]
    assert target == exact_prior_database_result(6,7) == result.conclusion
    assert result.target == seq.middle_group
    assert row['status'] == 'complete' and row['web_key'] == 'generic-complete-proof'
    assert row['trust_verified'] is True and row['open_goal_count'] == row['target_given_count'] == 0
    assert not result.open_goals and row['model_citation_count'] > 0
    root, = [s for s in result.proven_steps if s.conclusion == target]
    assert root.rule is ProofRule.INFERENCE
    ancestry, seen = [], set()

    def visit(step):
        if id(step) in seen:
            return
        seen.add(id(step))
        ancestry.append(step)
        for parent in step.premises:
            visit(parent)

    visit(root)
    assert all(any(s is accepted for accepted in result.proven_steps) for s in ancestry)
    card_goal = FiniteGroupCardinality(target.lhs,4)
    order_goal = FiniteElementOrder(target.lhs,target.rhs.generator,4)
    double_goal = NonZeroGroupElement(target.lhs,eq.lhs)
    image_goal = image_from_equality(double_goal,eq)
    inject_goal = injection_from_sequence(seq)

    def inference(claim, name):
        step, = [s for s in ancestry if s.conclusion == claim and s.rule is ProofRule.INFERENCE
                 and s.inference_rule.name == name]
        assert not _typed_reference_steps(active,claim)
        assert any(c['goal'] == statement(claim) and any(o['rule'] == name for o in c['options'])
                   for c in row['provider_calls'])
        match, = find_inference_matches_for_rule(step.inference_rule,step.premises)
        assert apply_inference_match(match).conclusion == claim
        return step

    card = inference(card_goal,CARD_RULE)
    order = inference(order_goal,ORDER_RULE)
    double = inference(double_goal,DOUBLE_RULE)
    image = inference(image_goal,IMAGE_RULE)
    inject = inference(inject_goal,INJECTION_RULE)
    assert order.premises == (card,double)
    assert double.premises[0] == unique_cited(active,eq) and double.premises[1] is image
    assert verified_image(image,bridge=active,proof_target=target)
    assert image.premises[1] is inject and verified_injection(inject,bridge=active)
    assert inject.premises == (unique_cited(active,seq),)
    assert card.premises[1] is inject.premises[0]
    assert card.premises[0] is image.premises[0]
    for parent, expected in ((card.premises[0],exact_prior_database_result(5,7)),
                             (card.premises[2],exact_prior_database_result(11,2))):
        assert parent.conclusion == expected
        assert verified_db_step(parent,proof_target=target,bridge=active) or unique_cited(active,expected) == parent
    assert double.premises[0].inference_rule.literature_reference.locator == 'Lemma 5.14'
    assert inject.premises[0].inference_rule.literature_reference.locator == '(5.14)'
    assert not _typed_reference_steps(active,target)
    assert not any(s.rule is ProofRule.GIVEN and s.conclusion == target for s in ancestry)
    if root.inference_rule.name == 'finite cyclic structure gives group relation':
        cyclic = inference(CyclicStructureStatement(target.lhs,target.rhs.generator,4),CYCLIC_RULE)
        assert root.premises == (cyclic,) and cyclic.premises == (card,order)
    else:
        assert root.inference_rule.name == 'finite group generated by an element of full order'
        assert root.premises == (card,order)
    match, = find_inference_matches_for_rule(root.inference_rule,root.premises)
    assert apply_inference_match(match).conclusion == target
    return {'root_ancestry_count':len(ancestry),'root_rule':root.inference_rule.name,
            'given_count':sum(s.rule is ProofRule.GIVEN for s in ancestry),
            'inference_count':sum(s.rule is ProofRule.INFERENCE for s in ancestry)}


def test_actual_verified_public_root_ancestry():
    row, context, result = capture_public_result(6,7)
    counts = verify_completed_ancestry(row,context,result)
    print('PHASE179_R17_ROOT_ANCESTRY=VERIFIED')
    print('PHASE179_R17_ROOT_COUNTS='+repr(counts))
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
    $arguments = @('-B', '-m', 'phase179_r17_cited_short_exact_nonzero_public.audit')
    if ($DryRun) { $arguments += '--dry-run' }
    & python @arguments
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
```
