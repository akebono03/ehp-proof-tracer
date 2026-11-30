# Phase 179 R11R1R3 — 変更関数・テスト全文（累積）

既存の本体・履歴ファイルのトップレベル import に変更はない。修正した関数の内部 import は全文に含む。今回の復旧に限り、旧テスト関数を GitHub の R11 と一致する形に戻す。以下は修正後の全置換単位および追加モジュール。

## `toda_conclusion_latex_renderer.py`

```python
def render_generated_subgroup_latex(generator_latex: str) -> str:
    """Format a generated subgroup, not a set or a group-order assertion."""
    return rf"\{{{generator_latex}\}}"


def render_repository_conclusion_latex(conclusion) -> str:
    """Render established Relation, membership and Expression forms unchanged."""
    # Render subgroup generation, not an assertion of infinite cyclic order.
    from phase165_r12_r2_quotient_rules import KernelMultipleStatement
    from phase168_r3_27_typed_statement_projection import (
        element_tex, group_tex, map_symbol_tex,
    )
    if type(conclusion) is KernelMultipleStatement:
        mapping = conclusion.map
        source = group_tex(getattr(mapping, "source_group", None))
        target = group_tex(getattr(mapping, "target_group", None))
        symbol = map_symbol_tex(mapping)
        generator = element_tex(conclusion.source_generator)
        if (source is not None and target is not None and symbol is not None
                and generator is not None and type(conclusion.multiple) is int
                and conclusion.multiple >= 1
                and conclusion.domain == mapping.source_group):
            return (rf"\ker({symbol}:{source}\to {target})=" +
                    render_generated_subgroup_latex(f"{conclusion.multiple}{generator}"))
        raise TypeError("unsupported typed kernel multiple for LaTeX rendering")
    if isinstance(conclusion, Relation):
        if conclusion.relation_type is not RelationType.EQUALITY:
            raise ValueError(
                "only equality Relation conclusions are supported in Phase 99-18"
            )
        return (
            _render_repository_conclusion_value_latex(conclusion.lhs)
            + " = "
            + _render_repository_conclusion_value_latex(conclusion.rhs)
        )
    if isinstance(
        conclusion,
        (TodaBracketMembershipStatement, TodaBracketMembershipTheoremStatement),
    ):
        return (
            render_toda_expression_latex(conclusion.element)
            + r" \in "
            + render_toda_expression_latex(conclusion.bracket)
        )
    if isinstance(conclusion, Expression):
        return render_toda_expression_latex(conclusion)
    raise TypeError("unsupported repository conclusion for LaTeX rendering")
```

## `phase176_r3r58_finite_cyclic_lift_display_isolated/projection.py`

```python
def project_finite_cyclic_lift(markdown, model):
    """Insert only the missing justification immediately before the unique root."""
    matched = match_lift(model)
    if matched is None:
        return markdown, {}
    steps, indices, visible_image, exactness_number = matched
    injective, exact, codomain, kernel, image, lift, root = steps
    lines = markdown.splitlines()
    if lines.count('証明') != 1:
        return markdown, {}
    boundary = lines.index('証明')
    body = [(i, line) for i, line in enumerate(lines) if i > boundary and line.strip()]
    texts = [_rendered_sentence(s) for s in (injective, codomain, kernel, visible_image, root)]
    if any(s is None for s in texts):
        return markdown, {}
    # Require the five displayed facts, allowing the existing citations on
    # the codomain statement. No matching by bare generator text.
    codomain_numbers = model.step_citation_numbers[indices[2]]
    if codomain.rule is ProofRule.GIVEN:
        if not codomain_numbers or any(not any(c.number == n and indices[2] in c.step_indices
                                             for c in model.citations) for n in codomain_numbers):
            return markdown, {}
        texts[1] = ', '.join(f'[R{n}]' for n in codomain_numbers) + 'より, ' + texts[1]
    elif codomain.rule is not ProofRule.INFERENCE or codomain_numbers:
        return markdown, {}
    texts[4] = '以上より, ' + texts[4]
    anchors = [[i for i, line in body if line == text] for text in texts]
    if any(len(items) != 1 for items in anchors):
        return markdown, {}
    positions = tuple(items[0] for items in anchors)
    if positions != tuple(sorted(set(positions))) or any(
            line.strip() for line in lines[positions[3]+1:positions[4]]):
        return markdown, {}
    terms = relation_terms(visible_image)
    if terms is None or relation_terms(image) != terms:
        return markdown, {}
    m, q, order = codomain.conclusion.rhs.order, kernel.conclusion.multiple, lift.conclusion.order
    if order != m // gcd(m, q):
        return markdown, {}
    from toda_conclusion_latex_renderer import render_generated_subgroup_latex
    multiple = terms[1]
    subgroup = render_generated_subgroup_latex(multiple)
    reasons = (
        rf'完全性より, $\operatorname{{Im}} H=\ker\Delta={subgroup}$.',
        rf'この部分群の位数は $\operatorname{{ord}}({multiple})=\frac{{{m}}}{{\gcd({m},{q})}}={order}$.',
        rf'$H$ は単射であり, 直前に求めた像がこの部分群を生成するので, その原像が位数 ${order}$ の生成元となる.',
    )
    if any(reason in lines for reason in reasons):
        return markdown, {}
    output = lines[:positions[4]] + [part for reason in reasons for part in (reason, '')] + lines[positions[4]:]
    projected = '\n'.join(output) + ('\n' if markdown.endswith('\n') else '')
    return projected, {'lift_index': indices[5], 'root_index': indices[6],
                       'premise_indices': list(indices[:5]), 'exactness_reference': exactness_number,
                       'codomain_order': m, 'kernel_multiple': q, 'subgroup_order': order,
                       'added_sentences': list(reasons)}
```

## `phase165_r12_r34_r2_semantic_narrative.py`

