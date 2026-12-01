# Phase 179 R29R1 全コード

R29 の新規コード全文と変更後の旧テスト関数全文。既存 Renderer の関数全文は DryRun の CHANGED_FUNCTIONS_FULL_JA.md に出力する。

## __init__.py

```python

"""Phase 179 R29: common cited direct sum display."""

```

## apply.py

```python

"""Pinned common renderer hook, with full function export."""
import ast
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path(__file__).resolve().parent.name
RENDERER = 'phase168_r3_5_model_renderer.py'
HISTORICAL = 'phase173_r4_r12_common_narrative/tests/test_projection.py'
NAMES = (RENDERER, HISTORICAL)
OLD = "        lines = project_concise_full_order_chain(lines, model)"
NEW = OLD + """
        from phase179_r29_common_direct_sum_renderer.projection import (
            project_cited_direct_sum,
        )
        lines = project_cited_direct_sum(lines, model)"""

OLD_TEST = '    assert "Proposition 4.4" in shown\n    assert rf"\\pi_{{{dimension - 1}}}^3\\oplus\\pi_{{{dimension}}}^7" in shown'
NEW_TEST = '    # The live search selects its first successful proof, not a fixed route.\n    # R29R1: preserve the old projection assertions when its route is used;\n    # the reviewed EHP zero proof must remain unchanged by this projector.\n    from phase173_r4_r12_common_narrative.projection import SOURCE_FIRST_ROOT, GENERIC_ROOT\n    root = model.steps[model.root_index]\n    if dimension == 11 and root.inference_rule.name not in (SOURCE_FIRST_ROOT, GENERIC_ROOT):\n        from homotopy_groups import TodaPrimaryGroupZeroStatement\n        from phase165_r12_r11_prop42_unified import TodaProp42GeneralExactnessStatement\n        from phase168_r3_3_proof_narrative_model import root_ancestor_step_indices\n        from phase177_r18_final_verified_proof_audit.audit import same_group_claim\n        from phase179_r18_common_finite_order_renderer.projection import replayable_inference\n        from proof import ProofRule\n\n        assert model.status is ProofSearchStatus.COMPLETE and not model.open_goals\n        assert root.rule is ProofRule.INFERENCE\n        assert root.conclusion == result.conclusion == exact_prior_database_result(4, 7)\n        assert isinstance(root.conclusion, TodaPrimaryGroupZeroStatement)\n        assert root.conclusion.group == result.target == model.target\n        scope = root_ancestor_step_indices(model.steps, model.root_index)\n        ancestors = tuple(model.steps[i] for i in scope)\n        assert all(any(s is accepted for accepted in result.proven_steps) for s in ancestors)\n        assert all(replayable_inference(s.conclusion, s) for s in ancestors\n                   if s.rule is ProofRule.INFERENCE)\n        givens = tuple(s for s in ancestors if s.rule is ProofRule.GIVEN)\n        assert givens and all(not s.premises and not same_group_claim(s.conclusion, result.target)\n                              for s in givens)\n        assert all(s.rule in (ProofRule.GIVEN, ProofRule.INFERENCE) for s in ancestors)\n        theorem_indices = [i for i in scope if model.steps[i].rule is ProofRule.GIVEN\n                           and isinstance(model.steps[i].conclusion, TodaProp42GeneralExactnessStatement)]\n        assert len(theorem_indices) == 1\n        index = theorem_indices[0]\n        number, = model.step_citation_numbers[index]\n        citation, = [c for c in model.citations if c.number == number]\n        assert index in citation.step_indices\n        assert citation.reference.locator == \'Proposition 4.2 (4.4)\'\n        assert f\'[R{number}] Proposition 4.2 (4.4).\' in shown\n        assert shown == markdown\n        assert r"\\pi_{11}^{4} = 0" in shown\n        assert shown.endswith("□\\n")\n        return\n    assert "Proposition 4.4" in shown\n    assert rf"\\pi_{{{dimension - 1}}}^3\\oplus\\pi_{{{dimension}}}^7" in shown'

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
    for path, old, new in ((RENDERER, OLD, NEW), (HISTORICAL, OLD_TEST, NEW_TEST)):
        original = (ROOT/path).read_bytes()
        committed = subprocess.check_output(['git','show','HEAD:'+path],cwd=ROOT)
        if normalize(original) != normalize(committed):
            raise RuntimeError('WORKTREE_DIFFERS:'+path)
        changes[path] = (original, replace_once(original,old,new))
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
    parts=['# R29R1 変更後の関数全文','モジュール先頭の import は変更しない。']
    for path,name in ((RENDERER,'render_model_backed_narrative_markdown'),
                      (HISTORICAL,'test_common_projector_uses_proven_model_sources')):
        parts.extend(('## '+path,'```python',function_text(changes[path][1],name),'```'))
    (folder/'CHANGED_FUNCTIONS_FULL_JA.md').write_text('\n\n'.join(parts)+'\n',encoding='utf-8')

```

