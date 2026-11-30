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
