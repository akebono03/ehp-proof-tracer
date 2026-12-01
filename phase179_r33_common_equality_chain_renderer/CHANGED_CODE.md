# R33 変更コード全文

## 共通 sentence layout 変更関数

```python
def format_complete_proof_sentences(lines: list[str], model) -> list[str]:
    """Keep the original tree/citations; alter only completed narrative prose."""
    from phase174_r3_r7_r70_verified_narrative_projection.projection import (
        project_verified_general_narrative,
    )
    from phase175_r3r11_cited_hopf_narrative.projection import (
        project_verified_source_and_hopf_summary,
    )
    combined = project_verified_general_narrative(
        combine_adjacent_verified_eta_sentences(lines, model), model,
    )
    cited = project_verified_source_and_hopf_summary(combined, model)
    formatted = split_completed_proof_sentences(cited)
    from phase176_r3r56_cited_source_display_isolated.projection import (
        project_cited_sources,
    )
    markdown = "\n".join(formatted)
    projected = project_cited_sources(markdown, model)
    from phase176_r3r57_composite_hopf_display_isolated.projection import (
        project_composite_hopf_chain,
    )
    compressed, _ = project_composite_hopf_chain(projected, model)
    from phase176_r3r58_finite_cyclic_lift_display_isolated.projection import (
        project_finite_cyclic_lift,
    )
    explained, _ = project_finite_cyclic_lift(compressed, model)
    from phase176_r3r59r3_definitional_suspension_elision_isolated.projection import (
        project_definitional_suspension_elision,
    )
    elided, _ = project_definitional_suspension_elision(explained, model)
    from phase176_r3r60r1_citation_premise_elision_isolated.projection import (
        project_citation_premise_elision,
    )
    simplified, _ = project_citation_premise_elision(elided, model)
    from phase179_r33_common_equality_chain_renderer.projection import (
        project_multiple_suspension_chain,
    )
    result = formatted if simplified == markdown else simplified.split("\n")
    return project_multiple_suspension_chain(result, model)
```

## 巡回拡大の表示関数

```python
def project_verified_cyclic_extension_reason(statement: object, step: object) -> str | None:
    """Explain |B| and the generator using exactly the three proved premises.

    This deliberately does not repeat B=Z/(2m){b}: the separately certified
    final group relation remains the only displayed conclusion of that form.
    """
    if (
        not isinstance(statement, CyclicStructureStatement)
        or not isinstance(step, ProofStep)
        or step.rule is not ProofRule.INFERENCE
        or step.conclusion != statement
        or len(step.premises) != 3
    ):
        return None
    index_step, prior_step, double_step = step.premises
    if (
        index_step.rule is not ProofRule.INFERENCE
        or double_step.rule is not ProofRule.INFERENCE
        or prior_step.rule not in (ProofRule.GIVEN, ProofRule.INFERENCE)
        or not isinstance(index_step.conclusion, Toda48IndexTwoDoubleSuspensionStatement)
        or toda48_delta_goal(index_step.conclusion) is None
        or finite_index_two_cyclic_conclusion(
            index_step.conclusion, prior_step.conclusion, double_step.conclusion
        ) != statement
    ):
        return None
    from phase168_r3_27_typed_statement_projection import element_tex, group_tex

    source = group_tex(index_step.conclusion.map.source_group)
    target = group_tex(statement.group)
    if source is None or target is None:
        return None
    size = prior_step.conclusion.rhs.order
    order = statement.order
    index = index_step.conclusion.quotient_order
    if type(size) is not int or type(index) is not int or order != index * size:
        return None
    generator = element_tex(statement.generator)
    reason = rf"よって $|{target}|={index}\cdot {size}={order}$."
    if generator is not None:
        reason += rf" また, ${generator}$ は位数 ${order}$ を持ち, この群を生成する."
    return reason
```

## projection.py