## audit.py

```python

"""Apply the R29 renderer only to the pinned R28 commit; rollback on failure."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback
import xml.etree.ElementTree as ET

from .apply import ROOT,PACKAGE,NAMES,HISTORICAL,normalize,plan,write_full_code

HEAD='5fee54d827eca04ad15de76f85649886f9e8c35a'
TESTS=(PACKAGE+'/tests/test_display.py',
       'phase179_r28_cited_direct_sum_public/tests/test_public.py',
       'phase179_r27_cited_direct_sum_isolated/tests/test_rule.py',
       'phase179_r25_concise_full_order_renderer/tests/test_display.py',
       'phase173_r4_r12_common_narrative/tests/test_projection.py')
CHECKED=('phase179_r27_cited_direct_sum_isolated/rule.py',
         'phase168_r3_41p13_trust_boundary/verification.py',
         'phase168_r3_3_proof_narrative_model.py',
         'phase168_r3_37c_reference_projection.py',
         'phase165_r52_r9_shared_math.py','data/sphere.csv',
         'sources/toda/Toda_04_2.tex','sources/toda/Toda_05_2.tex')


def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT)


def gt(*args):
    return git(*args).decode('utf-8').strip()


def require(condition,message):
    if not condition:
        raise RuntimeError(message)


def emit(key,value):
    print('PHASE179_R29_'+key+'='+str(value),flush=True)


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
    from .tests.test_display import capture, verify_display
    row,context,result,model,view = capture(8,7)
    output=verify_display(row,context,result,model,view)
    for key in ('status','web_key','trust_verified','open_goal_count','target_given_count','model_citation_count'):
        emit('N8_'+key.upper(),row[key])
    emit('N8_ROOT_STEPS',5)
    emit('N8_DIRECT_SUM_DISPLAY','VERIFIED')
    (folder/'n8_public.json').write_text(json.dumps(row,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (folder/'n8_narrative.md').write_text(output,encoding='utf-8')


def verify_historical_baseline(folder):
    """Run the untouched historical suite; allow precisely the reported old assertion failure."""
    xml = folder/'historical_baseline.xml'
    log = folder/'historical_baseline.txt'
    code = (
        'import sys; '
        'from phase176_r3r46r1_prior_group_availability.pytest_runner import canonical_hopf_modules; '
        'canonical_hopf_modules(); import pytest; '
        'raise SystemExit(pytest.main(["-q", "-p", "no:cacheprovider", "--import-mode=importlib", '
        'sys.argv[1], "--junitxml="+sys.argv[2]]))'
    )
    emit('HISTORICAL_BASELINE_TEST_GROUP',HISTORICAL)
    with log.open('w',encoding='utf-8') as stream:
        proc=subprocess.run([sys.executable,'-B','-c',code,HISTORICAL,str(xml)],
                            cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,timeout=600)
    print(log.read_text(encoding='utf-8',errors='replace'),flush=True)
    require(proc.returncode==1 and xml.is_file(),'HISTORICAL_BASELINE_NOT_EXPECTED_FAILURE')
    cases=ET.parse(xml).getroot().findall('.//testcase')
    bad=[c for c in cases if c.find('failure') is not None]
    require(len(cases)==7 and len(bad)==1 and not any(c.find('error') is not None or
            c.find('skipped') is not None for c in cases),'HISTORICAL_BASELINE_UNEXPECTED_COUNTS')
    failure=bad[0].find('failure')
    require(bad[0].get('name')=='test_common_projector_uses_proven_model_sources[11]'
            and "assert 'Proposition 4.4' in" in (failure.get('message','')+' '+(failure.text or '')),
            'HISTORICAL_BASELINE_DIFFERENT_FAILURE')
    emit('HISTORICAL_BASELINE','VERIFIED_6_PASS_1_EXPECTED_FAIL_BEFORE_R29')
    return {'test':HISTORICAL,'passed':6,'expected_failure':bad[0].get('name'),'log':str(log)}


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
    report={'head':HEAD,'gate':'FAIL_PHASE179_R29','full_pytest':'NOT_RUN'}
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
            report['gate']='PASS_PHASE179_R29_DRYRUN'
        else:
            report['historical_baseline']=verify_historical_baseline(folder)
            require(snapshot()==before,'BASELINE_CHANGED_REPOSITORY')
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
            report['gate']='PASS_PHASE179_R29_COMMON_DIRECT_SUM_RENDERER'
        emit('PRODUCTION_FILES_CHANGED',0 if args.dry_run else 1)
        emit('HISTORICAL_TEST_FILES_CHANGED',0 if args.dry_run else 1)
        emit('NEW_MATH_RULES',0)
        emit('NEW_GIVEN_COUNT',0)
        emit('NEW_PUBLIC_PROPOSERS',0)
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

## projection.py

```python