```python
def semantic_completed_lines(steps, root, target, statement_math, label, citation_numbers):
    """Render completed ancestry; never infer a statement or invent a citation."""
    from toda_group_proof_narrative_shared_components import _render_generic_narrative_step
    from phase165_r12_r2_quotient_rules import HomomorphismPresentationStatement
    from map_property_rules import ImageWholeStatement, SurjectiveMapStatement
    from phase165_r14_r6_generic_iso import MapSurjective
    from toda_rules import TodaProp42ExactnessStatement
    from toda_conclusion_latex_renderer import render_generated_subgroup_latex

    output = []
    mentioned = set()
    primary_exactness = None
    for step in steps:
        statement = step.conclusion
        if isinstance(statement, TodaProp42ExactnessStatement):
            window = statement.window
            if target in (window.source_term, window.middle_term, window.target_term):
                if window.middle_term == target or primary_exactness is None:
                    primary_exactness = step
    seen_exactness = False
    quoted_earlier = set()
    seen_equalities = []
    for step in steps:
        if step is root:
            continue
        statement = step.conclusion
        rule = str(getattr(getattr(step, "inference_rule", None), "name", "") or "")
        locator = label(step) if step.rule is ProofRule.GIVEN else None
        # Never silently suppress an uncited proof leaf.
        if step.rule is ProofRule.GIVEN and locator is None:
            output.extend(["要出典確認（証明木の GIVEN）: " + statement_math(statement), ""])
            continue
        # Cite the fixed literature in the reference section, not once more as raw prose.
        if step.rule is ProofRule.GIVEN:
            continue
        if isinstance(statement, TodaProp42ExactnessStatement):
            if not seen_exactness and step is primary_exactness:
                try:
                    from map_facts import EHP_E_MAP, EHP_H_MAP
                    w = statement.window
                    if w.first_map == EHP_E_MAP and w.second_map == EHP_H_MAP:
                        output.extend(["EHP 完全列 $"+_group(w.source_term)+r"\xrightarrow{E}"+_group(w.middle_term)+r"\xrightarrow{H}"+_group(w.target_term)+"$ を考える。",""])
                    else:
                        output.extend(["EHP 完全性を用いる。",""])
                except (AttributeError, TypeError):
                    output.extend(["EHP 完全性を用いる。", ""])
                seen_exactness = True
            continue
        # A completed earlier-group statement can be cited without replaying its steps
        # only when its actual inference proof tree is preserved as an ancestor.
        if (isinstance(statement, Relation) and statement.relation_type is RelationType.EQUALITY
                and isinstance(statement.lhs, TodaPrimaryGroup) and statement.lhs != target
                and isinstance(statement.rhs, FreeCyclicGroup)
                and step.rule is ProofRule.INFERENCE):
            earlier = statement.lhs
            if earlier not in quoted_earlier:
                quoted_earlier.add(earlier)
                output.extend(["先に導出した " + statement_math(statement) + " を用いる。", ""])
            continue
        if isinstance(statement, KernelMultipleStatement):
            expression = _element(statement.source_generator)
            output.extend([r"完全性より, $\ker E="+render_generated_subgroup_latex(str(statement.multiple)+expression)+"$ である。", ""])
            continue
        if isinstance(statement, QuotientIsomorphismStatement):
            output.extend(["全射性と核の決定から、準同型定理より " +
                "$"+_group(statement.codomain)+r"\cong "+_group(statement.domain)+"/"+render_generated_subgroup_latex(str(statement.multiple)+_element(statement.source_generator))+"$ を得る。", ""])
            continue
        if isinstance(statement, CyclicStructureStatement):
            if statement.group == target:
                # The typed final group relation presents this conclusion.
                pass
            continue
        if isinstance(statement, (ImageWholeStatement, SurjectiveMapStatement, MapSurjective)):
            if "surjective" not in mentioned:
                mentioned.add("surjective")
                output.extend(["完全性と後続項の消滅より, $E$ は全射である。", ""])
            continue
        if isinstance(statement, HomomorphismPresentationStatement):
            continue
        if rule in ("infinite cyclic quotient structure", "proved free cyclic group relation implies infinite cyclic structure",
                    "first isomorphism theorem for generated kernel", "EHP exactness implies image equals kernel",
                    "EHP Delta image and exactness imply concrete suspension kernel",
                    "certified cyclic suspension kernel entails kernel multiple",
                    "cited eta generator suspension yields presentation in target notation"):
            continue
        # Detailed derivations of a different group should not flood the current body;
        # they remain fully present in the immutable ProofStep ancestry.
        if isinstance(statement, Relation) and isinstance(statement.lhs, TodaPrimaryGroup) and statement.lhs != target:
            continue
        # Deduplicate equal typed equations, including reversed sides.
        # Unrecognized representations are kept, never guessed equivalent.
        if isinstance(statement, Relation) and statement.relation_type is RelationType.EQUALITY:
            pair = (statement.lhs, statement.rhs)
            if any((pair[0] == previous[0] and pair[1] == previous[1])
                   or (pair[0] == previous[1] and pair[1] == previous[0])
                   for previous in seen_equalities):
                continue
            seen_equalities.append(pair)
        text = _render_generic_narrative_step(step)
        if text and not (text == rule and text.isascii()):
            if text not in mentioned and "数式表示未対応" not in text:
                mentioned.add(text)
                output.extend([text, ""])
    return output
```

## `phase176_r3r47_finite_cyclic_kernel_frontier/tests/test_frontier.py`

```python
@pytest.mark.parametrize('q,n,m', [(6,2,4),(9,5,2),(13,6,8)])
def test_kernel_display_is_generic_subgroup_not_free_cyclic_claim(q,n,m):
    kernel, _, _ = kernel_fixture(q,n,m)
    direct = render_repository_conclusion_latex(kernel)
    latex, fallback = _group_proof_statement_latex(kernel)
    assert fallback is None and latex == direct
    assert r'\ker(\Delta:' in latex
    assert rf'\pi_{{{q+2}}}^{{{2*n+1}}}' in latex
    assert rf'\pi_{{{q}}}^{{{n}}}' in latex
    assert rf'\{{{m}' in latex and latex.endswith(r'\}')
    assert r'\langle' not in latex and r'\rangle' not in latex
    assert r'\mathbb{Z}' not in latex
```

```python
def test_suspension_kernel_display_also_supported():
    domain = TodaPrimaryGroup(8,4)
    generator = HomotopyElement('a',4,8,4,GeneratorSymbol('ν',4))
    goal = KernelMultipleStatement(TodaSuspensionMap(domain,TodaPrimaryGroup(9,5)), domain,generator,2)
    latex, fallback = _group_proof_statement_latex(goal)
    assert fallback is None and r'\ker(E:' in latex
    assert r'\{2' in latex and latex.endswith(r'\}')
    assert r'\langle' not in latex and r'\rangle' not in latex
```

```python
def test_renderer_patch_is_idempotent_and_fails_closed():
    from phase179_r11r1_generator_notation.apply import historical_source
    current = TARGET.read_bytes()
    historical = historical_source(TARGET.name, current)
    assert updated_source(historical) == historical
    with pytest.raises(ValueError,match='UNREVIEWED_RENDERER_BASELINE'):
        updated_source(historical.replace(b'\r\n', b'\n') + b'\n# unreviewed\n')
    with pytest.raises(ValueError):
        historical_source(TARGET.name, current + b'\n# unreviewed\n')
```

## `phase176_r3r53_common_kernel_renderer/tests/test_common_kernel.py`

```python
@pytest.mark.parametrize('q,n,m', [(6,2,4),(9,5,2),(13,6,8)])
def test_complete_trace_and_shared_kernel_agree(q,n,m):
    goal, _, _ = kernel_fixture(q,n,m)
    direct = render_repository_conclusion_latex(goal)
    assert typed_sentence(goal, rendering_fixture(goal)) == '$' + direct + '$.'
    assert _group_proof_statement_latex(goal) == (direct, None)
    assert rf'\{{{m}' in direct and direct.endswith(r'\}')
    assert r'\langle' not in direct and r'\rangle' not in direct
    assert r'\mathbb{Z}' not in direct
```

```python
def test_suspension_kernel_uses_same_shared_renderer():
    domain = TodaPrimaryGroup(8,4)
    generator = HomotopyElement('a',4,8,4,GeneratorSymbol('ν',4))
    goal = KernelMultipleStatement(TodaSuspensionMap(domain,TodaPrimaryGroup(9,5)),domain,generator,2)
    direct = render_repository_conclusion_latex(goal)
    assert r'\ker(E:' in direct and r'\{2' in direct and direct.endswith(r'\}')
    assert typed_sentence(goal, rendering_fixture(goal)) == '$' + direct + '$.'
```

```python
def test_patch_idempotent_and_preserves_every_other_byte():
    # The current projection has later Phase changes. Replay R53 on its
    # original Git blob rather than weakening the original byte guard.
    import subprocess
    from phase176_r3r53_common_kernel_renderer.apply import PIN, ROOT
    original = subprocess.check_output(['git', 'cat-file', 'blob', PIN], cwd=ROOT)
    raw = updated_source(original)
    assert updated_source(raw) == raw
    text = raw.decode('utf-8').replace('\r\n','\n')
    assert text.count(NEW) == 1 and OLD not in text
    baseline = text.replace(NEW,OLD,1)
    for eol in ('\n','\r\n'):
        before = baseline.replace('\n', eol).encode('utf-8')
        after = text.replace('\n', eol).encode('utf-8')
        assert updated_source(before) == after
        assert updated_source(after) == after
    with pytest.raises(ValueError):
        updated_source(raw+b'\n# unrelated change\n')
```

## `phase176_r3r52_complete_renderer_boundary/tests/test_boundary.py`

```python
@pytest.mark.parametrize('q,n,m', [(6,2,4),(9,5,2),(13,6,8)])
def test_kernel_common_renderer_is_subgroup_and_projection_is_classifiable(q,n,m):
    goal, _, _ = kernel_fixture(q,n,m)
    # This is only a rendering fixture, not a proof accepted by search.
    step = ProofStep(goal, (), ProofRule.INFERENCE)
    direct = render_repository_conclusion_latex(goal)
    rhs = direct.split('=', 1)[1]
    assert rhs.startswith(rf'\{{{m}') and rhs.endswith(r'\}')
    assert r'\mathbb{Z}' not in rhs and r'\langle' not in rhs
    assert typed_sentence(goal, step) == '$' + direct + '$.'
```

## `phase168_r3_27_typed_projection/tests/test_phase168_r3_27_typed_projection.py`