```python
"""Concise presentation of a proved integer-multiple suspension equality chain."""
from expression import Multiple, Suspension
from phase165_r52_partial_proof import ProofSearchStatus
from phase165_r14_r6_generic_iso import GeneratorImage
from phase168_r3_3_proof_narrative_model import root_ancestor_step_indices
from phase168_r3_27_typed_statement_projection import typed_sentence
from phase169_r10d2_general_family_definition.family_citation import (
    CitedStableFamilyDefinition,
)
from phase174_r3_r5_finite_cyclic_extension.rule import finite_index_two_cyclic_conclusion
from phase177_r5_general_suspension_equality_isolated.rule import IMAGE_RULE, suspension_image_input
from phase179_r18_common_finite_order_renderer.projection import replayable_inference
from proof import ProofRule, Relation, RelationType
from web_group_proof_common import _group_proof_statement_latex


def equation(step):
    value = step.conclusion
    if type(value) is not Relation or value.relation_type is not RelationType.EQUALITY:
        return None
    latex, fallback = _group_proof_statement_latex(value)
    if fallback is not None or not latex or latex.count('=') != 1:
        return None
    return latex


def branch(step):
    """Return the actual ancestry by identity, rejecting circular edges."""
    seen, active, result = set(), set(), []

    def visit(node):
        key = id(node)
        if key in active:
            return False
        if key in seen:
            return True
        active.add(key)
        if not all(visit(parent) for parent in node.premises):
            return False
        active.remove(key)
        seen.add(key)
        result.append(node)
        return True

    return tuple(result) if visit(step) else ()


def source_number(model, node):
    found = [i for i, s in enumerate(model.steps) if s is node]
    if len(found) != 1 or node.rule is not ProofRule.GIVEN or node.premises:
        return None
    i = found[0]
    numbers = model.step_citation_numbers[i]
    if len(numbers) != 1:
        return None
    number = numbers[0]
    owners = [c for c in model.citations if c.number == number and i in c.step_indices]
    return number if len(owners) == 1 else None


def chain_inputs(model, cyclic, scope):
    """Match a typed cyclic extension whose double equality uses two sources."""
    if (cyclic.inference_rule is None
            or cyclic.inference_rule.name != 'finite cyclic extension by an index-two injective image'
            or len(cyclic.premises) != 3
            or not replayable_inference(cyclic.conclusion, cyclic)
            or finite_index_two_cyclic_conclusion(*(p.conclusion for p in cyclic.premises)) != cyclic.conclusion):
        return None
    named = cyclic.premises[2]
    if (not equation(named) or named.inference_rule is None
            or named.inference_rule.name != 'equality transitivity' or len(named.premises) != 2):
        return None
    alias, literal = named.premises
    a, b, c = named.conclusion, alias.conclusion, literal.conclusion
    if (not equation(alias) or not equation(literal)
            or b.lhs != a.lhs or b.rhs != c.lhs or c.rhs != a.rhs
            or type(a.lhs) is not Multiple or type(c.lhs) is not Multiple
            or type(a.lhs.coefficient) is not int or a.lhs.coefficient != c.lhs.coefficient
            or type(c.lhs.expression) is not Suspension):
        return None
    nodes = branch(named)
    if not nodes or any(not any(model.steps[i] is node for i in scope) for node in nodes):
        return None
    given = [s for s in nodes if s.rule is ProofRule.GIVEN]
    family = [s for s in given if type(s.conclusion) is CitedStableFamilyDefinition]
    if len(given) != 2 or len(family) != 1 or not any(s is literal for s in given):
        return None
    family = family[0]
    numbers = (source_number(model, literal), source_number(model, family))
    if None in numbers or len(set(numbers)) != 2:
        return None
    allowed_rules = {'equality transitivity', 'equality symmetry', 'equality preserved under multiple',
                     IMAGE_RULE, 'specialize cited stable-family definition',
                     'consecutive cited stable-family instances imply generator image'}
    for s in nodes:
        if s.rule is ProofRule.GIVEN:
            continue
        if (s.inference_rule is None or s.inference_rule.name not in allowed_rules
                or not replayable_inference(s.conclusion, s)):
            return None
    images = [s for s in nodes if type(s.conclusion) is GeneratorImage]
    multiples = [s for s in nodes if s.inference_rule is not None
                 and s.inference_rule.name == 'equality preserved under multiple']
    equalities = [s for s in nodes if s.inference_rule is not None and s.inference_rule.name == IMAGE_RULE]
    if len(images) != 1 or len(multiples) != 1 or len(equalities) != 1:
        return None
    image, mult, eq = images[0], multiples[0], equalities[0]
    if (suspension_image_input(eq.conclusion) != image.conclusion
            or image.conclusion.source_generator != c.lhs.expression.expression
            or image.conclusion.target_generator != a.lhs.expression
            or len(mult.premises) != 1
            or mult.conclusion not in (b, Relation(b.rhs, b.lhs))):
        return None
    # No removed step may be needed outside the certified double-equality branch.
    identities = {id(s) for s in nodes}
    for consumer in model.steps:
        if id(consumer) in identities or consumer is cyclic:
            continue
        if any(id(p) in identities for p in consumer.premises):
            return None
    return named, literal, family, image, nodes, tuple(sorted(numbers))


def normalized(line):
    return ''.join(line.split())


def project_multiple_suspension_chain(lines, model):
    """Replace an exact contiguous body block, never the proof model or references."""
    if (model.status is not ProofSearchStatus.COMPLETE or model.open_goals
            or type(model.root_index) is not int or len(model.steps) != len(model.step_citation_numbers)):
        return lines
    try:
        scope = root_ancestor_step_indices(model.steps, model.root_index)
    except (TypeError, ValueError, IndexError):
        return lines
    output = '\n'.join(lines).split('\n')
    if output.count('証明') != 1 or output.count('□') != 1:
        return lines
    begin, end = output.index('証明'), output.index('□')
    for i in sorted(scope):
        data = chain_inputs(model, model.steps[i], scope)
        if data is None:
            continue
        named, literal, family, image, nodes, numbers = data
        lit_number, family_number = source_number(model, literal), source_number(model, family)
        lit_line = f'[R{lit_number}]より, ${equation(literal)}$.'
        image_sentence = typed_sentence(image.conclusion, image)
        if image_sentence is None:
            continue
        image_line = f'[R{family_number}]より, {image_sentence}'
        named_line = f'${equation(named)}$.'
        required = tuple(normalized(s) for s in (lit_line, image_line, named_line))
        positions = [[p for p in range(begin+1,end) if normalized(output[p]) == text] for text in required]
        if any(len(p) != 1 for p in positions):
            continue
        start, image_pos, stop = (p[0] for p in positions)
        if not start < image_pos < stop:
            continue
        allowed = set(required)
        for node in nodes:
            math = equation(node)
            if math is not None and node.rule is ProofRule.INFERENCE:
                allowed.add(normalized(f'${math}$.'))
        visible = [normalized(s) for s in output[start:stop+1] if s.strip()]
        if any(s not in allowed for s in visible) or len(visible) != len(set(visible)):
            continue
        # Refuse if a branch equality is also printed outside this block.
        if any(normalized(output[p]) in allowed for p in range(begin+1,end) if not start <= p <= stop):
            continue
        left, right = (s.strip() for s in equation(named).split('='))
        middle = equation(literal).split('=')[0].strip()
        tags = ', '.join(f'[R{n}]' for n in numbers)
        output[start:stop+1] = [f'{tags}より, ${left} = {middle} = {right}$.']
        return output
    return lines

```