"""Render the component images of the actual R27 direct-sum proof, not new steps."""
from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_3_proof_narrative_model import root_ancestor_step_indices
from phase168_r3_27_typed_statement_projection import group_tex
from toda_human_readable_renderer import render_toda_public_group_generator_latex
from phase179_r18_common_finite_order_renderer.projection import replayable_inference
from phase179_r27_cited_direct_sum_isolated.rule import (
    RULE_NAME, SOURCE, direct_sum_inputs, direct_sum_conclusion,
)
from proof import ProofRule
from web_group_proof_common import _group_proof_statement_latex

GENERAL_DOMAIN = (r'$\pi_{i-1}^{n-1}\oplus\pi_i^{2n-1}'
                  r'\xrightarrow{\;\cong\;}\pi_i^n')
GENERAL_MAP = r'(\beta,\gamma)\longmapsto E\beta+\alpha\circ\gamma'
GENERAL_LINE = GENERAL_DOMAIN + r',\quad' + GENERAL_MAP + '$.'


def source_number(model, step, scope):
    """Use only the citation association on the identical accepted step."""
    indices = [i for i in scope if model.steps[i] is step]
    if len(indices) != 1:
        return None
    index = indices[0]
    numbers = model.step_citation_numbers[index]
    if len(numbers) != 1:
        return None
    number = numbers[0]
    citations = [c for c in model.citations if c.number == number]
    if len(citations) != 1 or index not in citations[0].step_indices:
        return None
    return number


def projection_inputs(model):
    """Validate the R27 ancestry and its real source ownership, fail closed."""
    if (model.status is not ProofSearchStatus.COMPLETE or model.open_goals
            or model.root_index is None
            or len(model.step_citation_numbers) != len(model.steps)):
        return None
    try:
        scope = root_ancestor_step_indices(model.steps, model.root_index)
        root = model.steps[model.root_index]
        if (root.rule is not ProofRule.INFERENCE or root.inference_rule is None
                or root.inference_rule.name != RULE_NAME or len(root.premises) != 4
                or not replayable_inference(root.conclusion, root)):
            return None
        theorem, lower, diagonal, hopf = root.premises
        if (theorem.rule is not ProofRule.GIVEN or theorem.premises
                or theorem.conclusion != SOURCE or root.conclusion.lhs != model.target
                or direct_sum_conclusion(*(p.conclusion for p in root.premises),
                                         requested=root.conclusion) != root.conclusion):
            return None
        if any(p.rule is not ProofRule.GIVEN or p.premises for p in (lower, diagonal)):
            return None
        if hopf.rule is ProofRule.GIVEN and not hopf.premises:
            hopf_source = hopf
        elif (hopf.rule is ProofRule.INFERENCE and len(hopf.premises) == 1
              and replayable_inference(hopf.conclusion, hopf)
              and hopf.premises[0].rule is ProofRule.GIVEN and not hopf.premises[0].premises):
            hopf_source = hopf.premises[0]
        else:
            return None
        numbers = tuple(source_number(model, p, scope)
                        for p in (theorem, lower, diagonal, hopf_source))
        if None in numbers or len(set(numbers)) != 4:
            return None
        prop = next(c for c in model.citations if c.number == numbers[0])
        if (prop.reference.locator != 'Proposition 4.4'
                or source_number(model, root, scope) != numbers[0]
                or not any(GENERAL_LINE in body.splitlines() for body in prop.statement_bodies)):
            return None
        return root, numbers
    except (TypeError, ValueError, AttributeError, IndexError, KeyError, StopIteration):
        return None