```python
def test_pi43_existing_typed_output_maintained():
    text = _render(3, 1)
    assert "準同型定理" in text
    assert r"\ker(E:\pi_{3}^{2}\to \pi_{4}^{3})=\{2\eta_{2}\}" in text
    assert r"\pi_{4}^{3} = \mathbb{Z}/2\{\eta_{3}\}" in text
    assert text.count("次の完全列を考える") == 1
```

## `phase176_r3r53r1_historical_kernel_test/tests/test_patch.py`

```python
def test_historical_test_patch_idempotent_and_fail_closed():
    from phase176_r3r53r1_historical_kernel_test.apply import ROOT
    from phase179_r11r1_generator_notation.apply import historical_source
    raw = historical_source(TARGET.relative_to(ROOT).as_posix(), TARGET.read_bytes())
    assert updated_source(raw) == raw
    source = raw.decode('utf-8').replace('\r\n','\n')
    assert source.count(NEW) == 1 and OLD not in source
    base = source.replace(NEW,OLD,1)
    for eol in ('\n','\r\n'):
        before = base.replace('\n',eol).encode('utf-8')
        after = source.replace('\n',eol).encode('utf-8')
        assert updated_source(before) == after
        assert updated_source(after) == after
    with pytest.raises(ValueError):
        updated_source(raw+b'\n# unknown edit\n')
```

## `phase176_r3r58r1_public_finite_cyclic_lift_display/apply.py`

```python
def planned_changes():
    changes = {}
    for path in PINS:
        raw = (ROOT / path).read_bytes()
        changes[path] = (raw, updated_source(path, raw))
    applied = {raw == new for raw, new in changes.values()}
    if len(applied) != 1:
        raise RuntimeError('PARTIALLY_APPLIED_R58R1')
    if any(raw != new for raw, new in r57_stage_changes().values()):
        raise RuntimeError('R57R1_NOT_APPLIED')
    raw = (ROOT / PROJECTION).read_bytes()
    source, _ = normalize(raw)
    pin = '408e517adb9af0053b7bee84dd4297254eb35d2b'
    if not pinned(source, pin):
        # Only an exact R11R1 successor may be inverse-verified here.
        from phase179_r11r1_generator_notation.apply import historical_source
        source, _ = normalize(historical_source(PROJECTION, raw))
        if not pinned(source, pin):
            raise RuntimeError('R58_PROJECTION_CHANGED')
    return changes
```

## `phase176_r3r57_composite_hopf_display_isolated/audit.py`

```python
def capture():
    import phase168_r3_5_model_renderer as renderer
    from phase179_r11r1_generator_notation.historical_compat import historical_kernel_style
    original = renderer.render_model_backed_narrative_markdown
    original_style = baseline.prior.kernel_style
    captured = []

    def observed(result, model):
        before = baseline.snapshot(model)
        markdown = original(result, model)
        if before != baseline.snapshot(model):
            raise RuntimeError('MODEL_MUTATED')
        captured.append((result, model, markdown))
        return markdown

    # Keep the pinned historical audit file intact. Extend only its lexical
    # classifier during this real audit; never replace the proof or its text.
    with patch.object(renderer, 'render_model_backed_narrative_markdown', observed), \
         patch.object(baseline.prior, 'kernel_style',
                      lambda value: historical_kernel_style(value, original_style)):
        report, actual, partial = baseline.observe()
    complete = [row for row in captured if row[0].status is ProofSearchStatus.COMPLETE]
    incomplete = [row for row in captured if row[0].status is not ProofSearchStatus.COMPLETE]
    if len(complete) != 1 or len(incomplete) != 1 or complete[0][2] != actual or incomplete[0][2] != partial:
        raise RuntimeError('UNEXPECTED_PUBLIC_CAPTURE')
    return report, complete[0], incomplete[0]
```

## 復元する旧テスト `phase176_r3r58r1_public_finite_cyclic_lift_display/tests/test_connection.py`

```python
def test_prior_stage_is_preserved():
    from phase176_r3r59r4_public_definitional_suspension_elision.apply import previous_stage
    with previous_stage():
        assert all(raw == new for raw, new in planned_changes().values())
        assert all(raw == new for raw, new in r57_stage_changes().values())
```

## 新規パッケージ `apply.py` 全文

```python
"""Apply only exact, reviewed rendering and regression-test functions."""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
from pathlib import Path
import subprocess

PACKAGE = Path(__file__).resolve().parent
ROOT = PACKAGE.parent
R10 = '4646056c878eaac6493ef63f48e41fc4a01a9c98'
R11 = 'phase179_r11_lemma513_public_completion/'
PATCHES = json.loads((PACKAGE / 'patches.json').read_text(encoding='utf-8'))


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT).decode('utf-8').strip()


def blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode('ascii') + b'\0' + raw).hexdigest()


def normalize(raw):
    lf = raw.replace(b'\r\n', b'\n')
    if b'\r' in lf or (b'\r\n' in raw and raw != lf.replace(b'\n', b'\r\n')):
        raise ValueError('MIXED_LINE_ENDINGS')
    return lf.decode('utf-8'), '\r\n' if b'\r\n' in raw else '\n'


def reviewed_sources(path, raw, *, spec=None):
    """Return exact pre/post text bytes; accept only the reviewed two states."""
    text, eol = normalize(raw)
    spec = PATCHES[path] if spec is None else spec
    baseline = text
    states = set()
    for replacement in spec['replacements']:
        old, new = replacement['old'], replacement['new']
        counts = baseline.count(old), baseline.count(new)
        if counts == (1, 0):
            states.add('before')
        elif counts == (0, 1):
            states.add('after')
            baseline = baseline.replace(new, old, 1)
        else:
            raise ValueError('UNREVIEWED_FUNCTION:' + path)
    if len(states) != 1:
        raise ValueError('PARTIALLY_APPLIED_FILE:' + path)
    if spec['sha'] not in (blob(baseline.encode('utf-8')),
                           blob(baseline.replace('\n', '\r\n').encode('utf-8'))):
        raise ValueError('UNREVIEWED_FILE_BLOB:' + path)
    changed = baseline
    for replacement in spec['replacements']:
        changed = changed.replace(replacement['old'], replacement['new'], 1)
    if text not in (baseline, changed):
        raise ValueError('UNREVIEWED_OR_MOVED_REPLACEMENT:' + path)
    ast.parse(changed, filename=path)
    return (baseline.replace('\n', eol).encode('utf-8'),
            changed.replace('\n', eol).encode('utf-8'))


def historical_source(path, raw):
    """Inverse-verify R11R1 before replaying an earlier historical installer."""
    return reviewed_sources(path, raw)[0]


def updated_source(path, raw):
    return reviewed_sources(path, raw)[1]


def planned_changes():
    if git('branch', '--show-current') != 'develop':
        raise RuntimeError('DEVELOP_REQUIRED')
    if git('rev-parse', 'HEAD') != git('rev-parse', 'origin/develop'):
        raise RuntimeError('COMMIT_AND_PUSH_R11_FIRST')
    if subprocess.call(['git', 'merge-base', '--is-ancestor', R10, 'HEAD'], cwd=ROOT):
        raise RuntimeError('R10_ANCESTRY_REQUIRED')
    if not git('ls-tree', '-r', '--name-only', 'HEAD', '--', R11):
        raise RuntimeError('R11_NOT_COMMITTED')
    unrelated = set(git('diff', '--name-only', 'HEAD').splitlines()) - set(PATCHES)
    if unrelated:
        raise RuntimeError('UNRELATED_TRACKED_CHANGES:' + ','.join(sorted(unrelated)))
    changes = {}
    for path in PATCHES:
        raw = (ROOT / path).read_bytes()
        changes[path] = (raw, updated_source(path, raw))
    if len({raw == new for raw, new in changes.values()}) != 1:
        raise RuntimeError('PARTIALLY_APPLIED_R11R1')
    return changes


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    changes = planned_changes()
    print('PHASE179_R11R1_HEAD=' + git('rev-parse', 'HEAD'))
    print('PHASE179_R11R1_CHANGED_FILE_COUNT=' + str(sum(a != b for a, b in changes.values())))
    if not args.dry_run:
        if any((ROOT / path).read_bytes() != raw for path, (raw, _) in changes.items()):
            raise RuntimeError('SOURCE_CHANGED_DURING_PREFLIGHT')
        written = []
        try:
            for path, (raw, new) in changes.items():
                if raw != new:
                    written.append(path)
                    (ROOT / path).write_bytes(new)
        except BaseException:
            for path in reversed(written):
                (ROOT / path).write_bytes(changes[path][0])
            raise
    print('PHASE179_R11R1_PATCH=' + ('DRYRUN_PASS' if args.dry_run else 'APPLIED_OR_ALREADY_PRESENT'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
```