## tests/test_display.py

```python
"""Actual trusted model and common renderer, without changing proof ancestry."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase179_r18_common_finite_order_renderer.tests.test_display import citation_identity
from phase179_r29_common_direct_sum_renderer.tests.test_display import capture
from phase179_r31_multiple_equality_public.tests.test_public import ancestry
from phase179_r33_common_equality_chain_renderer import projection


@pytest.fixture(scope='module')
def actual():
    return capture(9,7)


def baseline(result,model):
    with patch.object(projection,'project_multiple_suspension_chain',side_effect=lambda lines,model:lines):
        return render_model_backed_narrative_markdown(result,model)


def test_actual_public_chain_and_redundant_reason(actual):
    row,context,result,model,view=actual
    assert row['status']=='complete' and row['trust_verified']
    assert view.key=='generic-complete-proof' and not result.open_goals
    assert row['target_given_count']==0
    root=model.steps[model.root_index]
    steps,citations,numbers=model.steps,citation_identity(model),model.step_citation_numbers
    assert len(ancestry(root))==19 and len(citations)==6
    old=baseline(result,model)
    new=render_model_backed_narrative_markdown(result,model)
    ref,body=new.split('\n証明\n',1)
    old_ref,old_body=old.split('\n証明\n',1)
    assert ref==old_ref
    scope=projection.root_ancestor_step_indices(model.steps,model.root_index)
    cases=[data for i in scope if (data:=projection.chain_inputs(model,model.steps[i],scope)) is not None]
    assert len(cases)==1
    named,literal,family,image,nodes,nums=cases[0]
    left,right=(s.strip() for s in projection.equation(named).split('='))
    middle=projection.equation(literal).split('=')[0].strip()
    expected=', '.join(f'[R{n}]' for n in nums)+f'より, ${left} = {middle} = {right}$.'
    assert nums==(5,6)
    assert body.count(expected)==1 and expected not in old_body
    assert not any(
        line.startswith(('[R5]より,', '[R6]より,'))
        for line in body.splitlines()
    )
    assert '証明済みの二倍関係が' not in body
    assert 'よって $|' in body and 'この群を生成する.' in body
    assert body.rstrip().endswith('□')
    assert projection.project_multiple_suspension_chain(new.splitlines(),model)==new.splitlines()
    assert (model.steps,citation_identity(model),model.step_citation_numbers)==(steps,citations,numbers)
    assert all(a is b for a,b in zip(model.steps,steps))
    print('R33_N9_PUBLIC_ROOT=VERIFIED')
    print('R33_N9_CHAIN=ONE_LINE')
    print(new)


def test_incomplete_missing_citation_and_interrupted_block(actual):
    _,_,result,model,_=actual
    lines=baseline(result,model).splitlines()
    for bad in (replace(model,status=ProofSearchStatus.PARTIAL),
                replace(model,open_goals=(model.target,)),
                replace(model,citations=tuple(c for c in model.citations if c.number!=6))):
        assert projection.project_multiple_suspension_chain(lines,bad)==lines
    pos=next(i for i,line in enumerate(lines) if line.startswith('[R6]より,'))
    altered=lines[:pos]+['other proof sentence']+lines[pos:]
    assert projection.project_multiple_suspension_chain(altered,model)==altered


def test_n8_direct_sum_control():
    row,_,result,model,view=capture(8,7)
    assert row['status']=='complete' and row['trust_verified'] and not result.open_goals
    assert len(model.citations)==4
    assert render_model_backed_narrative_markdown(result,model)==baseline(result,model)

```