def direct_sum_lines(root, number):
    """Format the specialized map and component images of this verified rule."""
    alpha, beta, _ = direct_sum_inputs(root.conclusion)
    _, lower, diagonal, _ = root.premises
    left, right, target = (group_tex(g) for g in
                           (lower.conclusion.lhs, diagonal.conclusion.lhs, root.conclusion.lhs))
    a, b, identity, suspended = (render_toda_public_group_generator_latex(e) for e in
                                 (alpha, beta, diagonal.conclusion.rhs.generator,
                                  root.conclusion.rhs.summands[1].generator))
    final, fallback = _group_proof_statement_latex(root.conclusion)
    if fallback is not None or not all(isinstance(s,str) and s for s in
                                      (left,right,target,a,b,identity,suspended,final)):
        return None
    return [f'したがって, [R{number}]より次の写像は同型である.', '',
            rf'${left}\oplus{right}\xrightarrow{{\;\cong\;}}{target}$,', '',
            rf'$(\beta,\gamma)\longmapsto E\beta+{a}\circ\gamma$.', '',
            'この同型による生成元の対応は,', '',
            rf'$({b},0)\longmapsto {suspended}$,', '',
            rf'$(0,{identity})\longmapsto {a}$.', '',
            f'よって, ${final}$.']


def project_cited_direct_sum(lines, model):
    """Replace only the exact root sentence and its own reference formula.

    Preserve the model, citation numbers, unrelated lines and pending proofs.
    No proof step is created. Nonmatching or already projected text is unchanged.
    """
    evidence = projection_inputs(model)
    if evidence is None:
        return lines
    root, numbers = evidence
    number = numbers[0]
    final, fallback = _group_proof_statement_latex(root.conclusion)
    if fallback is not None or final is None:
        return lines
    output = '\n'.join(lines).split('\n')
    if output.count('証明') != 1 or output.count('□') != 1:
        return lines
    boundary, end = output.index('証明'), output.index('□')
    root_line = f'[R{number}]を用いて, ${final}$.'
    heading = f'**[R{number}] Proposition 4.4.**'
    if output.count(root_line) != 1 or output.count(heading) != 1:
        return lines
    pos = output.index(root_line)
    ref_start = output.index(heading)
    if not ref_start < boundary < pos < end or any(output[pos+1:end]):
        return lines
    ref_end = next((i for i in range(ref_start+1,boundary)
                    if output[i].startswith('**[R')), boundary)
    refs = [i for i in range(ref_start+1,ref_end) if output[i] == GENERAL_LINE]
    if len(refs) != 1:
        return lines
    try:
        block = direct_sum_lines(root, number)
    except (TypeError, ValueError, AttributeError, IndexError, KeyError):
        return lines
    if block is None:
        return lines
    output[pos:pos+1] = block
    r = refs[0]
    output[r:r+1] = [GENERAL_DOMAIN+'$,', '', '$'+GENERAL_MAP+'$.']
    return output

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
    $arguments = @('-B', '-m', 'phase179_r29_common_direct_sum_renderer.audit')
    if ($DryRun) { $arguments += '--dry-run' }
    & python @arguments
    exit $LASTEXITCODE
} finally {
    Pop-Location
}

```

## tests/test_display.py

```python

