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