## 新規パッケージ `recover.py` 全文

```python
"""Recover an applied R11R1 without overwriting its real pre-change audit."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess

from phase179_r11r1_generator_notation.apply import (
    PACKAGE, ROOT, R10, R11, PATCHES, git, reviewed_sources,
)

OBSOLETE = json.loads((PACKAGE / 'obsolete_test_patch.json').read_text(encoding='utf-8'))
RECOVERY_PATHS = (
    'phase176_r3r58r1_public_finite_cyclic_lift_display/apply.py',
    'phase176_r3r57_composite_hopf_display_isolated/audit.py',
)
OLD_KERNEL = r'\ker(\Delta:\pi_{12}^{9}\to \pi_{10}^{4})=\langle 4\nu_{9}\rangle'


def check_saved_baseline(folder):
    """Require the original R11 audit, not a new audit after the patch."""
    path = folder / 'before.json'
    if not path.is_file():
        raise RuntimeError('ORIGINAL_R11R1_BASELINE_MISSING:' + str(path))
    report = json.loads(path.read_text(encoding='utf-8'))
    expected = {'status': 'complete', 'web_key': 'generic-complete-proof',
                'trust_verified': True, 'open_goal_count': 0, 'target_given_count': 0,
                'proven_step_count': 13, 'model_citation_count': 6}
    if (report.get('head') != git('rev-parse', 'HEAD')
            or report.get('direct') != OLD_KERNEL
            or any(report.get('proof', {}).get(k) != v for k, v in expected.items())
            or any(OLD_KERNEL not in report.get(k, '') for k in ('complete', 'partial_prefix'))
            or not report.get('citation_rows')
            or not report.get('proof', {}).get('tree')):
        raise RuntimeError('ORIGINAL_R11R1_BASELINE_INVALID')
    return path


def recovery_changes():
    """Accept only exact R11R1 or corrected states, with no unrelated edits."""
    if git('branch', '--show-current') != 'develop':
        raise RuntimeError('DEVELOP_REQUIRED')
    if git('rev-parse', 'HEAD') != git('rev-parse', 'origin/develop'):
        raise RuntimeError('COMMIT_AND_PUSH_R11_FIRST')
    if subprocess.call(['git', 'merge-base', '--is-ancestor', R10, 'HEAD'], cwd=ROOT):
        raise RuntimeError('R10_ANCESTRY_REQUIRED')
    if not git('ls-tree', '-r', '--name-only', 'HEAD', '--', R11):
        raise RuntimeError('R11_NOT_COMMITTED')
    obsolete = OBSOLETE['path']
    unrelated = set(git('diff', '--name-only', 'HEAD').splitlines()) - set(PATCHES) - {obsolete}
    if unrelated:
        raise RuntimeError('UNRELATED_TRACKED_CHANGES:' + ','.join(sorted(unrelated)))
    changes = {}
    for path in PATCHES:
        raw = (ROOT / path).read_bytes()
        before, after = reviewed_sources(path, raw)
        if path in RECOVERY_PATHS:
            changes[path] = (raw, after)
        elif raw != after:
            raise RuntimeError('ORIGINAL_R11R1_NOT_APPLIED:' + path)
    raw = (ROOT / obsolete).read_bytes()
    before, after = reviewed_sources(obsolete, raw, spec=OBSOLETE['spec'])
    changes[obsolete] = (raw, before)
    return changes


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--folder', required=True, type=Path)
    args = parser.parse_args()
    baseline = check_saved_baseline(args.folder)
    baseline_raw = baseline.read_bytes()
    changes = recovery_changes()
    if not args.dry_run:
        if (baseline.read_bytes() != baseline_raw
                or any((ROOT / path).read_bytes() != raw for path, (raw, _) in changes.items())):
            raise RuntimeError('SOURCE_OR_BASELINE_CHANGED_DURING_PREFLIGHT')
        written = []
        try:
            for path, (raw, new) in changes.items():
                if raw != new:
                    written.append(path)
                    (ROOT / path).write_bytes(new)
        except BaseException:
            for path in reversed(written):
                (ROOT / path).write_bytes(changes[path][0])
            raise
    print('PHASE179_R11R1R1_HEAD=' + git('rev-parse', 'HEAD'))
    print('PHASE179_R11R1R1_ORIGINAL_BASELINE=PRESERVED')
    print('PHASE179_R11R1R1_RECOVERY_FILE_COUNT=' + str(sum(a != b for a, b in changes.values())))
    print('PHASE179_R11R1R1_PATCH=' + ('DRYRUN_PASS' if args.dry_run else 'APPLIED_OR_ALREADY_PRESENT'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
```

## 新規パッケージ `historical_compat.py` 全文

```python
"""A lexical adapter for the pinned R3R53 historical audit only."""


def historical_kernel_style(value, previous_classifier):
    """Accept the reviewed brace notation without rewriting any rendered text.

    Preserve every already recognized historical classification. Do not infer
    subgroup structure from this display or alter any ProofStep.
    """
    style = previous_classifier(value)
    if style != 'other':
        return style
    if not isinstance(value, str) or r'\ker' not in value or '=' not in value:
        return style
    rhs = value.rsplit('=', 1)[1].strip()
    if rhs.endswith('$.'):
        rhs = rhs[:-2].rstrip()
    elif rhs.endswith('$'):
        rhs = rhs[:-1].rstrip()
    if (rhs.startswith(r'\{') and rhs.endswith(r'\}')
            and rhs[2:-2].strip()
            and r'\mathbb{Z}' not in rhs
            and r'\langle' not in rhs and r'\rangle' not in rhs):
        return 'subgroup'
    return style
```

## 新規パッケージ `tests/test_generator_notation.py` 全文

