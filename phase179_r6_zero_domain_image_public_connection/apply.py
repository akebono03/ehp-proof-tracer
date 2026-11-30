"""Build a minimal, pinned public-provider replacement without changing R5."""
from __future__ import annotations

import ast
from pathlib import Path

from phase178_r1_k6_source_first_audit import audit as common

ROOT = Path(__file__).resolve().parents[1]
HEAD = '898e0fded847a0cf771b7fd993a858f05716d1b5'
TARGET = 'phase165_r52_r9_shared_math.py'
PINS = {
    TARGET: 'ec76955d1d36e0d8cd9f92a6733d97bcfd4a6d2b',
    'phase179_r5_zero_domain_image_isolated/rule.py': 'fe2fcfbf6e01dbe92e6311521df9d31ba7bf5145',
    'phase179_r5_zero_domain_image_isolated/tests/test_rule.py': 'a502cc032c6bbbf30689198e06e50f5510df3524',
    'phase179_r5_zero_domain_image_isolated/audit.py': '693ddcd411e5f0d4e7b256b6d0f695305adf2508',
    'phase179_r4_zero_group_source_first_audit/audit.py': 'fb3437d26e638512dcb61d7c27ef65c3ae9af263',
    'phase179_r1_source_first_audit/audit.py': '8bc6a616e466803836623fd20b5a5a9f4b9ae201',
    'phase178_r1_k6_source_first_audit/audit.py': '4990d6ab37de46860a375d4d7a17207ed2daeb05',
    'phase165_r3_recursive_search.py': '34c63d520eb102d0d1e6340148f9b7a1dd9eaace',
    'phase165_r55_nk_only_goal.py': 'e436879f578148fe5c30f5a34974bea3425108b2',
    'phase169_r10e4_ordered_db_prior/db_prior.py': '2ff19f92e10608f210fdb5fd3718f9ef9c71d91d',
    'data/sphere.csv': 'b7e98a4469e0dcf2c5ea16691a7225951fd36395',
    'sources/toda/Toda_05_2.tex': '579661138928499ba04a51327f686d9b971b5314',
    'phase175_r4r14r6_surjective_zero_codomain/rule.py': '5acfbe1116b660cc26e576c7dadf36ae7cf02164',
    'phase175_r4r14r6_surjective_zero_codomain/tests/test_rule.py': '4d80e174df7771d8bb8ac7370c8ce72684ba8b4a',
    'phase176_r3r46r1_prior_group_availability/tests/test_prior_availability.py': 'd5509da37a914f08b99279aad5bb949d81454c25',
    'phase165_r57_r11_proof_order_gate.py': '1ad9dfe8bb3da061cbee0dbd7a11c196f3f50604',
    'phase174_r3_r7_r53_public_source_bound_kernel/provider.py': '2ccfea07d35975c7bc6e200e2c8eece47fb75f58',
    'phase168_r3_41p13_trust_boundary/verification.py': '547464846ce574d227092a4aacb895d2e2dfefca',
}
ANCHOR = '        return retain_ordered_root_expansions(proof_target, goal, merged)\n'
INSERT = '''        # Phase 179 R6: append the verified earlier-zero-domain image rule.
        # Retain every existing candidate and its relative priority.
        from phase179_r5_zero_domain_image_isolated.rule import (
            expand_zero_domain_image,
        )
        for option in expand_zero_domain_image(
            goal, proof_target=proof_target, bridge=bridge,
        ):
            if not any(old.rule.name == option.rule.name and old.subgoals == option.subgoals
                       for old in merged):
                merged += (option,)
'''


def updated_source(raw: bytes) -> bytes:
    """Only insert the R5 provider call, preserving the input line endings."""
    source = raw.decode('utf-8')
    newline = '\r\n' if '\r\n' in source else '\n'
    anchor = ANCHOR.replace('\n', newline)
    insert = INSERT.replace('\n', newline)
    common.require(source.count(anchor) == 1, 'PUBLIC_PROVIDER_ANCHOR_CHANGED')
    common.require(insert not in source, 'PUBLIC_PROVIDER_ALREADY_CONNECTED')
    result = source.replace(anchor, insert + anchor, 1)
    old_ast, new_ast = ast.parse(source), ast.parse(result)
    old_other = [ast.dump(node) for node in old_ast.body
                 if not (isinstance(node, ast.FunctionDef) and node.name == 'shared_expansion_provider')]
    new_other = [ast.dump(node) for node in new_ast.body
                 if not (isinstance(node, ast.FunctionDef) and node.name == 'shared_expansion_provider')]
    common.require(old_other == new_other, 'OUTSIDE_PROVIDER_CHANGED')
    common.require(result.replace(insert + anchor, anchor, 1) == source, 'NONMINIMAL_CHANGE')
    compile(result, TARGET, 'exec')
    return result.encode('utf-8')


def preflight():
    """Check exact Git HEAD, tracked cleanliness, and reviewed source blobs."""
    gt, require = common.git_text, common.require
    require(Path(gt('rev-parse', '--show-toplevel')).resolve() == ROOT, 'WRONG_ROOT')
    require(gt('branch', '--show-current') == 'develop', 'DEVELOP_REQUIRED')
    require(gt('rev-parse', 'HEAD') == gt('rev-parse', 'origin/develop') == HEAD,
            'REVIEWED_HEAD_REQUIRED:' + HEAD)
    require(not common.git('status', '--porcelain', '--untracked-files=no'), 'TRACKED_WORKTREE_NOT_CLEAN')
    common.git('diff', '--check')
    for name, pin in PINS.items():
        require(gt('rev-parse', 'HEAD:' + name) == pin and common.blob_matches(ROOT / name, pin),
                'SOURCE_PIN_CHANGED:' + name)
    raw = (ROOT / TARGET).read_bytes()
    return raw, updated_source(raw)


def write_preview(folder: Path, updated: bytes):
    """Export the full replacement module and full changed function for review."""
    (folder / TARGET).write_bytes(updated)
    source = updated.decode('utf-8')
    node, = (n for n in ast.parse(source).body
             if isinstance(n, ast.FunctionDef) and n.name == 'shared_expansion_provider')
    function = ''.join(source.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])
    (folder / 'shared_expansion_provider.py').write_bytes(function.encode('utf-8'))
