# Phase 179 R13 — 変更コード全文

本体変更は `phase165_r52_r9_shared_math.py` の `build_shared_typed_bridge` のみ。Lemma 5.13 の接続直後、`registry = UnifiedStatementRegistry()` の直前に追加する。トップレベル import は変更しない。

R12 の `tests/test_source.py` は `test_explicit_merge_and_default_bridge_boundary` 全体を置換する。既存 import は変更せず、新規 import は関数内に置く。その他は新規パッケージへの追加。

## `apply.py`

```python
"""Apply two complete reviewed function replacements, preserving all other bytes."""
from pathlib import Path
import ast
import hashlib
import os
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path(__file__).resolve().parent
HEAD = '791f1929e6c5dd8afec2a4d40d3402e994229d06'
CHANGES = {
    'phase165_r52_r9_shared_math.py': ('f4035cf50919cd034237f049a87bfa20b9f8d74b', 'build_shared_typed_bridge'),
    'phase179_r12_lemma514_source_isolated/tests/test_source.py': ('5abdcd76089fa4187a19332440b12d71ecfae242', 'test_explicit_merge_and_default_bridge_boundary'),
}
PINS = {
    'phase179_r12_lemma514_source_isolated/source.py': '474bc8e3a23b3fa7b1bd3a8843a9f86549b6748c',
    'phase179_r12_lemma514_source_isolated/source_contract.py': '2c740b034be09f0def970560a6871a0a7cb3ac04',
    'phase179_r12_lemma514_source_isolated/tests/test_source_contract.py': 'd2640399cc3357f7fa97b8b3f74d9cc8453732d4',
    'phase179_r11_lemma513_public_completion/tests/test_public.py': 'f147907c27e4c96042a8cf11719a80baf77cb764',
    'phase179_r1_source_first_audit/audit.py': '8bc6a616e466803836623fd20b5a5a9f4b9ae201',
    'phase178_r1_k6_source_first_audit/audit.py': '4990d6ab37de46860a375d4d7a17207ed2daeb05',
    'phase165_r52_r12_component_bridge.py': '0b1ae4f9f2efb687d499870e740ab29d63d0e46a',
    'phase166_r3l_reference_order.py': 'faefcf0620f92bdf7f6222814467375a075cccf6',
    'phase166_r3p_position_binding.py': '45d28e26e7664cd0d32c1d47098e658dc18eab05',
    'phase176_r3r46r1_prior_group_availability/pytest_runner.py': 'd1837d266f4a288dacc7ccbfa70671f537600b76',
    'sources/toda/Toda_05_2.tex': '579661138928499ba04a51327f686d9b971b5314',
    'phase163_r4_r94_output/manifest.json': '8f6fc9bdcb28e7eb038d2a01cedcbbbcc2bc2457',
    'data/sphere.csv': 'b7e98a4469e0dcf2c5ea16691a7225951fd36395',
    'data/HyoujiGen.csv': '26f33db0c83ba7f151433583fe861598399cbe6a',
}


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def gt(*args):
    return os.fsdecode(git(*args)).strip()


def blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode('ascii') + b'\0' + raw).hexdigest()


def normalize(raw):
    eol = '\r\n' if b'\r\n' in raw else '\n'
    lf = raw.replace(b'\r\n', b'\n')
    require(b'\r' not in lf and (eol == '\n' or b'\n' not in raw.replace(b'\r\n', b'')), 'MIXED_LINE_ENDINGS')
    return lf.decode('utf-8'), eol


def template(name, version):
    return (PACKAGE / 'full' / (name + '_' + version + '.py.txt')).read_text(encoding='utf-8').rstrip('\n')


def function_text(source, name):
    nodes = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == name]
    require(len(nodes) == 1, 'FUNCTION_NOT_UNIQUE:' + name)
    return ast.get_source_segment(source, nodes[0])


def updated_source(raw, committed, pin, name):
    require(blob(committed) == pin, 'COMMITTED_BLOB_CHANGED:' + name)
    base, _ = normalize(committed)
    text, eol = normalize(raw)
    old, new = template(name, 'BEFORE'), template(name, 'FULL')
    require(function_text(base, name) == old and base.count(old) == 1, 'BASE_FUNCTION_CHANGED:' + name)
    changed = base.replace(old, new, 1)
    require(function_text(changed, name) == new, 'NEW_FUNCTION_MISMATCH:' + name)
    require(text in (base, changed), 'UNREVIEWED_WORKTREE_BYTES:' + name)
    return changed.replace('\n', eol).encode('utf-8')


def planned_changes():
    require(Path(gt('rev-parse','--show-toplevel')).resolve() == ROOT, 'WRONG_ROOT')
    require(gt('branch','--show-current') == 'develop', 'DEVELOP_REQUIRED')
    require(gt('rev-parse','HEAD') == gt('rev-parse','origin/develop') == HEAD, 'REVIEWED_HEAD_REQUIRED:' + HEAD)
    require(not git('diff','--cached','--name-only'), 'STAGED_CHANGES_REQUIRE_REVIEW')
    changed = set(os.fsdecode(git('diff','--name-only','-z','HEAD')).split('\0')) - {''}
    require(changed <= set(CHANGES), 'UNRELATED_TRACKED_CHANGES:' + repr(sorted(changed)))
    untracked = set(os.fsdecode(git('ls-files','--others','--exclude-standard','-z')).split('\0')) - {''}
    require(all(p.startswith(PACKAGE.name+'/') for p in untracked), 'UNRELATED_UNTRACKED_FILES')
    require(not os.environ.get('PYTEST_ADDOPTS','').strip(), 'PYTEST_ADDOPTS_REQUIRES_REVIEW')
    for path, pin in PINS.items():
        raw = (ROOT/path).read_bytes()
        lf = raw.replace(b'\r\n',b'\n')
        require(gt('rev-parse','HEAD:'+path) == pin and pin in {blob(v) for v in (raw,lf,lf.replace(b'\n',b'\r\n'))}, 'SOURCE_PIN_CHANGED:'+path)
    result = {}
    for path,(pin,name) in CHANGES.items():
        raw = (ROOT/path).read_bytes()
        result[path] = (raw, updated_source(raw,git('show','HEAD:'+path),pin,name))
    git('diff','--check')
    return result


def apply_changes(changes):
    require(all((ROOT/p).read_bytes() == old for p,(old,new) in changes.items()), 'SOURCE_CHANGED_DURING_PREFLIGHT')
    for path,(old,new) in changes.items():
        if old != new:
            (ROOT/path).write_bytes(new)
    require(all(old == new for old,new in planned_changes().values()), 'PATCH_NOT_IDEMPOTENT')
```

