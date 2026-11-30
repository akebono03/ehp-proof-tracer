"""Patch only the three reviewed common display functions; emit full files."""
import ast
from pathlib import Path

from phase179_r17_cited_short_exact_nonzero_public.apply import (
    blob, function_span, git, gt, normalize, replace_anchor, require,
)

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path(__file__).resolve().parent.name
HEAD = 'd6bfc61f18fd801cb5ab2a802ee415c0cdda0a61'
COMMON = 'web_group_proof_common.py'
TYPED = 'phase168_r3_27_typed_statement_projection.py'
MODEL = 'phase168_r3_5_model_renderer.py'
PINS = {
    COMMON: '6d42e2d5d74e009bc4f8c903f0f4014ba6a9c863',
    TYPED: '1a9793d74c9c2ecbe311e6d1bed95e3920e5b123',
    MODEL: '8e402644df3cef677522fc2c444abbcd881f8020',
    'phase168_r3_37c_reference_projection.py': '8461522daac6d4e31e8d6f3e4fbbff191b39f00a',
    'phase168_r3_3_proof_narrative_model.py': '6a298aae5f7cbc8ec1be5b02a931b6b7a72e9d52',
    'phase168_r3_12_body_binding.py': 'ad8797c141216e410e81bafae284507f7797c3e4',
    'phase168_r3_29_order_projection.py': 'b0eaf673fa0d36a31a6831b1297679b48453d8a8',
    'toda_human_readable_renderer.py': 'cebe266300f31ce50abba8065235a6646915088d',
    'toda_proof_narrative_renderer.py': 'fbbb4f664093466d0098f12b6ca97e9a6ab615bf',
    'phase171_r20r12_verified_cyclic_narrative/projection.py': '73babd53daf6ec088e12b723a905ba40523f8120',
    'phase171_r20r12_verified_cyclic_narrative/tests/test_projection.py': '512e67c66f5a36a30b40b06d974f537fd08ca6f7',
    'phase171_r20r13_eta_sentence_layout/projection.py': '58768a115c7a89cb524a07f5f441178b9fc10154',
    'phase171_r2j_r4_r5_short_exact_sequence/source.py': '6d3fea495910e836568d76309dcc91dc463ee001',
    'phase171_r2j_r4_r6_middle_cardinality/source.py': '5df4d3e247d1e3f9a578dd4fc9e7434c3d3f62eb',
    'phase171_r2j_r4_r7_nonzero_nu_order/source.py': '5862ffaa1cc4a6c1046bc153eb8893a75ced3e7a',
    'phase179_r14_cited_short_exact_cardinality_isolated/rule.py': '3dbac2561dcd449dc52da47287820dc4bb194725',
    'phase179_r16_cited_short_exact_nonzero_isolated/rule.py': '1f180c2ed7e77265a919007e9d4cf6d22b12a1d9',
    'phase179_r17_cited_short_exact_nonzero_public/tests/test_public.py': 'aa9d2033606a8224639218eb56620170ed58c4f0',
    'phase179_r17_cited_short_exact_nonzero_public/apply.py': 'e514d2cdd07a5d12b58a1aed1d09f9a92b8ae16e',
    'phase179_r17_cited_short_exact_nonzero_public/provider.py': '61b6b176498740b0e95150139240c7416a4837e5',
    'phase179_r17_cited_short_exact_nonzero_public/historical.py': 'd3ac9d38be2ba5ff676b39eaf87df6476235119d',
    'phase179_r11_lemma513_public_completion/tests/test_public.py': 'f147907c27e4c96042a8cf11719a80baf77cb764',
    'phase179_r6r1_common_renderer_refinement/tests/test_display.py': '4b410b4ea6cd4459e979f968dfb082d7e702d9f7',
    'phase179_r6r1_common_renderer_refinement/projection.py': '6a2837989850459fa02ef8817ddb136ed4238732',
    'phase179_r3r1_hopf_reference_display/tests/test_display.py': '45434bffec72ad2b86c727d439c301a09c3c73bd',
    'phase165_r52_r9_shared_math.py': 'e4e18dacbea18a91dfc744a40aa5964f9c68beb9',
    'phase165_r52_r3_web_adapter.py': 'dda215780c0468cf421592aff86c79b1f5482eed',
    'phase165_r3_recursive_search.py': '34c63d520eb102d0d1e6340148f9b7a1dd9eaace',
    'phase168_r3_41p13_trust_boundary/verification.py': '547464846ce574d227092a4aacb895d2e2dfefca',
    'phase179_r1_source_first_audit/audit.py': '8bc6a616e466803836623fd20b5a5a9f4b9ae201',
    'phase178_r1_k6_source_first_audit/audit.py': '4990d6ab37de46860a375d4d7a17207ed2daeb05',
    'phase176_r3r46r1_prior_group_availability/pytest_runner.py': 'd1837d266f4a288dacc7ccbfa70671f537600b76',
    'sources/toda/Toda_05_2.tex': '579661138928499ba04a51327f686d9b971b5314',
    'phase163_r4_r94_output/manifest.json': '8f6fc9bdcb28e7eb038d2a01cedcbbbcc2bc2457',
    'data/sphere.csv': 'b7e98a4469e0dcf2c5ea16691a7225951fd36395',
    'data/HyoujiGen.csv': '26f33db0c83ba7f151433583fe861598399cbe6a',
}
NAMES = {
    COMMON: '_group_proof_statement_latex',
    TYPED: 'typed_sentence',
    MODEL: 'render_model_backed_narrative_markdown',
}
COMMON_ANCHOR = '  from map_property_rules import ImageZeroStatement\n\n  if isinstance(statement, ImageZeroStatement):'
COMMON_REPLACEMENT = '''  from map_property_rules import ImageZeroStatement

  # Phase 179 R18: common finite-order statement display, including open goals.
  from phase179_r18_common_finite_order_renderer.projection import finite_statement_latex
  finite_latex = finite_statement_latex(statement)
  if finite_latex is not None:
    return finite_latex, None

  if isinstance(statement, ImageZeroStatement):'''
