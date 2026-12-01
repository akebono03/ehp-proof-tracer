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