```python
"""Display fixtures only; the separate audit checks the real accepted proof."""
from dataclasses import replace

import pytest

from expression import GeneratorSymbol, HomotopyElement
from homotopy_groups import TodaPrimaryGroup, TodaSuspensionMap
from phase165_r12_r2_quotient_rules import KernelMultipleStatement
from phase165_r12_r34_r2_semantic_narrative import semantic_completed_lines
from phase168_r3_27_typed_statement_projection import typed_sentence
from phase176_r3r47_finite_cyclic_kernel_frontier.tests.test_frontier import kernel_fixture
from phase176_r3r58_finite_cyclic_lift_display_isolated.projection import project_finite_cyclic_lift
from phase176_r3r58_finite_cyclic_lift_display_isolated.tests.test_projection import verified
from phase179_r11r1_generator_notation.apply import PATCHES, ROOT, historical_source, updated_source
from proof import ProofRule, ProofStep
from toda_conclusion_latex_renderer import render_generated_subgroup_latex, render_repository_conclusion_latex
from web_group_proof_common import _group_proof_statement_latex


@pytest.mark.parametrize('q,n,m', [(6,2,4), (9,5,2), (13,6,8)])
def test_kernel_common_narrative_trace_and_reference_fallback(q, n, m):
    goal, _, _ = kernel_fixture(q, n, m)
    step = ProofStep(goal, (), ProofRule.INFERENCE)
    direct = render_repository_conclusion_latex(goal)
    assert direct == rf'\ker(\Delta:\pi_{{{q+2}}}^{{{2*n+1}}}\to \pi_{{{q}}}^{{{n}}})=\{{{m}\nu_{{{2*n+1}}}\}}'
    assert typed_sentence(goal, step) == '$' + direct + '$.'
    assert typed_sentence(goal, None) == '$' + direct + '$.'
    assert _group_proof_statement_latex(goal) == (direct, None)
    assert r'\mathbb{Z}' not in direct
    with pytest.raises(TypeError):
        render_repository_conclusion_latex(replace(goal, domain=TodaPrimaryGroup(7, 5)))
    assert goal.multiple == m


def test_generated_subgroup_formatter_does_not_rewrite_inner_symbols():
    inner = r'\{\eta,\nu,\eta\}'
    assert render_generated_subgroup_latex(r'4\nu_{9}') == r'\{4\nu_{9}\}'
    assert render_generated_subgroup_latex(inner) == r'\{' + inner + r'\}'


def test_legacy_completed_kernel_uses_shared_generator_notation():
    domain = TodaPrimaryGroup(8, 4)
    generator = HomotopyElement('a', 4, 8, 4, GeneratorSymbol('ν', 4))
    goal = KernelMultipleStatement(TodaSuspensionMap(domain, TodaPrimaryGroup(9, 5)), domain, generator, 2)
    step = ProofStep(goal, (), ProofRule.INFERENCE)
    lines = semantic_completed_lines((step,), None, domain, str, lambda s: None, lambda s: ())
    assert len(lines) == 2
    assert r'\ker E=\{2ν_{4}\}' in lines[0]
    assert r'\langle' not in lines[0]


def test_historical_kernel_classifier_preserves_original_categories():
    from phase176_r3r53_common_kernel_renderer.audit import kernel_style
    from phase179_r11r1_generator_notation.historical_compat import historical_kernel_style

    def classify(value):
        return historical_kernel_style(value, kernel_style)

    assert classify(r'\ker(H)=\langle 2a\rangle') == 'subgroup'
    assert classify(r'\ker(H)=\{2a\}') == 'subgroup'
    assert classify(r'$\ker(H)=\{2a\}$.') == 'subgroup'
    assert classify(r'\operatorname{Im} H=\ker\Delta=\{4a\}') == 'subgroup'
    assert classify(r'\ker(H)=\mathbb{Z}\{2a\}') == 'integer_braces'
    assert classify(r'\ker(H)=\{\}') == 'other'
    assert classify(r'\ker(H)=\{2a') == 'other'
    assert classify(r'\ker(H)=0') == 'other'
    assert classify(r'\pi_8^3=\mathbb{Z}/2\{a\}') == 'not_kernel'
    assert classify(None) == 'not_kernel'


def test_r59_historical_stage_accepts_restored_r58_test_file():
    from phase176_r3r59r4_public_definitional_suspension_elision import apply as r59
    from phase179_r11r1_generator_notation.recover import OBSOLETE
    from phase179_r11r1_generator_notation.apply import reviewed_sources

    path = OBSOLETE['path']
    current = (ROOT / path).read_bytes()
    before, after = reviewed_sources(path, current, spec=OBSOLETE['spec'])
    assert current == before and current != after
    with r59.previous_stage():
        assert (ROOT / path).read_bytes() == r59.previous_source(path, current)
    assert (ROOT / path).read_bytes() == current


def test_finite_cyclic_lift_image_uses_braces_on_real_historical_model(verified):
    from phase176_r3r53_common_kernel_renderer.audit import kernel_style
    _, (_, model, markdown), _ = verified
    assert kernel_style(r'\ker H=\{a\}') == 'other'
    projected, plan = project_finite_cyclic_lift(markdown, model)
    assert plan['subgroup_order'] == 2
    assert plan['kernel_multiple'] == 4
    reason = plan['added_sentences'][0]
    assert r'\operatorname{Im} H=\ker\Delta=\{4' in reason
    assert r'\}$.' in reason
    assert r'\langle' not in reason and r'\rangle' not in reason
    assert projected.count(reason) == 1
    assert project_finite_cyclic_lift(projected, model) == (projected, {})


@pytest.mark.parametrize('path', tuple(PATCHES))
def test_reviewed_patch_inverse_idempotent_and_fail_closed(path):
    raw = (ROOT / path).read_bytes()
    prior = historical_source(path, raw)
    assert prior != raw
    assert updated_source(path, raw) == raw
    assert updated_source(path, prior) == raw
    for eol in (b'\n', b'\r\n'):
        old = prior.replace(b'\r\n', b'\n').replace(b'\n', eol)
        new = raw.replace(b'\r\n', b'\n').replace(b'\n', eol)
        assert updated_source(path, old) == new
        assert historical_source(path, new) == old
    with pytest.raises(ValueError):
        updated_source(path, raw + b'\n# unreviewed\n')
```

## 新規パッケージ `audit.py` 全文

```python
"""Observe the real R11 Web proof before/after the display-only change."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from unittest.mock import patch

from phase179_r11r1_generator_notation.apply import ROOT, git


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def observe():
    import phase165_r52_r3_web_adapter as adapter
    import phase168_r3_41p13_trust_boundary as trust
    from phase165_r12_r2_quotient_rules import KernelMultipleStatement
    from phase165_r52_partial_proof import make_partial_proof_result, ProofSearchStatus
    from phase168_r3_27_typed_statement_projection import typed_sentence
    from phase168_r3_4_link_bridge import build_linked_proof_narrative_model
    from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
    from phase179_r1_source_first_audit.audit import observe as observe_r1
    from phase179_r8_signed_multiple_kernel_isolated.rule import RULE_NAME
    from proof import ProofRule
    from toda_conclusion_latex_renderer import render_repository_conclusion_latex
    from web_group_proof_common import _group_proof_statement_latex

    views, checks = [], []
    real_web = adapter.build_partial_web_group_proof_view
    real_verify = trust.verify_proof_tree_for_narrative

    def observed_web(result, **kwargs):
        view = real_web(result, **kwargs)
        views.append((result, kwargs.get('narrative_model'), view))
        return view

    def observed_verify(result, bridge, **kwargs):
        counts = real_verify(result, bridge, **kwargs)
        checks.append((result, bridge, counts))
        return counts

    with patch.object(adapter, 'build_partial_web_group_proof_view', observed_web), \
         patch.object(trust, 'verify_proof_tree_for_narrative', observed_verify):
        data = observe_r1(5, 7)
    require(len(views) == len(checks) == 1, 'R11_OBSERVATION_COUNT')
    result, model, view = views[0]
    require(checks[0][0] is result and model is not None, 'R11_CONTEXT_IDENTITY')
    bridge = checks[0][1]
    expected = {'status': 'complete', 'web_key': 'generic-complete-proof',
                'trust_verified': True, 'open_goal_count': 0, 'target_given_count': 0,
                'proven_step_count': 13, 'model_citation_count': 6}
    for key, value in expected.items():
        require(data[key] == value, 'R11_CONTRACT_CHANGED:' + key)
    steps = result.proven_steps
    kernels = [s for s in steps if type(s.conclusion) is KernelMultipleStatement
               and s.rule is ProofRule.INFERENCE and s.inference_rule is not None
               and s.inference_rule.name == RULE_NAME and s.conclusion.multiple == 4]
    require(len(kernels) == 1, 'R11_R8_KERNEL_MISSING_OR_AMBIGUOUS')
    kernel = kernels[0]
    direct = render_repository_conclusion_latex(kernel.conclusion)
    trace = _group_proof_statement_latex(kernel.conclusion)
    require(trace == (direct, None), 'TRACE_RENDERER_MISMATCH')
    require(typed_sentence(kernel.conclusion, kernel) == '$' + direct + '$.', 'NARRATIVE_RENDERER_MISMATCH')
    require(typed_sentence(kernel.conclusion, None) == '$' + direct + '$.', 'REFERENCE_FALLBACK_MISMATCH')
    math_values = [value for line in view.rendered_lines
                   for value in (line.statement_latex, *(s.value for s in line.segments
                       if s.kind in ('inline_math', 'display_math')))
                   if isinstance(value, str)]
    require(any(direct in value for value in math_values), 'WEB_KERNEL_NOT_VISIBLE')
    complete = render_model_backed_narrative_markdown(result, model)
    require(direct in complete, 'COMPLETE_KERNEL_NOT_VISIBLE')
    cut = next(i for i, step in enumerate(steps) if step is kernel) + 1
    prefix = steps[:cut]
    root = result.conclusion
    require(not any(s.conclusion == root for s in prefix), 'PARTIAL_PREFIX_CONTAINS_ROOT')
    partial = make_partial_proof_result(n=5, k=7, status=ProofSearchStatus.PARTIAL,
                                        proven_steps=prefix, open_goals=(root,))
    partial_model = build_linked_proof_narrative_model(partial, bridge)
    partial_text = render_model_backed_narrative_markdown(partial, partial_model)
    require(direct in partial_text, 'PARTIAL_PREFIX_KERNEL_NOT_VISIBLE')
    proof = {key: data[key] for key in (*expected, 'conclusion', 'tree', 'references')}
    report = {'proof': proof, 'direct': direct, 'complete': complete,
              'partial_prefix': partial_text, 'partial_prefix_step_count': len(prefix),
              'citation_rows': [{'number': c.number, 'step_indices': list(c.step_indices),
                                'assertion_ids': list(c.assertion_ids),
                                'statement_bodies': list(c.statement_bodies)} for c in model.citations],
              'head': git('rev-parse', 'HEAD')}
    return json.loads(json.dumps(report, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--stage', choices=('before', 'after'), required=True)
    parser.add_argument('--folder', type=Path, required=True)
    args = parser.parse_args()
    args.folder.mkdir(parents=True, exist_ok=True)
    report = observe()
    before_path = args.folder / 'before.json'
    old = r'\ker(\Delta:\pi_{12}^{9}\to \pi_{10}^{4})=\langle 4\nu_{9}\rangle'
    new = r'\ker(\Delta:\pi_{12}^{9}\to \pi_{10}^{4})=\{4\nu_{9}\}'
    if args.stage == 'before':
        require(report['direct'] in (old, new), 'UNEXPECTED_BASELINE_KERNEL')
        before_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print('PHASE179_R11R1_BASELINE=VERIFIED')
        return 0
    baseline = json.loads(before_path.read_text(encoding='utf-8'))
    require(report['direct'] == new, 'BRACE_KERNEL_MISSING')
    require(report['head'] == baseline['head'], 'HEAD_CHANGED_DURING_AUDIT')
    for key in ('proof', 'citation_rows', 'partial_prefix_step_count'):
        require(report[key] == baseline[key], 'PROOF_OR_SOURCE_CHANGED:' + key)
    # The R11 proof does not use the older five-inference lift explainer.
    # Its only permitted textual change is the reviewed kernel notation.
    for key in ('complete', 'partial_prefix'):
        require(report[key] == baseline[key].replace(old, new), 'UNEXPECTED_RENDER_CHANGE:' + key)
    (args.folder / 'after.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for key, value in report['proof'].items():
        if key not in ('tree', 'references', 'conclusion'):
            print('PHASE179_R11R1_' + key.upper() + '=' + str(value))
    print('PHASE179_R11R1_KERNEL_LATEX=' + report['direct'])
    print('PHASE179_R11R1_PROOF_TREE=UNCHANGED')
    print('PHASE179_R11R1_CITATIONS=UNCHANGED')
    print('PHASE179_R11R1_COMPLETE_PARTIAL_TRACE_REFERENCE_FALLBACK=VERIFIED')
    print('PHASE179_R11R1_GATE=PASS_COMMON_RENDERER_GENERATOR_NOTATION')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
```