TYPED_ANCHOR = '''def typed_sentence(statement, step):
    from phase178_r17r3_common_renderer.projection import finite_cyclic_quotient_reason'''
TYPED_REPLACEMENT = '''def typed_sentence(statement, step):
    from phase179_r18_common_finite_order_renderer.projection import finite_statement_sentence
    finite_sentence = finite_statement_sentence(statement, step)
    if finite_sentence is not None:
        return finite_sentence
    from phase178_r17r3_common_renderer.projection import finite_cyclic_quotient_reason'''
MODEL_ANCHOR = '    order_summary = verified_order_four_summary(model) if not incomplete else None'
MODEL_REPLACEMENT = '''    order_summary = verified_order_four_summary(model) if not incomplete else None
    from phase179_r18_common_finite_order_renderer.projection import (
        legacy_summary_covered_ids, finite_statement_sentence,
    )
    covered_order_steps = legacy_summary_covered_ids(model, order_summary)'''
BODY_ANCHOR = '''        step = model.steps[index]
        statement = step.conclusion
        if not incomplete:'''
BODY_REPLACEMENT = '''        step = model.steps[index]
        statement = step.conclusion
        # The existing verified Phase 171 summary covers these exact nodes.
        if id(step) in covered_order_steps:
            continue
        if not incomplete:'''

PARTIAL_ANCHOR = '''        if incomplete:
            body_line = body_by_step.get(index)
            if isinstance(statement, str):
                statement_text = statement
            elif body_line is not None:
                statement_text = f"${body_line.statement_latex}$"'''