## `historical.py`

```python
"""Test/audit-only reconstruction of the R12 source inventory."""
from contextlib import contextmanager
from unittest.mock import patch

from phase163_r4_registry_bridge import RegistryBridgeResult
from phase179_r12_lemma514_source_isolated import source
from unified_statement_registry import UnifiedStatementRegistry


@contextmanager
def without_lemma514_public_source():
    """Remove only the last appended source, leaving all other sources intact."""
    with patch.object(source, 'build_cited_lemma514_source',
                      side_effect=lambda *a, **k: RegistryBridgeResult(UnifiedStatementRegistry(), (), ())):
        yield
```

## `audit.py`

```python
"""R13: install the source connection, run focused tests, measure the actual Web frontier."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback

from .apply import ROOT, PACKAGE, HEAD, require, git, planned_changes, apply_changes

TESTS = (
    PACKAGE.name+'/tests/test_apply.py',
    PACKAGE.name+'/tests/test_public.py',
    'phase179_r12_lemma514_source_isolated/tests/test_source_contract.py',
    'phase179_r12_lemma514_source_isolated/tests/test_source.py',
    'phase179_r11_lemma513_public_completion/tests/test_public.py',
)


def emit(key, value):
    print('PHASE179_R13_'+key+'='+str(value),flush=True)


def snapshot():
    return (git('status','--porcelain','-z'),git('diff','--binary','HEAD'),git('diff','--cached','--binary'))


def store(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def run_focused(folder):
    results=[]
    for i,path in enumerate(TESTS,1):
        emit('TEST_GROUP',path)
        log=folder/('focused_%02d.txt'%i)
        command=[sys.executable,'-B','-m','phase176_r3r46r1_prior_group_availability.pytest_runner',path]
        with log.open('w',encoding='utf-8') as stream:
            proc=subprocess.run(command,cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,timeout=240)
        print(log.read_text(encoding='utf-8',errors='replace'),flush=True)
        results.append({'path':path,'exit_code':proc.returncode,'log':str(log)})
        require(proc.returncode==0,'FOCUSED_PYTEST_FAILED:'+path)
    return results


def measure(folder):
    from phase176_r3r46r1_prior_group_availability.pytest_runner import canonical_hopf_modules
    canonical_hopf_modules()
    from phase179_r1_source_first_audit.audit import observe
    from phase179_r12_lemma514_source_isolated.source import ASSERTION_IDS
    from .historical import without_lemma514_public_source
    with without_lemma514_public_source():
        prior5=observe(5,7)
        prior6=observe(6,7)
    store(folder/'n5_k7_before.json',prior5)
    store(folder/'n6_k7_before.json',prior6)
    current5=observe(5,7)
    store(folder/'n5_k7_after.json',current5)
    keys=('status','web_key','trust_verified','open_goal_count','target_given_count',
          'proven_step_count','conclusion','tree','references','model_citation_count','rendered_lines')
    require(all(prior5[k]==current5[k] for k in keys),'R11_PROOF_OR_DISPLAY_CHANGED')
    require(current5['status']=='complete' and current5['trust_verified'] and current5['open_goal_count']==current5['target_given_count']==0,'R11_PROOF_NOT_VERIFIED')
    require(current5['proven_step_count']==13 and current5['model_citation_count']==6,'R11_PROOF_COUNTS_CHANGED')
    emit('R11_PROOF_AND_DISPLAY','UNCHANGED')
    current6=observe(6,7)
    store(folder/'n6_k7_after.json',current6)
    def selected(row, key):
        return [s for s in row[key]['selected'] if s['assertion_id'].endswith(ASSERTION_IDS)]
    for key in ('source_inventory_original','source_inventory_screened'):
        require(not selected(prior6,key),'BASELINE_SOURCE_LEAK:'+key)
        rows=selected(current6,key)
        require(len(rows)==6 and all(r['locator']=='Lemma 5.14' and r['position']==10400 and r['origin']=='FIXED_STATEMENT' and len(r['given'])==1 for r in rows),'PUBLIC_SOURCE_NOT_AVAILABLE:'+key)
        require(not current6[key]['target_given'],'TARGET_GIVEN_PRESENT:'+key)
    require(current6['target_given_count']==0,'TARGET_GIVEN_PRESENT')
    emit('PUBLIC_SCREENED_GIVEN_COUNT',6)
    for phase,row in (('BEFORE',prior6),('AFTER',current6)):
        for key in ('status','web_key','trust_verified','open_goal_count','target_given_count','proven_step_count','model_citation_count'):
            emit('N6_K7_'+phase+'_'+key.upper(),row[key])
    for frontier in current6['frontier']:
        emit('FRONTIER',json.dumps(frontier,ensure_ascii=False))
    return {'r11':'UNCHANGED','n6_before':{k:prior6[k] for k in keys[:6]},
            'n6_after':{k:current6[k] for k in keys[:6]},'screened_given_count':6}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run',action='store_true')
    args=parser.parse_args()
    base=Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir())/'EHPProofTracerAudit'/PACKAGE.name
    base.mkdir(parents=True,exist_ok=True)
    folder=Path(tempfile.mkdtemp(prefix='attempt_',dir=base))
    report={'gate':'FAIL_PHASE179_R13','head':HEAD,'dry_run':args.dry_run,'full_pytest':'NOT_RUN','new_rules':0,'provider_changed':False}
    try:
        before=snapshot()
        changes=planned_changes()
        for path in PACKAGE.rglob('*.py'):
            compile(path.read_bytes(),str(path),'exec')
        require(all((ROOT/p).is_file() for p in TESTS),'TEST_FILE_MISSING')
        emit('SOURCE_PINS','VERIFIED')
        emit('CHANGED_FILE_COUNT',sum(old!=new for old,new in changes.values()))
        if args.dry_run:
            require(snapshot()==before,'DRYRUN_CHANGED_REPOSITORY')
            report['gate']='PASS_PHASE179_R13_DRYRUN'
        else:
            apply_changes(changes)
            patched=snapshot()
            report['focused']=run_focused(folder)
            report['measurement']=measure(folder)
            require(snapshot()==patched,'AUDIT_CHANGED_REPOSITORY')
            require(all(old==new for old,new in planned_changes().values()),'PATCH_CHANGED_DURING_AUDIT')
            git('diff','--check')
            report['gate']='PASS_PHASE179_R13_LEMMA514_PUBLIC_SOURCE'
    except Exception as exc:
        report.update(gate='FAIL_PHASE179_R13',error=repr(exc),traceback=traceback.format_exc())
        emit('ERROR',repr(exc))
    store(folder/'report.json',report)
    emit('REPORT',folder/'report.json')
    if report['gate']=='PASS_PHASE179_R13_LEMMA514_PUBLIC_SOURCE':
        emit('PUBLIC_NEW_GIVEN_COUNT',6)
        emit('TARGET_GROUP_GIVEN_COUNT',0)
        emit('NEW_RULES',0)
        emit('PROVIDER_CHANGED','NO')
    emit('FULL_PYTEST','NOT_RUN')
    emit('GATE',report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__=='__main__':
    raise SystemExit(main())
```