# Phase 179 R11R1R2 追加・変更コード全文

既存の本体・旧テスト・旧インストーラーの追加変更はない。以下の2ファイルを新規追加し、run.ps1 を全文置換する。

## `historical_replay.py`

```python
"""Replay unchanged historical tests at authenticated commits, never in-place.

Current failures are recorded as failures. A baseline-equivalence gate is
separate from a pytest PASS; neither a skip nor an xfail is introduced.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

from phase179_r11r1_generator_notation.apply import ROOT, blob, normalize

R11 = 'bb216636fd777c69d1fd1be4a8b79564ee8f09d1'
R60R2 = '471d79109d3054b088c7f910372b5f4f6cd5efa1'
TEST = 'phase176_r3r58r1_public_finite_cyclic_lift_display/tests/test_connection.py'
RENDERER = 'phase168_r3_5_model_renderer.py'
RUNNER = 'phase176_r3r46r1_prior_group_availability/pytest_runner.py'
TEST_BLOB = '64d4a9a7964a6d9731c2ceb7e33b4de291cd1366'
PINS = {
    R11: {TEST: TEST_BLOB, RENDERER: '8e402644df3cef677522fc2c444abbcd881f8020',
          RUNNER: 'd1837d266f4a288dacc7ccbfa70671f537600b76'},
    R60R2: {TEST: TEST_BLOB, RENDERER: 'c58c19f7234def48b743491c6a9c045345ac35e6',
            RUNNER: 'd1837d266f4a288dacc7ccbfa70671f537600b76'},
}
EXPECTED = {
    'test_exact_replacements_and_unknown_bytes': ('pass', ''),
    'test_prior_stage_is_preserved': ('failure', 'ValueError: UNREVIEWED_RENDERER_BASELINE'),
    'test_public_finite_cyclic_lift_on_verified_model': ('failure', 'RuntimeError: WEB_DIFFERS_FROM_HOOK'),
}
BOOTSTRAP = '''import sys
from phase176_r3r46r1_prior_group_availability.pytest_runner import canonical_hopf_modules
canonical_hopf_modules()
import pytest
raise SystemExit(pytest.main(sys.argv[1:]))
'''


def git(cwd, *args):
    return subprocess.check_output(['git', '-c', 'core.longpaths=true', *args], cwd=cwd)


def ref(cwd, name):
    return git(cwd, 'rev-parse', name).decode('ascii').strip()


def verify_bytes(path, pin):
    text, _ = normalize(path.read_bytes())
    if pin not in (blob(text.encode('utf-8')), blob(text.replace('\n', '\r\n').encode('utf-8'))):
        raise RuntimeError('UNREVIEWED_CHECKOUT_FILE:' + str(path))


def preflight():
    if ref(ROOT, 'HEAD') != R11 or ref(ROOT, 'origin/develop') != R11:
        raise RuntimeError('EXACT_R11_HEAD_REQUIRED')
    if git(ROOT, 'branch', '--show-current').strip() != b'develop':
        raise RuntimeError('DEVELOP_REQUIRED')
    if git(ROOT, 'diff', '--cached', '--name-only').strip():
        raise RuntimeError('STAGED_CHANGES_REQUIRE_REVIEW')
    git(ROOT, 'merge-base', '--is-ancestor', R60R2, R11)
    for commit, files in PINS.items():
        if ref(ROOT, commit + '^{commit}') != commit:
            raise RuntimeError('HISTORICAL_COMMIT_MISMATCH:' + commit)
        for name, pin in files.items():
            if ref(ROOT, commit + ':' + name) != pin:
                raise RuntimeError('HISTORICAL_BLOB_MISMATCH:' + name)
    for name, pin in PINS[R11].items():
        verify_bytes(ROOT / name, pin)


@contextmanager
def checkout(commit):
    """Use only a newly allocated temporary worktree; never reset user files."""
    with tempfile.TemporaryDirectory(prefix='ehp179_') as folder:
        path = Path(folder) / 'wt'
        # If add fails, stop. The main worktree is never checked out or reset.
        try:
            git(ROOT, 'worktree', 'add', '--detach', str(path), commit)
        except subprocess.CalledProcessError:
            # A failed checkout may still have registered this exact path.
            subprocess.run(['git', '-c', 'core.longpaths=true', 'worktree', 'remove', '--force', str(path)], cwd=ROOT,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
            raise
        try:
            if ref(path, 'HEAD') != commit:
                raise RuntimeError('WRONG_HISTORICAL_CHECKOUT')
            if git(path, 'status', '--porcelain', '--untracked-files=no').strip():
                raise RuntimeError('DIRTY_HISTORICAL_CHECKOUT')
            for name, pin in PINS[commit].items():
                verify_bytes(path / name, pin)
            yield path
            if git(path, 'status', '--porcelain', '--untracked-files=no').strip():
                raise RuntimeError('HISTORICAL_TEST_MODIFIED_TRACKED_FILES')
        finally:
            git(ROOT, 'worktree', 'remove', '--force', str(path))


def read_cases(xml_path):
    """Return exact testcase outcomes; reject skipped, errored or duplicate cases."""
    cases = {}
    for case in ET.parse(xml_path).getroot().iter('testcase'):
        name = case.attrib['name']
        if name in cases:
            raise RuntimeError('DUPLICATE_HISTORICAL_CASE:' + name)
        failure = case.find('failure')
        if case.find('skipped') is not None or case.find('error') is not None:
            raise RuntimeError('HISTORICAL_SKIP_OR_ERROR:' + name)
        if failure is None:
            cases[name] = ('pass', '')
        else:
            cases[name] = ('failure', failure.attrib.get('message', '').strip())
    if set(cases) != set(EXPECTED):
        raise RuntimeError('HISTORICAL_TEST_INVENTORY_CHANGED:' + repr(sorted(cases)))
    return cases


def verify_results(current, baseline, historical):
    """Prove exact failure equivalence, and require a real historical PASS."""
    if current != (1, EXPECTED):
        raise RuntimeError('CURRENT_FAILURE_SIGNATURE_CHANGED:' + repr(current))
    if baseline != (1, EXPECTED):
        raise RuntimeError('R11_BASELINE_NOT_EQUIVALENT:' + repr(baseline))
    all_pass = {name: ('pass', '') for name in EXPECTED}
    if historical != (0, all_pass):
        raise RuntimeError('R60R2_HISTORICAL_REPLAY_NOT_PASS:' + repr(historical))


def run_suite(cwd, folder, label):
    folder = folder / label
    folder.mkdir(parents=True, exist_ok=False)
    xml_path = folder / 'junit.xml'
    appdata = folder / 'audit_output'
    appdata.mkdir()
    env = os.environ.copy()
    env.pop('PYTEST_ADDOPTS', None)
    env.pop('PYTEST_PLUGINS', None)
    env['PYTHONPATH'] = str(cwd)
    env['PYTHONUTF8'] = '1'
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    env['LOCALAPPDATA'] = str(appdata)
    command = [sys.executable, '-B', '-c', BOOTSTRAP, '-q', '-p', 'no:cacheprovider',
               '--import-mode=importlib', TEST, '--junitxml=' + str(xml_path)]
    result = subprocess.run(command, cwd=cwd, env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, check=False, timeout=240)
    (folder / 'stdout.txt').write_bytes(result.stdout)
    (folder / 'stderr.txt').write_bytes(result.stderr)
    (folder / 'execution.json').write_text(json.dumps({'command': command,
        'head': ref(cwd, 'HEAD'), 'exit_code': result.returncode}, indent=2) + '\n', encoding='utf-8')
    print('PHASE179_R11R1R2_TEST_CONTEXT=' + label, flush=True)
    print(result.stdout.decode('utf-8', errors='replace'), end='', flush=True)
    if result.stderr:
        print(result.stderr.decode('utf-8', errors='replace'), end='', flush=True)
    return result.returncode, read_cases(xml_path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--folder', type=Path, required=True)
    args = parser.parse_args()
    preflight()
    print('PHASE179_R11R1R2_SOURCE_PINS=VERIFIED', flush=True)
    if args.dry_run:
        print('PHASE179_R11R1R2_REPLAY_PREFLIGHT=PASS', flush=True)
        return 0
    args.folder.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix='historical_replay_', dir=args.folder)).resolve()
    print('PHASE179_R11R1R2_REPLAY_REPORT=' + str(folder), flush=True)
    before = git(ROOT, 'diff', '--binary', 'HEAD')
    current = run_suite(ROOT, folder, 'current')
    with checkout(R11) as baseline_path:
        baseline = run_suite(baseline_path, folder, 'r11_baseline')
    with checkout(R60R2) as historical_path:
        historical = run_suite(historical_path, folder, 'r60r2_historical')
    report = {'current': current, 'r11_baseline': baseline, 'r60r2_historical': historical,
              'r11_commit': R11, 'r60r2_commit': R60R2,
              'repository_unchanged': before == git(ROOT, 'diff', '--binary', 'HEAD')}
    (folder / 'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    if not report['repository_unchanged']:
        raise RuntimeError('MAIN_WORKTREE_CHANGED_DURING_REPLAY')
    verify_results(current, baseline, historical)
    print('PHASE179_R11R1R2_CURRENT_HISTORICAL_TESTS=1_PASS_2_FAIL', flush=True)
    print('PHASE179_R11R1R2_R11_BASELINE=1_PASS_2_FAIL_SAME_SIGNATURES', flush=True)
    print('PHASE179_R11R1R2_R60R2_HISTORICAL_REPLAY=3_PASS', flush=True)
    print('PHASE179_R11R1R2_REPLAY_GATE=PASS_BASELINE_EQUIVALENCE', flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
```

