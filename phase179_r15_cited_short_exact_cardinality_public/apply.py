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