## `tests/test_apply.py`

```python
"""Exact reviewed function replacements; no production imports are required."""
import pytest

from phase179_r13_lemma514_public_source.apply import blob, template, updated_source


@pytest.mark.parametrize('name', ['build_shared_typed_bridge', 'test_explicit_merge_and_default_bridge_boundary'])
@pytest.mark.parametrize('eol', ['\n','\r\n'])
def test_complete_function_replacement_and_rejection(name,eol):
    old=template(name,'BEFORE')
    new=template(name,'FULL')
    committed=('\n'+old+'\n\ndef untouched():\n    return 1\n').encode('utf-8')
    raw=committed.decode('utf-8').replace('\n',eol).encode('utf-8')
    expected=('\n'+new+'\n\ndef untouched():\n    return 1\n').replace('\n',eol).encode('utf-8')
    assert updated_source(raw,committed,blob(committed),name)==expected
    assert updated_source(expected,committed,blob(committed),name)==expected
    with pytest.raises(RuntimeError,match='UNREVIEWED_WORKTREE_BYTES'):
        updated_source(raw+('# unreviewed'+eol).encode(),committed,blob(committed),name)
    with pytest.raises(RuntimeError,match='COMMITTED_BLOB_CHANGED'):
        updated_source(raw,committed,'0'*40,name)
```