"""Check actual searched R28 proof and a general R27 projection, not new facts."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase179_r1_source_first_audit import audit as r1
from phase179_r18_common_finite_order_renderer.tests.test_display import (
    capture_model, citation_identity, math_values, proof_regions,
)
from phase179_r27_cited_direct_sum_isolated.tests.test_rule import case
from phase179_r28_cited_direct_sum_public.tests.test_public import verify_n8_public
from phase179_r29_common_direct_sum_renderer import projection
from web_group_proof_common import _group_proof_statement_latex


def capture(n,k):
    with patch.object(r1,'TARGETS',((4,3),(7,7),(8,7),(9,7))):
        return capture_model(n,k)


def baseline(result, model):
    with patch.object(projection,'project_cited_direct_sum',side_effect=lambda lines,model:lines):
        return render_model_backed_narrative_markdown(result,model)


def verify_display(row,context,result,model,view):
    root=verify_n8_public(row,context,result)
    assert model.steps[model.root_index] is root
    assert len(model.citations)==4
    evidence=projection.projection_inputs(model)
    assert evidence is not None and evidence[0] is root
    number=evidence[1][0]
    final,fallback=_group_proof_statement_latex(root.conclusion)
    assert fallback is None and final is not None
    expected_block=[f'したがって, [R{number}]より次の写像は同型である.', '',
        r'$\pi_{14}^{7}\oplus\pi_{15}^{15}\xrightarrow{\;\cong\;}\pi_{15}^{8}$,','',
        r'$(\beta,\gamma)\longmapsto E\beta+\sigma_{8}\circ\gamma$.','',
        'この同型による生成元の対応は,','',
        r"$(\sigma',0)\longmapsto E\sigma'$,",'',
        r'$(0,\iota_{15})\longmapsto \sigma_{8}$.','',f'よって, ${final}$.']
    old=baseline(result,model)
    previous=f'[R{number}]を用いて, ${final}$.'
    assert old.count(previous)==old.count(projection.GENERAL_LINE)==1
    expected=old.replace(previous,'\n'.join(expected_block),1).replace(
        projection.GENERAL_LINE,projection.GENERAL_DOMAIN+'$,\n\n$'+projection.GENERAL_MAP+'$.',1)
    steps,citations,numbers=model.steps,citation_identity(model),model.step_citation_numbers
    output=render_model_backed_narrative_markdown(result,model)
    assert output==expected
    assert output.rstrip().endswith('□')
    assert projection.project_cited_direct_sum(output.splitlines(),model)==output.splitlines()
    reference,body=proof_regions(view)
    ref_math,body_math=math_values(reference),math_values(body)
    assert projection.GENERAL_DOMAIN[1:] in ref_math and projection.GENERAL_MAP in ref_math
    for item in (expected_block[2],expected_block[4],expected_block[8],expected_block[10]):
        assert item.split('$')[1] in body_math
    assert body_math[-1]==final
    assert (model.steps,citation_identity(model),model.step_citation_numbers)==(steps,citations,numbers)
    assert all(a is b for a,b in zip(model.steps,steps))
    assert all(any(s is p for s in result.proven_steps) for p in root.premises)
    return output


@pytest.fixture(scope='module')
def actual():
    return capture(8,7)


def test_actual_exact_reference_and_body(actual):
    print(verify_display(*actual))


def test_missing_duplicate_or_changed_display_fails_closed(actual):
    _,_,result,model,_=actual
    old=baseline(result,model).splitlines()
    root,nums=projection.projection_inputs(model)
    final,_=_group_proof_statement_latex(root.conclusion)
    root_line=f'[R{nums[0]}]を用いて, ${final}$.'
    for line in (root_line,projection.GENERAL_LINE):
        pos=old.index(line)
        for altered in (old[:pos]+old[pos+1:],old[:pos]+[line,'']+old[pos:],
                        old[:pos]+['different']+old[pos+1:]):
            assert projection.project_cited_direct_sum(altered,model)==altered
    pos=old.index(root_line)
    altered=old[:pos+1]+['other proof sentence']+old[pos+1:]
    assert projection.project_cited_direct_sum(altered,model)==altered


def test_incomplete_and_missing_citation_guards(actual):
    _,_,result,model,_=actual
    old=baseline(result,model).splitlines()
    root,nums=projection.projection_inputs(model)
    for changed in (replace(model,status=ProofSearchStatus.PARTIAL),
                    replace(model,open_goals=(model.target,)),replace(model,root_index=None)):
        assert projection.project_cited_direct_sum(old,changed)==old
    for node in (root,)+root.premises:
        i,=[i for i,s in enumerate(model.steps) if s is node]
        numbers=list(model.step_citation_numbers)
        numbers[i]=()
        changed=replace(model,step_citation_numbers=tuple(numbers))
        assert projection.project_cited_direct_sum(old,changed)==old
    for number in nums:
        changed=replace(model,citations=tuple(c for c in model.citations if c.number!=number))
        assert projection.project_cited_direct_sum(old,changed)==old
    forged=replace(root,premises=root.premises[:-1])
    steps=list(model.steps)
    steps[model.root_index]=forged
    assert projection.project_cited_direct_sum(old,replace(model,steps=tuple(steps)))==old


def test_existing_complete_and_partial_display_unchanged():
    for n,k in ((4,3),(9,7)):
        row,_,result,model,_=capture(n,k)
        old=baseline(result,model)
        assert render_model_backed_narrative_markdown(result,model)==old
        if n==4:
            assert row['status']=='complete' and row['trust_verified']
        else:
            assert row['status'] in ('partial','search_failed') and not row['trust_verified']


def test_same_component_projection_on_actual_isolated_r27_proofs(case):
    active,target,provider,option,parents,root=case
    lines=projection.direct_sum_lines(root,1)
    assert lines is not None
    n=target.lhs.sphere_dimension
    if n==4:
        assert r'$\pi_{6}^{3}\oplus\pi_{7}^{7}\xrightarrow{\;\cong\;}\pi_{7}^{4}$,' in lines
        assert r'$(0,\iota_{7})\longmapsto \nu_{4}$.' in lines
    else:
        assert r'$\pi_{14}^{7}\oplus\pi_{15}^{15}\xrightarrow{\;\cong\;}\pi_{15}^{8}$,' in lines
        assert r'$(0,\iota_{15})\longmapsto \sigma_{8}$.' in lines

```

## 既存 Phase 173 テストの変更後の関数全文

既存モジュール先頭の import は変更しない。追加 import は関数内にすべて記載。

```python

@pytest.mark.parametrize("dimension", (8, 9, 10, 11))
def test_common_projector_uses_proven_model_sources(dimension: int) -> None:
    result, model, markdown = _proof(dimension)
    shown = project_verified_toda56_narrative(result, model, markdown)
    assert "使用する結果" in shown
    assert shown.count("\n証明\n") == 1
    # The live search selects its first successful proof, not a fixed route.
    # R29R1: preserve the old projection assertions when its route is used;
    # the reviewed EHP zero proof must remain unchanged by this projector.
    from phase173_r4_r12_common_narrative.projection import SOURCE_FIRST_ROOT, GENERIC_ROOT
    root = model.steps[model.root_index]
    if dimension == 11 and root.inference_rule.name not in (SOURCE_FIRST_ROOT, GENERIC_ROOT):
        from homotopy_groups import TodaPrimaryGroupZeroStatement
        from phase165_r12_r11_prop42_unified import TodaProp42GeneralExactnessStatement
        from phase168_r3_3_proof_narrative_model import root_ancestor_step_indices
        from phase177_r18_final_verified_proof_audit.audit import same_group_claim
        from phase179_r18_common_finite_order_renderer.projection import replayable_inference
        from proof import ProofRule

        assert model.status is ProofSearchStatus.COMPLETE and not model.open_goals
        assert root.rule is ProofRule.INFERENCE
        assert root.conclusion == result.conclusion == exact_prior_database_result(4, 7)
        assert isinstance(root.conclusion, TodaPrimaryGroupZeroStatement)
        assert root.conclusion.group == result.target == model.target
        scope = root_ancestor_step_indices(model.steps, model.root_index)
        ancestors = tuple(model.steps[i] for i in scope)
        assert all(any(s is accepted for accepted in result.proven_steps) for s in ancestors)
        assert all(replayable_inference(s.conclusion, s) for s in ancestors
                   if s.rule is ProofRule.INFERENCE)
        givens = tuple(s for s in ancestors if s.rule is ProofRule.GIVEN)
        assert givens and all(not s.premises and not same_group_claim(s.conclusion, result.target)
                              for s in givens)
        assert all(s.rule in (ProofRule.GIVEN, ProofRule.INFERENCE) for s in ancestors)
        theorem_indices = [i for i in scope if model.steps[i].rule is ProofRule.GIVEN
                           and isinstance(model.steps[i].conclusion, TodaProp42GeneralExactnessStatement)]
        assert len(theorem_indices) == 1
        index = theorem_indices[0]
        number, = model.step_citation_numbers[index]
        citation, = [c for c in model.citations if c.number == number]
        assert index in citation.step_indices
        assert citation.reference.locator == 'Proposition 4.2 (4.4)'
        assert f'[R{number}] Proposition 4.2 (4.4).' in shown
        assert shown == markdown
        assert r"\pi_{11}^{4} = 0" in shown
        assert shown.endswith("□\n")
        return
    assert "Proposition 4.4" in shown
    assert rf"\pi_{{{dimension - 1}}}^3\oplus\pi_{{{dimension}}}^7" in shown
    assert rf"\Phi_{{{dimension}}}" in shown
    assert rf"i={dimension}" in shown
    assert r"\pi_{i-1}^{n-1}\oplus\pi_i^{2n-1}" in shown
    assert r"\nu_4\circ\gamma" in shown
    assert "先行データベース結果" in shown or "DB prior: sphere.csv" in shown
    assert shown.endswith("□\n")
    if dimension == 11:
        assert "零群" in shown
        assert r"\pi_{11}^{4} = 0" in shown
    else:
        assert "生成元の対応" in shown
        assert rf"\Phi_{{{dimension}}}(" in shown

```