PARTIAL_REPLACEMENT = '''        if incomplete:
            body_line = body_by_step.get(index)
            # R18R1: prefer the checked finite-order sentence for accepted
            # steps. Other statements retain the existing display priority.
            finite_sentence = finite_statement_sentence(statement, step)
            if isinstance(statement, str):
                statement_text = statement
            elif finite_sentence is not None:
                statement_text = finite_sentence
            elif body_line is not None:
                statement_text = f"${body_line.statement_latex}$"'''


def planned_text(path, source):
    if path not in NAMES:
        raise ValueError('UNEXPECTED_REPLACEMENT_PATH:'+path)
    begin, end = function_span(source, NAMES[path])
    require('phase179_r18_common_finite_order_renderer.projection' not in source[begin:end],
            'DISPLAY_HOOK_ALREADY_PRESENT:'+path)
    if path == COMMON:
        updated = replace_anchor(source, NAMES[path], COMMON_ANCHOR, COMMON_REPLACEMENT)
    elif path == TYPED:
        updated = replace_anchor(source, NAMES[path], TYPED_ANCHOR, TYPED_REPLACEMENT)
    elif path == MODEL:
        updated = replace_anchor(source, NAMES[path], MODEL_ANCHOR, MODEL_REPLACEMENT)
        updated = replace_anchor(updated, NAMES[path], BODY_ANCHOR, BODY_REPLACEMENT)
        updated = replace_anchor(updated, NAMES[path], PARTIAL_ANCHOR, PARTIAL_REPLACEMENT)
    else:
        raise ValueError('UNEXPECTED_REPLACEMENT_PATH:'+path)
    compile(updated, path, 'exec')
    return updated


def verify_pins():
    for path, pin in PINS.items():
        committed = git('show', 'HEAD:'+path)
        require(blob(committed) == pin, 'COMMITTED_BLOB_CHANGED:'+path)
        require(normalize((ROOT/path).read_bytes()) == normalize(committed), 'WORKTREE_BLOB_CHANGED:'+path)


def plan():
    changes = {}
    for path in NAMES:
        raw = (ROOT/path).read_bytes()
        committed = git('show', 'HEAD:'+path)
        require(blob(committed) == PINS[path], 'COMMITTED_BLOB_CHANGED:'+path)
        require(normalize(raw) == normalize(committed), 'UNREVIEWED_WORKTREE_BYTES:'+path)
        eol = '\r\n' if b'\r\n' in raw else '\n'
        require(b'\r' not in normalize(raw), 'UNEXPECTED_LINE_ENDINGS:'+path)
        if eol == '\r\n':
            require(b'\n' not in raw.replace(b'\r\n', b''), 'MIXED_LINE_ENDINGS:'+path)
        updated = planned_text(path, normalize(raw).decode('utf-8'))
        changes[path] = raw, updated.replace('\n', eol).encode('utf-8')
    return changes


def write_full_code(changes, folder):
    full = folder/'full'
    full.mkdir(parents=True, exist_ok=True)
    sections = ['# Phase 179 R18 — 完全な置換コード\n']
    for path, (_, raw) in changes.items():
        output = full/path
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(raw)
        source = normalize(raw).decode('utf-8')
        imports = [ast.get_source_segment(source,n) for n in ast.parse(source).body
                   if isinstance(n, (ast.Import, ast.ImportFrom))]
        sections.append('## '+path+' — import 全文\n\n```python\n'+'\n'.join(imports)+'\n```\n')
        begin, end = function_span(source, NAMES[path])
        sections.append('## '+NAMES[path]+'\n\n```python\n'+source[begin:end].rstrip('\n')+'\n```\n')
    for path in sorted((ROOT/PACKAGE).rglob('*.py')):
        sections.append('## '+path.relative_to(ROOT).as_posix()+'\n\n```python\n'+path.read_text(encoding='utf-8').rstrip('\n')+'\n```\n')
    (folder/'CODE_FULL_JA.md').write_text('\n'.join(sections), encoding='utf-8')