## `tests/test_historical_replay.py`

```python
"""Test replay-evidence validation; these fixtures do not certify real history."""
import pytest

from phase179_r11r1_generator_notation.historical_replay import EXPECTED, read_cases, verify_results


def test_exact_failure_equivalence_and_historical_pass_required():
    all_pass = {name: ('pass', '') for name in EXPECTED}
    current = (1, dict(EXPECTED))
    historical = (0, all_pass)
    verify_results(current, current, historical)
    with pytest.raises(RuntimeError, match='R11_BASELINE_NOT_EQUIVALENT'):
        verify_results(current, historical, historical)
    with pytest.raises(RuntimeError, match='R60R2_HISTORICAL_REPLAY_NOT_PASS'):
        verify_results(current, current, current)
    changed = dict(EXPECTED)
    changed['test_prior_stage_is_preserved'] = ('failure', 'ValueError: other')
    with pytest.raises(RuntimeError, match='CURRENT_FAILURE_SIGNATURE_CHANGED'):
        verify_results((1, changed), current, historical)


def test_junit_inventory_rejects_skip_error_and_duplicate(tmp_path):
    import xml.etree.ElementTree as ET

    path = tmp_path / 'junit.xml'
    root = ET.Element('testsuite')
    for name, (status, message) in EXPECTED.items():
        node = ET.SubElement(root, 'testcase', name=name)
        if status == 'failure':
            ET.SubElement(node, 'failure', message=message)
    ET.ElementTree(root).write(path, encoding='utf-8')
    assert read_cases(path) == EXPECTED
    for tag in ('skipped', 'error'):
        node = ET.SubElement(root[0], tag)
        ET.ElementTree(root).write(path, encoding='utf-8')
        with pytest.raises(RuntimeError, match='HISTORICAL_SKIP_OR_ERROR'):
            read_cases(path)
        root[0].remove(node)
    node = ET.SubElement(root, 'testcase', name=root[0].attrib['name'])
    ET.ElementTree(root).write(path, encoding='utf-8')
    with pytest.raises(RuntimeError, match='DUPLICATE_HISTORICAL_CASE'):
        read_cases(path)
    root.remove(node)
    root.remove(root[0])
    ET.ElementTree(root).write(path, encoding='utf-8')
    with pytest.raises(RuntimeError, match='HISTORICAL_TEST_INVENTORY_CHANGED'):
        read_cases(path)
```

## `run.ps1`

