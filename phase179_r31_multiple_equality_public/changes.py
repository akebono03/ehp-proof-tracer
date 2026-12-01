"""Install R31, with exact source anchors and no changes to registered facts."""
from __future__ import annotations

import ast
import argparse
from pathlib import Path
import subprocess

HEAD = '340c936f48ade6a19054021b28a42846c5cb69ce'
SOURCE_PINS = {
    'phase177_r6_general_suspension_public/provider.py': 'd996b74261f3bd6cc439cb6baaf70579b8435bc9',
    'phase179_r29_common_direct_sum_renderer/tests/test_display.py': 'ba8ab0d0384597883b88e869884374d1cb31a026',
    'relation_rules.py': '0da057f35b7ebd51b31c247e04bc4b15b1dcff9e',
    'phase165_r52_r9_shared_math.py': '33defea178a3a33207688aee4bfa4ae1fc5da34c',
}
PROVIDER = Path('phase177_r6_general_suspension_public/provider.py')
HISTORICAL = Path('phase179_r29_common_direct_sum_renderer/tests/test_display.py')
OLD_IMPORT = 'from relation_rules import equality_transitivity_inference_rule, suspension_preserves_equality_inference_rule'
NEW_IMPORT = '''from relation_rules import (
    equality_preserved_under_multiple_inference_rule,
    equality_transitivity_inference_rule,
    suspension_preserves_equality_inference_rule,
)'''
HELPER = '''def expand_public_multiple_equality(goal: object) -> tuple[GoalExpansion, ...]:
    """Propose the equality before multiplying; never cancel a multiple."""
    if (type(goal) is not Relation or goal.relation_type is not RelationType.EQUALITY
            or goal.source is not None or goal.note is not None
            or type(goal.lhs) is not Multiple or type(goal.rhs) is not Multiple):
        return ()
    lhs, rhs = goal.lhs, goal.rhs
    if (type(lhs.coefficient) is not int or type(rhs.coefficient) is not int
            or lhs.coefficient != rhs.coefficient or lhs.coefficient == 0
            or lhs.expression == rhs.expression):
        return ()
    span = typed_endpoints(lhs.expression)
    if span is None or typed_endpoints(rhs.expression) != span:
        return ()
    return (GoalExpansion(
        equality_preserved_under_multiple_inference_rule(lhs.coefficient),
        (Relation(lhs.expression, rhs.expression),),
    ),)


'''
OLD_FUNCTION = '''def expand_public_suspension_equality(goal: object, available: tuple[object, ...] = ()) -> tuple[GoalExpansion, ...]:
    """Reuse R5 and existing congruence/transitivity; no new inference rule."""
    if not isinstance(available, tuple):
        raise TypeError('available must be tuple')
    if (type(goal) is not Relation or goal.relation_type is not RelationType.EQUALITY
            or goal.source is not None or goal.note is not None or goal.lhs == goal.rhs):
        return ()
    lhs, rhs = goal.lhs, goal.rhs
    span = typed_endpoints(lhs)
    if span is None or typed_endpoints(rhs) != span:
        return ()
    notation = expand_iterated_notation_equality(goal)
    if notation:
        return notation
    options = []
    if type(lhs) is IteratedSuspension and type(lhs.exponent) is int and lhs.exponent == 2:
        x = lhs.expression
        if middle_candidates(x, rhs, available):
            nested = Suspension(Suspension(x))
            options.append(GoalExpansion(equality_transitivity_inference_rule(),
                                         (Relation(lhs, nested), Relation(nested, rhs))))
    elif type(lhs) is Suspension:
        if type(rhs) is Suspension:
            premise = Relation(lhs.expression, rhs.expression)
            if premise.lhs != premise.rhs:
                options.append(GoalExpansion(suspension_preserves_equality_inference_rule(), (premise,)))
        if type(lhs.expression) is Suspension:
            x = lhs.expression.expression
            for y in middle_candidates(x, rhs, available):
                middle = Suspension(y)
                if middle != rhs and middle != lhs:
                    options.append(GoalExpansion(equality_transitivity_inference_rule(),
                                                 (Relation(lhs, middle), Relation(middle, rhs))))
        options.extend(expand_suspension_image_equality(goal))
    return tuple(options)'''