## `tests/test_public.py`

```python
"""Real public registry, exact source links and the preserved explicit-source boundary."""
from phase165_r3_recursive_search import _typed_reference_steps, reconstruct_registered_goal
from phase165_r52_r9_shared_math import build_shared_typed_bridge
from phase169_r10e2_unpositioned_citation.source_first import screen_independent_sources_for_derived_goal
from phase169_r10e4_ordered_db_prior.db_prior import exact_prior_database_result
from phase176_r3r48_cited_finite_delta_kernel.rule import linked_cited_steps
from phase179_r12_lemma514_source_isolated.source import ASSERTION_IDS, LOCATOR, canonical_lemma514
from phase179_r13_lemma514_public_source.historical import without_lemma514_public_source
from proof import ProofRule, Relation, RelationType
from unified_statement_registry import AssertionOrigin, ReferenceKind


def link_signature(link):
    step = link.step
    if step is None:
        return (link.assertion_id, None)
    rule = step.inference_rule
    return (link.assertion_id, step.conclusion, step.rule, len(step.premises),
            rule.name if rule else None, rule.literature_reference if rule else None)


def test_only_six_public_leaves_are_appended():
    with without_lemma514_public_source():
        before = build_shared_typed_bridge()
    after = build_shared_typed_bridge()
    old_a, new_a = before.registry._assertions, after.registry._assertions
    old_r, new_r = before.registry._references, after.registry._references
    added = set(new_a) - set(old_a)
    added_refs = set(new_r) - set(old_r)
    assert len(added) == 6 and len(added_refs) == 1
    assert tuple(k for k in new_a if k not in added) == tuple(old_a)
    assert tuple(k for k in new_r if k not in added_refs) == tuple(old_r)
    assert all(new_r[k] == v for k,v in old_r.items())
    assert all(new_a[k] == v for k,v in old_a.items())
    assert tuple(link_signature(l) for l in after.proof_links if l.assertion_id not in added) == tuple(link_signature(l) for l in before.proof_links)
    assert after.records == before.records
    new_ref, = added_refs
    ref = after.registry.reference(new_ref)
    assert new_ref.endswith(':toda:Lemma 5.14')
    assert ref.locator == LOCATOR and ref.publication_position == 10400 and ref.kind is ReferenceKind.LEMMA
    for suffix,claim in zip(ASSERTION_IDS,canonical_lemma514()):
        key, = [k for k in added if k.endswith(':'+suffix)]
        assertion = after.registry.assertion(key)
        assert assertion.reference_id == new_ref and assertion.origin is AssertionOrigin.FIXED_STATEMENT
        assert assertion.content == claim
        step, = _typed_reference_steps(after,claim)
        assert step.rule is ProofRule.GIVEN and not step.premises
        assert step.inference_rule.literature_reference.locator == LOCATOR
    assert sum(l.assertion_id in added for l in after.proof_links) == 6


def test_all_six_are_exact_screened_sources_not_group_conclusions():
    public = build_shared_typed_bridge()
    for n in (6,7,8):
        target = exact_prior_database_result(n,7)
        assert type(target) is Relation
        screened = screen_independent_sources_for_derived_goal(public,goal=target)
        assert not _typed_reference_steps(screened,target)
        for claim in canonical_lemma514():
            step, = linked_cited_steps(screened,claim)
            link, = [l for l in screened.proof_links if l.step is step]
            assert link.assertion_id.endswith(ASSERTION_IDS)
            assert step.rule is ProofRule.GIVEN and not step.premises
            assert step.inference_rule.literature_reference.locator == LOCATOR
            assert reconstruct_registered_goal(claim,screened,link.assertion_id,lambda goal: (),lookup_mode='typed_reference') == step
            reverse = Relation(claim.rhs,claim.lhs,RelationType.EQUALITY)
            assert not any(l.step in _typed_reference_steps(screened,reverse) for l in screened.proof_links if l.assertion_id.endswith(ASSERTION_IDS))


def test_explicit_source_tuple_does_not_enable_default_sources():
    empty = build_shared_typed_bridge(sources=())
    assert not any(a.assertion_id.endswith(ASSERTION_IDS) for a in empty.registry._assertions.values())
    assert all(not linked_cited_steps(empty,c) for c in canonical_lemma514())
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
    $arguments = @('-B', '-m', 'phase179_r13_lemma514_public_source.audit')
    if ($DryRun) { $arguments += '--dry-run' }
    & python @arguments
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
```