## changes.py

```python
"""Apply only reviewed common-renderer changes, with a committed baseline guard."""
import argparse
import ast
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
HEAD = '8064d40837448a8cfa9c68597edd217e3fc8d9d9'
LAYOUT = 'phase171_r20r13_eta_sentence_layout/projection.py'
CYCLIC = 'phase174_r3_r6_r3_common_narrative/projection.py'
PINS = {
    LAYOUT: '58768a115c7a89cb524a07f5f441178b9fc10154',
    CYCLIC: '82bafa9794d8273875fc90f968f2fa8ecbc7b233',
    'phase168_r3_5_model_renderer.py': 'fc06f916574cf5b75b41c6710c30d58357deec66',
    'phase177_r6_general_suspension_public/provider.py': 'e4facbab76f9c747ded8bbfa89da6dd490bc95a8',
    'phase179_r31_multiple_equality_public/tests/test_public.py': '3b015b5597458961204e6ac63a013ec6f0f08620',
    'phase174_r3_r6_r3_common_narrative/tests/test_projection.py': 'bf1dbf8e4f5fdf4f035901f9addb218262e37aca',
}
OLD_LAYOUT = '''def format_complete_proof_sentences(lines: list[str], model) -> list[str]:
    """Keep the original tree/citations; alter only completed narrative prose."""
    from phase174_r3_r7_r70_verified_narrative_projection.projection import (
        project_verified_general_narrative,
    )
    from phase175_r3r11_cited_hopf_narrative.projection import (
        project_verified_source_and_hopf_summary,
    )
    combined = project_verified_general_narrative(
        combine_adjacent_verified_eta_sentences(lines, model), model,
    )
    cited = project_verified_source_and_hopf_summary(combined, model)
    formatted = split_completed_proof_sentences(cited)
    from phase176_r3r56_cited_source_display_isolated.projection import (
        project_cited_sources,
    )
    markdown = "\\n".join(formatted)
    projected = project_cited_sources(markdown, model)
    from phase176_r3r57_composite_hopf_display_isolated.projection import (
        project_composite_hopf_chain,
    )
    compressed, _ = project_composite_hopf_chain(projected, model)
    from phase176_r3r58_finite_cyclic_lift_display_isolated.projection import (
        project_finite_cyclic_lift,
    )
    explained, _ = project_finite_cyclic_lift(compressed, model)
    from phase176_r3r59r3_definitional_suspension_elision_isolated.projection import (
        project_definitional_suspension_elision,
    )
    elided, _ = project_definitional_suspension_elision(explained, model)
    from phase176_r3r60r1_citation_premise_elision_isolated.projection import (
        project_citation_premise_elision,
    )
    simplified, _ = project_citation_premise_elision(elided, model)
    return formatted if simplified == markdown else simplified.split("\\n")'''
NEW_LAYOUT = OLD_LAYOUT.replace('    return formatted if simplified == markdown else simplified.split("\\n")', '''    from phase179_r33_common_equality_chain_renderer.projection import (
        project_multiple_suspension_chain,
    )
    result = formatted if simplified == markdown else simplified.split("\\n")
    return project_multiple_suspension_chain(result, model)''')
OLD_CYCLIC = r'''def project_verified_cyclic_extension_reason(statement: object, step: object) -> str | None:
    """Explain |B| and the generator using exactly the three proved premises.

    This deliberately does not repeat B=Z/(2m){b}: the separately certified
    final group relation remains the only displayed conclusion of that form.
    """
    if (
        not isinstance(statement, CyclicStructureStatement)
        or not isinstance(step, ProofStep)
        or step.rule is not ProofRule.INFERENCE
        or step.conclusion != statement
        or len(step.premises) != 3
    ):
        return None
    index_step, prior_step, double_step = step.premises
    if (
        index_step.rule is not ProofRule.INFERENCE
        or double_step.rule is not ProofRule.INFERENCE
        or prior_step.rule not in (ProofRule.GIVEN, ProofRule.INFERENCE)
        or not isinstance(index_step.conclusion, Toda48IndexTwoDoubleSuspensionStatement)
        or toda48_delta_goal(index_step.conclusion) is None
        or finite_index_two_cyclic_conclusion(
            index_step.conclusion, prior_step.conclusion, double_step.conclusion
        ) != statement
    ):
        return None
    from phase168_r3_27_typed_statement_projection import element_tex, group_tex

    source = group_tex(index_step.conclusion.map.source_group)
    target = group_tex(statement.group)
    if source is None or target is None:
        return None
    size = prior_step.conclusion.rhs.order
    order = statement.order
    index = index_step.conclusion.quotient_order
    if type(size) is not int or type(index) is not int or order != index * size:
        return None
    generator = element_tex(statement.generator)
    reason = (
        rf"位数 ${size}$ の巡回群 ${source}$ が単射 $E^2$ により "
        rf"${target}$ に指数 ${index}$ で入り, 証明済みの二倍関係が "
        rf"その生成元を与える. よって "
        rf"$|{target}|={index}\cdot {size}={order}$."
    )
    if generator is not None:
        reason += rf" また, ${generator}$ は位数 ${order}$ を持ち, この群を生成する."
    return reason'''
NEW_CYCLIC = OLD_CYCLIC.replace(r'''    reason = (
        rf"位数 ${size}$ の巡回群 ${source}$ が単射 $E^2$ により "
        rf"${target}$ に指数 ${index}$ で入り, 証明済みの二倍関係が "
        rf"その生成元を与える. よって "
        rf"$|{target}|={index}\cdot {size}={order}$."
    )''',r'''    reason = rf"よって $|{target}|={index}\cdot {size}={order}$."''')


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def gt(*args):
    return git(*args).decode('utf-8').strip()


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def norm(raw):
    return raw.replace(b'\r\n', b'\n')


def plan():
    require(gt('branch','--show-current') == 'develop', 'DEVELOP_REQUIRED')
    head = gt('rev-parse','HEAD')
    require(head == gt('rev-parse','origin/develop'), 'REMOTE_HEAD_MISMATCH')
    require(subprocess.run(['git','merge-base','--is-ancestor',HEAD,head],cwd=ROOT).returncode == 0,
            'R33_BASE_NOT_ANCESTOR')
    require(not git('diff','--cached','--name-only'), 'STAGED_CHANGES_PRESENT')
    # Permit only the preceding R32 audit files if the user already committed R32.
    def preceding(path):
        return (path == 'phase179_r30_stable_family_equality_audit/tests/test_audit.py'
                or path.startswith('phase179_r32_final_verified_proof_audit/')
                or path == '.pytest_cache/v/cache/nodeids')
    for path in gt('diff','--name-only',HEAD,head).splitlines():
        require(preceding(path), 'UNREVIEWED_COMMITTED_CHANGE: '+path)
    for path in gt('diff','--name-only','HEAD').splitlines():
        require(preceding(path) or path in (LAYOUT,CYCLIC), 'UNRELATED_TRACKED_CHANGE: '+path)
    result = []
    for path, pin in PINS.items():
        require(gt('rev-parse','HEAD:'+path) == pin, 'PIN_MISMATCH: '+path)
        base = norm(git('show','HEAD:'+path))
        actual = (ROOT/path).read_bytes()
        if path not in (LAYOUT,CYCLIC):
            require(norm(actual) == base, 'WORKTREE_MISMATCH: '+path)
            continue
        old, new = (OLD_LAYOUT,NEW_LAYOUT) if path == LAYOUT else (OLD_CYCLIC,NEW_CYCLIC)
        require(old != new and base.decode('utf-8').count(old)==1, 'ANCHOR_MISMATCH: '+path)
        updated = base.decode('utf-8').replace(old,new,1)
        ast.parse(updated)
        require(norm(actual) in (base,updated.encode('utf-8')), 'WORKTREE_MISMATCH: '+path)
        result.append((ROOT/path,updated,b'\r\n' in actual))
    return result


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--dry-run',action='store_true')
    args=parser.parse_args()
    changes=plan()
    for path,updated,crlf in changes:
        if not args.dry_run:
            path.write_bytes((updated.replace('\n','\r\n') if crlf else updated).encode('utf-8'))
        print('R33_CHANGE='+str(path.relative_to(ROOT)))
    print('R33_SOURCE_PINS=VERIFIED')
    print('R33_NEW_MATH_RULES=0')
    print('R33_NEW_GIVEN_COUNT=0')
    print('R33_NEW_PUBLIC_SEARCH_RULES=0')


if __name__=='__main__':
    main()

```