NEW_FUNCTION = OLD_FUNCTION.replace('    return tuple(options)', '    options.extend(expand_public_multiple_equality(goal))\n    return tuple(options)')
OLD_HIST = '''def test_existing_complete_and_partial_display_unchanged():
    for n,k in ((4,3),(9,7)):
        row,_,result,model,_=capture(n,k)
        old=baseline(result,model)
        assert render_model_backed_narrative_markdown(result,model)==old
        if n==4:
            assert row['status']=='complete' and row['trust_verified']
        else:
            assert row['status'] in ('partial','search_failed') and not row['trust_verified']'''
NEW_HIST = '''def test_existing_complete_and_partial_display_unchanged():
    from phase177_r6_general_suspension_public import provider

    # Keep the historical partial control, not a permanent restriction on n=9.
    for n,k in ((4,3),(9,7)):
        if n == 9:
            with patch.object(provider, 'expand_public_multiple_equality', return_value=()):
                row,_,result,model,_=capture(n,k)
        else:
            row,_,result,model,_=capture(n,k)
        old=baseline(result,model)
        assert render_model_backed_narrative_markdown(result,model)==old
        if n==4:
            assert row['status']=='complete' and row['trust_verified']
        else:
            assert row['status'] in ('partial','search_failed') and not row['trust_verified']'''


def git(*args):
    return subprocess.check_output(['git', *args], text=True).strip()


def replace_once(text, old, new, label):
    if text.count(old) != 1:
        raise SystemExit(f'ANCHOR_MISMATCH: {label}')
    return text.replace(old, new, 1)


def read(path):
    raw = path.read_bytes()
    return raw.decode('utf-8').replace('\r\n', '\n'), b'\r\n' in raw


def write(path, text, crlf):
    path.write_bytes((text.replace('\n', '\r\n') if crlf else text).encode('utf-8'))


def plan():
    if git('rev-parse', 'HEAD') != HEAD or git('rev-parse', 'origin/develop') != HEAD:
        raise SystemExit('HEAD_MISMATCH: expected committed R30 baseline ' + HEAD)
    if git('status', '--porcelain', '--untracked-files=no'):
        raise SystemExit('TRACKED_WORKTREE_NOT_CLEAN')
    for path, expected in SOURCE_PINS.items():
        if git('rev-parse', 'HEAD:' + path) != expected:
            raise SystemExit('SOURCE_PIN_MISMATCH: ' + path)
    print('R31R1_SOURCE_PINS=VERIFIED')
    original, crlf = read(PROVIDER)
    new = replace_once(original, OLD_IMPORT, NEW_IMPORT, str(PROVIDER)+' import')
    new = replace_once(new, OLD_FUNCTION, HELPER + NEW_FUNCTION, str(PROVIDER)+' function')
    historical, hist_crlf = read(HISTORICAL)
    # The historical control may already have been corrected on the local R29R1 route.
    # Never rewrite an unknown function; fail closed rather than remove its assertions.
    updated = replace_once(historical, OLD_HIST, NEW_HIST, str(HISTORICAL)+' historical function')
    ast.parse(new); ast.parse(updated)
    return ((PROVIDER, new, crlf), (HISTORICAL, updated, hist_crlf))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    changes = plan()
    for path, _, _ in changes:
        print('R31_CHANGE='+str(path))
    if not args.dry_run:
        for path, content, crlf in changes:
            write(path, content, crlf)
    print('R31_NEW_MATH_RULES=0')
    print('R31_NEW_GIVEN_COUNT=0')
    print('R31_NEW_PUBLIC_CONNECTIONS=1')
    print('R31_SOURCE_ANCHORS=VERIFIED')


if __name__ == '__main__':
    main()