## `full/build_shared_typed_bridge_FULL.py.txt`

```python
def build_shared_typed_bridge(*, sources: tuple[RegistryBridgeResult, ...] | None = None) -> RegistryBridgeResult:
    """Merge eligible typed statements without importing derived group proofs.

    The R38 adopted-Tex *source assertions* are currently the first available
    rigorously linked typed leaves. They are shared with every query, not
    selected because the requested group is pi3^2.
    """
    default_sources = sources is None
    if sources is None:
        from phase165_r9_production_wiring import discover_goal_search_inputs
        from phase165_r14_r38_direct_registry import build_adopted_typed_reference_registry
        production = discover_goal_search_inputs().bridge
        from phase168_r2_7_4_typed_registry_bridge.phase168_r2_7_4_literature_connection import (
            connect_explicit_literature_components,
        )
        production = connect_explicit_literature_components(production)
        adopted_tex = Path(__file__).resolve().with_name("phase165_r14_r39_toda51.tex")
        from phase165_r52_r13_reference_registration import build_adopted_prop51_reference
        from phase165_r52_r27_r5_literature import build_typed_literature_bridge
        from phase165_r57_r20_general_specialization import build_adopted_toda51_diagonal_reference
        literature = build_typed_literature_bridge(production)
        from phase165_r12_r11_prop42_unified import build_adopted_prop42_general_reference
        from phase165_r12_r15_toda51 import build_adopted_toda51_zero_reference
        from phase165_r12_r20_eta_definition import build_cited_eta_family_definition
        from phase169_r3h_source_registry import build_adopted_toda53_hopf_reference
        sources = (production, build_adopted_typed_reference_registry(adopted_tex),
                   build_adopted_prop51_reference(),
                   build_adopted_toda51_diagonal_reference(adopted_tex)) + (literature, build_adopted_prop42_general_reference(), build_adopted_toda51_zero_reference(adopted_tex), build_cited_eta_family_definition(Path(__file__).resolve().parent / 'sources' / 'toda' / 'Toda_05_2.tex'),
                   build_adopted_toda53_hopf_reference(production))
        from phase169_r10d2_general_family_definition.family_citation import (
            build_cited_stable_family_definitions,
        )
        from phase169_r10e8_hyoujigen_generic_suspension.chapter_vi_reference import (
            build_cited_chapter_vi_family_definitions,
        )
        sources = sources + (
            build_cited_stable_family_definitions(),
            build_cited_chapter_vi_family_definitions(),
        )
        from phase169_r10eo_r3_reviewed_definition_bridge.reviewed_definitions import (
            build_cited_reviewed_definitions,
        )
        sources = sources + (build_cited_reviewed_definitions(),)
        from phase171_r2e_toda53_double_reference import (
            build_adopted_toda53_double_reference,
        )
        sources = sources + (build_adopted_toda53_double_reference(production),)
        from phase171_r2h_prop22_cited_hopf.source import (
            build_cited_prop22_right_reference,
        )
        sources = sources + (build_cited_prop22_right_reference(production),)
        from phase174_r3_r6_source_extension.source import build_cited_extension_sources
        sources = sources + (build_cited_extension_sources(),)
        from phase174_r3_r6_r2_prop44_lemma54.source import (
            build_cited_preprop44_splitting,
        )
        sources = sources + (build_cited_preprop44_splitting(),)
        from phase174_r3_r7_r13_cited_annihilator_bridge.registry import (
            build_isolated_toda59_annihilator_bridge,
        )
        sources = sources + (build_isolated_toda59_annihilator_bridge(),)
        from phase174_r3_r7_r30_prop27_public_provider_wiring.provider import (
            register_positioned_prop27,
        )
        sources = sources + (register_positioned_prop27(Path(__file__).resolve().parent),)
        from phase174_r3_r7_r34_prior_lower_delta_source_wiring.source import (
            build_cited_lower_delta_sources,
        )
        sources = sources + (
            build_cited_lower_delta_sources(Path(__file__).resolve().parent),
        )
        # Phase 175 R4R10: source-only (5.8) and universal Proposition 2.5.
        from phase175_r4r10_cited_58_prop25_public.source import (
            build_cited_58_prop25_sources,
        )
        sources = sources + (build_cited_58_prop25_sources(),)
        # Phase 175 R4R12R10R1: cite Toda (5.11) without re-proving it.
        from phase175_r4r12r10r1_cited_511_public.source import (
            build_cited_511_source,
        )
        sources = sources + (build_cited_511_source(),)
        # Phase 176 R3R16: cited particular clause, not a direct image GIVEN.
        from phase175_r3r9_lemma57_explicit_public.source import (
            build_explicit_lemma57_source,
        )
        sources = sources + (
            build_explicit_lemma57_source(Path(__file__).resolve().parent),
        )
    # Phase 176 R3R28: append a separate source-checked (5.5) quadruple clause.
    # Existing source indices remain unchanged; no target group is GIVEN.
    if default_sources:
        from phase176_r3r27r1_toda55_quadruple_isolated.source import (
            build_cited_toda55_quadruple_source,
        )
        sources = sources + (build_cited_toda55_quadruple_source(),)
    # R3R48: append the independently cited signed Lemma 5.7 clause.
    if default_sources:
        from phase176_r3r48_cited_finite_delta_kernel.source import build_cited_lemma57_delta_source
        sources = sources + (build_cited_lemma57_delta_source(),)
    # Phase 178 R15R2: append the reviewed, positioned Toda (5.12) claims.
    if default_sources:
        from phase178_r15_toda512_isolated.source import build_cited_512_source
        sources = sources + (build_cited_512_source(),)
    # Phase 178 R16R2: append the reviewed, positioned Toda (5.13) images.
    if default_sources:
        from phase178_r16_toda513_isolated.source import build_cited_513_source
        sources = sources + (build_cited_513_source(),)
    # Phase 179 R11: append only the reviewed Lemma 5.13 Hopf image.
    if default_sources:
        from phase179_r10_lemma513_hopf_image_isolated.source import build_cited_lemma513_source
        sources = sources + (build_cited_lemma513_source(),)
    # Phase 179 R13: append the six reviewed Lemma 5.14 equalities.
    if default_sources:
        from phase179_r12_lemma514_source_isolated.source import build_cited_lemma514_source
        sources = sources + (build_cited_lemma514_source(),)
    registry = UnifiedStatementRegistry()
    links = []
    records = []
    for index, source in enumerate(sources):
        if not isinstance(source, RegistryBridgeResult):
            raise TypeError("source must be RegistryBridgeResult")
        # R3-C: reuse Phase 163 positions on original reference IDs before
        # shared: index namespacing. No locator or synthetic rank matching.
        from phase166_r3b_publication_order_binding.phase166_r3b_publication_order_binding import (
            connect_phase163_publication_order,
        )
        source, _publication_binding = connect_phase163_publication_order(source)
        prefix = f"shared:{index}:"
        for ref in source.registry._references.values():
            registry.add_reference(replace(ref, reference_id=prefix + ref.reference_id))
        for assertion in source.registry._assertions.values():
            if assertion.origin is AssertionOrigin.PROOF_INTERNAL:
                continue
            registry.add_assertion(replace(
                assertion, assertion_id=prefix + assertion.assertion_id,
                reference_id=prefix + assertion.reference_id,
                component_position=(
                    assertion.component_position * 100
                    if assertion.component_position is not None
                    and assertion.component_position < 100
                    else assertion.component_position
                ),
                dependencies=tuple(prefix + dep for dep in assertion.dependencies),
            ))
        eligible_ids = {
            a.assertion_id for a in source.registry._assertions.values()
            if a.origin is AssertionOrigin.FIXED_STATEMENT
        }
        for link in source.proof_links:
            if link.assertion_id not in eligible_ids:
                continue
            if link.step is not None and (
                link.step.rule is not ProofRule.GIVEN
                or link.step.conclusion != source.registry.assertion(link.assertion_id).content
            ):
                raise ValueError("source link is not a typed fixed Reference")
            links.append(replace(link, assertion_id=prefix + link.assertion_id))
        records.extend(
            replace(record, assertion_id=prefix + record.assertion_id)
            if record.assertion_id is not None else record
            for record in source.records
        )
    from phase165_r52_r12_component_bridge import expand_cited_given_components
    from phase166_r3l_reference_order import connect_all_reference_orders
    joined = expand_cited_given_components(
        RegistryBridgeResult(registry, tuple(records), tuple(links))
    )
    # Leave archived assertion identities untouched. In the default context,
    # these four old concrete (5.1) GIVENs must be derived by the already
    # registered universal source instead of short-circuiting the Proof Tree.
    if default_sources:
        legacy_ids = {
            "shared:1:adopted:assertion:1",
            "shared:1:adopted:assertion:2",
            "shared:1:adopted:assertion:4",
            "shared:1:adopted:assertion:6",
        }
        joined = RegistryBridgeResult(
            joined.registry, joined.records,
            tuple(link for link in joined.proof_links
                  if link.assertion_id not in legacy_ids),
        )
    # Preserve registered mathematical statements/IDs, but keep one direct
    # GIVEN for the Hopf-image fact; relation views are derived by a rule.
    hopf_relation_ids = {
        "shared:2:toda:adopted:prop5.1:eta2_hopf_relation",
        "shared:2:toda:adopted:prop5.1:finite_dimensional:component:eta2_hopf_relation",
    }
    joined = RegistryBridgeResult(
        joined.registry,
        joined.records,
        tuple(link for link in joined.proof_links
              if link.assertion_id not in hopf_relation_ids),
    )
    ordered, _order_report = connect_all_reference_orders(joined)
    if default_sources:
        from phase166_r3p_position_binding import place_r3p_reference_positions
        return place_r3p_reference_positions(ordered)
    return ordered
```

## `full/test_explicit_merge_and_default_bridge_boundary_FULL.py.txt`

```python
def test_explicit_merge_and_default_bridge_boundary(isolated, targets):
    merged = build_shared_typed_bridge(sources=(isolated,))
    screened = screen_independent_sources_for_derived_goal(merged, goal=targets[1])
    for claim in canonical_lemma514():
        step, = linked_cited_steps(screened, claim)
        assert step.rule is ProofRule.GIVEN
        assert step.inference_rule.literature_reference.locator == LOCATOR
    from phase179_r13_lemma514_public_source.historical import without_lemma514_public_source
    with without_lemma514_public_source():
        public = build_shared_typed_bridge()
    assert not any(a.assertion_id.endswith(ASSERTION_IDS) for a in public.registry._assertions.values())
    print('PHASE179_R12_PUBLIC_NEW_GIVEN_COUNT=0')
```