```powershell
param([switch]$DryRun)
$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONUTF8 = '1'
$Package = 'phase179_r11r1_generator_notation'
$Runner = 'phase176_r3r46r1_prior_group_availability.pytest_runner'
function Invoke-PythonChecked {
    & python -B @args
    if ($LASTEXITCODE -ne 0) { throw "Python failed ($LASTEXITCODE): $args" }
}
$AuditRoot = $env:LOCALAPPDATA
if (-not $AuditRoot) { $AuditRoot = [System.IO.Path]::GetTempPath() }
$Folder = Join-Path $AuditRoot 'EHPProofTracerAudit\phase179_r11r1_generator_notation'
$Before = Join-Path $Folder 'before.json'
Invoke-PythonChecked -m "$Package.recover" --dry-run --folder $Folder
Invoke-PythonChecked -m $Runner --check-only
Invoke-PythonChecked -m "$Package.historical_replay" --dry-run --folder $Folder
Invoke-PythonChecked -m "$Package.semantic_pytest_runner" --check-only
Write-Output 'PHASE179_R11R1R3_GATE=PASS_DRYRUN'
if ($DryRun) { Write-Output '(END)'; exit 0 }
$BaselineHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $Before).Hash
Invoke-PythonChecked -m "$Package.recover" --folder $Folder
Invoke-PythonChecked -m "$Package.apply" --dry-run
$Tests = @(
    "$Package/tests/test_generator_notation.py",
    "$Package/tests/test_historical_replay.py",
    "$Package/tests/test_semantic_pytest_runner.py",
    'phase176_r3r47_finite_cyclic_kernel_frontier/tests/test_frontier.py',
    'phase176_r3r53_common_kernel_renderer/tests/test_common_kernel.py',
    'phase176_r3r52_complete_renderer_boundary/tests/test_boundary.py',
    'phase168_r3_27_typed_projection/tests/test_phase168_r3_27_typed_projection.py',
    'phase176_r3r53r1_historical_kernel_test/tests/test_patch.py',
    'phase176_r3r58_finite_cyclic_lift_display_isolated/tests/test_projection.py'
)
foreach ($Test in $Tests) {
    Write-Output "PHASE179_R11R1R3_CURRENT_TEST_GROUP=$Test"
    Invoke-PythonChecked -m $Runner $Test
}
Write-Output "PHASE179_R11R1R3_CURRENT_TEST_GROUP=phase165_r12_r34_r2_semantic_narrative/test_r12_r34_r2.py"
Invoke-PythonChecked -m "$Package.semantic_pytest_runner"
Write-Output "PHASE179_R11R1R3_SEMANTIC_TESTS=PASS"
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $Before).Hash -ne $BaselineHash) {
    throw 'Original R11R1 baseline changed'
}
Invoke-PythonChecked -m "$Package.audit" --stage after --folder $Folder
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $Before).Hash -ne $BaselineHash) {
    throw 'Original R11R1 baseline changed during final audit'
}
Invoke-PythonChecked -m "$Package.historical_replay" --folder $Folder
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $Before).Hash -ne $BaselineHash) {
    throw 'Original R11R1 baseline changed during replay'
}
& git diff --check
if ($LASTEXITCODE -ne 0) { throw 'git diff --check failed' }
Write-Output 'PHASE179_R11R1R2_ORIGINAL_BASELINE_HASH=UNCHANGED'
Write-Output 'PHASE179_R11R1R2_FULL_PYTEST=NOT_RUN'
Write-Output 'PHASE179_R11R1R3_GATE=PASS_GENERATOR_NOTATION_WITH_HISTORICAL_BASELINE_EQUIVALENCE'
Write-Output "PHASE179_R11R1R2_REPORT=$Folder"
Write-Output '(END)'
```


## R11R1R3 追加：旧 semantic narrative テスト専用ランナー

既存テストファイルや本体には追加変更しない。以下の2ファイルを追加し、上記 run.ps1 を置き換える。旧テスト1件のファイル単位でのみ prepend を採用する。その他の pytest は従来の importlib モードを維持する。

### `semantic_pytest_runner.py`（新規ファイル全文）

```python
"""Run the legacy semantic tests with the real production module preloaded."""
from __future__ import annotations

import argparse
import importlib
import importlib.util
from pathlib import Path
import sys

from phase179_r11r1_generator_notation.apply import ROOT, blob, normalize, reviewed_sources

MODULE = 'phase165_r12_r34_r2_semantic_narrative'
TEST = MODULE + '/test_r12_r34_r2.py'
TEST_BLOB = '03a77776546b5482aa19489b411f99728f8c8714'


def require_canonical_module(name, expected):
    """Load the exact source file, never the similarly named test namespace."""
    expected = expected.resolve()
    spec = importlib.util.find_spec(name)
    if spec is None or spec.origin is None or Path(spec.origin).resolve() != expected:
        raise RuntimeError('NONCANONICAL_SEMANTIC_MODULE:' + name)
    module = importlib.import_module(name)
    origin = getattr(module, '__file__', None)
    if origin is None or Path(origin).resolve() != expected:
        raise RuntimeError('NONCANONICAL_LOADED_SEMANTIC_MODULE:' + name)
    return module


def preflight():
    if Path.cwd().resolve() != ROOT.resolve():
        raise RuntimeError('REPOSITORY_ROOT_REQUIRED')
    target = ROOT / (MODULE + '.py')
    raw = target.read_bytes()
    _, after = reviewed_sources(MODULE + '.py', raw)
    if raw != after:
        raise RuntimeError('R11R1_SEMANTIC_RENDERER_NOT_APPLIED')
    test_text, _ = normalize((ROOT / TEST).read_bytes())
    if TEST_BLOB not in (blob(test_text.encode('utf-8')),
                         blob(test_text.replace('\n', '\r\n').encode('utf-8'))):
        raise RuntimeError('UNREVIEWED_SEMANTIC_TEST_SOURCE')
    from phase176_r3r46r1_prior_group_availability.pytest_runner import canonical_hopf_modules
    canonical_hopf_modules()
    module = require_canonical_module(MODULE, target)
    for name in ('_element', '_group', 'semantic_completed_lines'):
        if not callable(getattr(module, name, None)):
            raise RuntimeError('SEMANTIC_CALLABLE_MISSING:' + name)
    print('PHASE179_R11R1R3_CANONICAL_SEMANTIC_MODULE=' + str(target.resolve()), flush=True)
    return module


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check-only', action='store_true')
    args = parser.parse_args()
    module = preflight()
    if args.check_only:
        return 0
    import pytest

    # importlib mode may overwrite the preloaded module while importing
    # the same-named test directory. Only this legacy suite uses prepend.
    code = int(pytest.main(['-q', '-p', 'no:cacheprovider', '--import-mode=prepend',
                            str(ROOT / TEST)]))
    if sys.modules.get(MODULE) is not module:
        raise RuntimeError('SEMANTIC_MODULE_IDENTITY_CHANGED_DURING_PYTEST')
    return code


if __name__ == '__main__':
    raise SystemExit(main())
```

### `tests/test_semantic_pytest_runner.py`（新規ファイル全文）

```python
"""Regression tests for a file and test directory with the same module name."""
import importlib
import os
from pathlib import Path
import subprocess
import sys
from types import ModuleType

import pytest

from phase179_r11r1_generator_notation.semantic_pytest_runner import require_canonical_module


def test_same_named_namespace_does_not_hide_production_module(tmp_path):
    name = 'semantic_identity_fixture'
    source = tmp_path / (name + '.py')
    source.write_text('def _element():\n    return 42\n', encoding='utf-8')
    suite = tmp_path / name
    suite.mkdir()
    test = suite / 'test_identity.py'
    test.write_text('from semantic_identity_fixture import _element\n\n'
                    'def test_element():\n    assert _element() == 42\n', encoding='utf-8')
    # Run in a fresh process: importing the parent in this pytest session
    # would mask the collection problem under examination.
    script = (
        'import sys\nfrom pathlib import Path\n'
        'from phase179_r11r1_generator_notation.semantic_pytest_runner import require_canonical_module\n'
        'module = require_canonical_module("semantic_identity_fixture", Path(sys.argv[1]))\n'
        'import pytest\n'
        'code = pytest.main(["-q", "-p", "no:cacheprovider", "--import-mode=prepend", sys.argv[2]])\n'
        'assert sys.modules["semantic_identity_fixture"] is module\n'
        'raise SystemExit(code)\n'
    )
    root = Path(__file__).resolve().parents[2]
    env = os.environ.copy()
    env['PYTHONPATH'] = os.pathsep.join((str(tmp_path), str(root)))
    env.pop('PYTEST_ADDOPTS', None)
    env.pop('PYTEST_PLUGINS', None)
    result = subprocess.run([sys.executable, '-B', '-c', script, str(source), str(test)],
                            cwd=tmp_path, env=env, capture_output=True, text=True, timeout=60)
    assert result.returncode == 0, result.stdout + result.stderr
    assert '1 passed' in result.stdout


def test_preexisting_namespace_is_rejected(tmp_path, monkeypatch):
    name = 'semantic_wrong_namespace_fixture'
    source = tmp_path / (name + '.py')
    source.write_text('def _element():\n    return 42\n', encoding='utf-8')
    namespace = ModuleType(name)
    namespace.__spec__ = importlib.machinery.ModuleSpec(name, loader=None, is_package=True)
    monkeypatch.setitem(sys.modules, name, namespace)
    with pytest.raises(RuntimeError, match='NONCANONICAL_SEMANTIC_MODULE'):
        require_canonical_module(name, source)
    assert sys.modules[name] is namespace
```