## run.ps1

```powershell
param([switch]$DryRun)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Push-Location $root
try {
    $installer = Join-Path $PSScriptRoot 'changes.py'
    if ($DryRun) {
        python $installer --dry-run
        if ($LASTEXITCODE -ne 0) { throw 'R33 DryRun failed' }
        Write-Output 'PHASE179_R33_GATE=PASS_PHASE179_R33_DRYRUN'
        return
    }
    python $installer
    if ($LASTEXITCODE -ne 0) { throw 'R33 installation failed' }
    $groups = @(
        'phase179_r33_common_equality_chain_renderer/tests/test_display.py',
        'phase174_r3_r6_r3_common_narrative/tests/test_projection.py',
        'phase179_r29_common_direct_sum_renderer/tests/test_display.py',
        'phase179_r32_final_verified_proof_audit/tests/test_final_audit.py'
    )
    foreach ($group in $groups) {
        Write-Output "PHASE179_R33_TEST_GROUP=$group"
        python -m pytest -q -s -p no:cacheprovider $group
        if ($LASTEXITCODE -ne 0) { throw "R33 pytest failed: $group" }
    }
    git diff --check
    if ($LASTEXITCODE -ne 0) { throw 'R33 diff check failed' }
    Write-Output 'PHASE179_R33_FULL_PYTEST=NOT_RUN'
    Write-Output 'PHASE179_R33_GATE=PASS_PHASE179_R33_COMMON_EQUALITY_CHAIN_RENDERER'
} finally { Pop-Location }

```

