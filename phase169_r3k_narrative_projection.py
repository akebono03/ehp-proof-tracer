"""Phase 169 R3K: presentation-only projection of proven map properties.

The caller supplies canonical ProofSteps and source-linked Narrative Model data.
Nothing here derives a conclusion, interprets the statement semantically, or adds a citation.
"""
from __future__ import annotations

import re

from homotopy_groups import FiniteCyclicGroup, TodaPrimaryGroup
from proof import ProofRule, Relation, RelationType


_PROPERTY_WORDS = {
    "surjective": "全射",
    "injective": "単射",
    "the zero map": "零写像",
    "an isomorphism": "同型",
}
_PROPERTY_PATTERN = re.compile(
    r"\s*(?:\\text\{\s*is\s+"
    r"(surjective|injective|the zero map|an isomorphism)\s*\}"
    r"|is\s+(surjective|injective|the zero map|an isomorphism))\s*$"
)


def project_proven_map_property(step, latex: str, *, typed_arrow=False) -> str | None:
    """Translate a known suffix without changing the map or its proof.

    The renderer uses the returned *whole sentence* only for derived ProofSteps.
    An unknown suffix, an unproved step, or a non-LaTeX field stays unchanged.
    """
    if step.rule is not ProofRule.INFERENCE or not isinstance(latex, str):
        return None
    if typed_arrow:
        # The scoped formatter can express injectivity by a typed arrow.
        # Do not replace its ordinary sphere groups by Toda groups.
        from phase165_r14_r6_generic_iso import MapInjective
        if (isinstance(step.conclusion, MapInjective)
                and latex.count(r"\hookrightarrow") == 1):
            math = latex.replace(r"\hookrightarrow", r"\to", 1)
            return f"${math}$ は単射."
        if r"\Longrightarrow" in latex or r"\forall" in latex:
            return None
    match = _PROPERTY_PATTERN.search(latex)
    if match is None:
        return None
    words = match.group(1) or match.group(2)
    math = latex[:match.start()].rstrip()
    if not math:
        return None
    return f"${math}$ は{_PROPERTY_WORDS[words]}."



def project_exactness_sentence(step, latex: str) -> str | None:
    """Verbalize an already certified EHP window, including symbolic indices."""
    from toda_rules import TodaProp42ExactnessStatement
    if not isinstance(step.conclusion, TodaProp42ExactnessStatement) or not isinstance(latex, str):
        return None
    for suffix in (r"\quad\text{ is exact}", r" \text{ is exact}", r" \quad\text{is exact}"):
        if latex.endswith(suffix):
            sequence = latex[:-len(suffix)].rstrip()
            if sequence:
                return f"${sequence}$ は完全."
    return None


def project_bound_step_sentence(step, latex: str, *, typed_arrow=False) -> str | None:
    """Project a bound formula without changing its notation or conditions."""
    if not isinstance(latex, str) or not latex or r'\Longrightarrow' in latex or r'\forall' in latex:
        return None
    from phase179_r18_common_finite_order_renderer.projection import finite_statement_sentence
    return (finite_statement_sentence(step.conclusion, step, bound_latex=latex)
            or project_exactness_sentence(step, latex)
            or project_proven_map_property(step, latex, typed_arrow=typed_arrow))


def direct_premise_citation_numbers(model, step, *, locate_step=None, given_type=object) -> tuple[int, ...]:
    """Bind direct GIVEN citations in recorded order, optionally by source type.

    The default is exact identity. A caller of the historical display API may
    supply its identity-first, unique-equal locator. No ancestor is a direct
    citation and no source is authenticated by this projection.
    """
    from phase168_r3_3_proof_narrative_model import narrative_step_locator

    if step.rule is not ProofRule.INFERENCE:
        return ()
    if locate_step is None:
        locate_step = narrative_step_locator(model.steps)
    direct = {locate_step(parent) for parent in step.premises
              if parent.rule is ProofRule.GIVEN and isinstance(parent.conclusion, given_type)}
    return tuple(dict.fromkeys(
        number for index in sorted(direct - {None})
        for number in model.step_citation_numbers[index]
    ))


def project_compact_reason_citation_numbers(model, step, *, locate_step=None):
    """Preserve compact-display eligibility; cite indirect sources only via checked branches."""
    from phase168_r3_3_proof_narrative_model import narrative_step_locator
    from phase179_r33_common_equality_chain_renderer.projection import branch, source_number
    from phase179_r18_common_finite_order_renderer.projection import replayable_inference
    from phase177_r17r4r1_prop25_suspension_elision.projection import definitional_step

    if step.rule is not ProofRule.INFERENCE:
        return ()
    locate_step = locate_step or narrative_step_locator(model.steps)
    nodes = branch(step)
    given = tuple(node for node in nodes if node.rule is ProofRule.GIVEN)
    indices = tuple(locate_step(node) for node in given)
    if None in indices:
        return ()
    # The former single-source policy is retained only as a display veto.
    # In particular, a new direct citation must not disrupt compact paragraphs.
    numbers = tuple(dict.fromkeys(n for i in indices for n in model.step_citation_numbers[i]))
    if len(numbers) != 1:
        return ()
    direct = direct_premise_citation_numbers(model, step, locate_step=locate_step)
    if direct:
        return direct if direct == numbers else ()

    from phase165_r14_r6_generic_iso import GeneratorImage
    from phase174_r3_r7_r25_prop27_isolated_inference.rule import (
        Prop27TypedHopfDeltaStatement, RULE_NAME as PROP27,
    )
    from phase174_r3_r7_r28_prop27_typed_literature_registration.registration import Prop27UniversalLiteratureStatement
    from phase174_r3_r7_r12_toda59_annihilator_source.source import CitedFamilyAnnihilator
    from phase175_r3r9_lemma57_explicit_public.source import TodaLemma57ExplicitNuPrimeZero
    from phase165_r12_r20_eta_definition import TodaEtaFamilyGeneralDefinition
    from phase169_r10d2_general_family_definition.family_citation import CitedStableFamilyDefinition
    from phase176_r3r10_right_zero_transport_isolated.rule import RULE_NAME as RIGHT_ZERO
    from phase175_r4r14r4_general_zero_transport.rule import RULE_NAME as COMPOSITE_ZERO
    from phase174_r3_r7_r7_composite_zero_audit.rule import RULE_NAME as LEFT_ZERO

    # Restrict indirect transfer to the mathematical inference families audited
    # in B4A. Names are a dispatch guard, not evidence: every node must replay.
    contracts = {
        RIGHT_ZERO: (GeneratorImage, (TodaLemma57ExplicitNuPrimeZero,)),
        'consecutive cited stable-family instances imply generator image': (GeneratorImage, (CitedStableFamilyDefinition,)),
        'suspension preserves composition of separately proved maps': (GeneratorImage, (CitedStableFamilyDefinition, TodaEtaFamilyGeneralDefinition)),
        COMPOSITE_ZERO: (GeneratorImage, (CitedFamilyAnnihilator,)),
        LEFT_ZERO: (GeneratorImage, (CitedFamilyAnnihilator,)),
        PROP27: (Prop27TypedHopfDeltaStatement, (Prop27UniversalLiteratureStatement,)),
    }
    contract = contracts.get(getattr(step.inference_rule, 'name', None))
    if (contract is None or type(step.conclusion) is not contract[0]
            or not all(type(node.conclusion) in contract[1] for node in given)):
        return ()
    # No legacy equal-copy fallback for indirect evidence, even in old APIs.
    exact = narrative_step_locator(model.steps)
    if any(exact(node) is None for node in nodes):
        return ()
    if any(source_number(model, node) != numbers[0] for node in given):
        return ()
    try:
        if not all(node.rule is ProofRule.GIVEN or (
                node.rule is ProofRule.INFERENCE and (
                    replayable_inference(node.conclusion, node) if node.premises
                    else definitional_step(node))) for node in nodes):
            return ()
    except (TypeError, ValueError, AttributeError, IndexError, KeyError):
        return ()
    return numbers


def duplicate_group_relation_notice(model, step_index: int, previous_latex: set[str]) -> str | None:
    """Replace a repeated *display* with its source tags, never a new proof.

    Only typed cyclic group relations are eligible, and the root is preserved.
    The caller records a formula in previous_latex only after it has been shown.
    """
    from web_group_proof_common import _group_proof_statement_latex
    step = model.steps[step_index]
    fact = step.conclusion
    if (model.root_index == step_index
            or not isinstance(fact, Relation)
            or fact.relation_type is not RelationType.EQUALITY
            or not isinstance(fact.lhs, TodaPrimaryGroup)
            or not isinstance(fact.rhs, FiniteCyclicGroup)):
        return None
    latex, fallback = _group_proof_statement_latex(fact)
    if fallback is not None or not latex or latex not in previous_latex:
        return None
    numbers = model.step_citation_numbers[step_index]
    if not numbers:
        return ""
    references = ", ".join(f"[R{number}]" for number in numbers)
    return references + "による導出も同じ群構造を示す."

def _project_eta_definition_evidence(model, step):
    """Return citations and exact definition nodes of a checked eta transport.

    Equality and map presentations share the same canonical specialization
    checks. A generator image may consume one or two matching suspensions,
    but unrelated ancestors are never treated as definition evidence.
    """
    from expression import Multiple, Suspension
    from phase165_r12_r20_eta_definition import TodaEtaFamilyGeneralDefinition
    from phase165_r12_r21_eta_generator_chain import _eta_pair, _composition_eta_suspensions
    from phase165_r12_r28_presentation_connection import _matching_eta_name
    from phase165_r14_r14_diagonal_and_prop42 import GeneratorSuspension
    from phase165_r14_r6_generic_iso import GeneratorImage
    from phase179_r18_common_finite_order_renderer.projection import replayable_inference
    from phase179_r33_common_equality_chain_renderer.projection import source_number
    from toda_rules import TodaEtaFamilyDefinitionStatement, toda_eta_family_definition_statement

    claim = step.conclusion
    if step.rule is not ProofRule.INFERENCE:
        return (), ()
    if isinstance(claim, GeneratorImage):
        witness = GeneratorSuspension(claim.map, claim.source_generator, claim.target_generator)
        expected = (witness,) if _eta_pair(witness) is not None else _composition_eta_suspensions(claim)
        if (expected is None or len(step.premises) != len(expected)
                or not replayable_inference(claim, step)):
            return (), ()
        numbers, definitions = [], []
        for parent, target in zip(step.premises, expected):
            actual = parent.conclusion
            if (not isinstance(actual, GeneratorSuspension) or actual.map != target.map
                    or _eta_pair(actual) != _eta_pair(target)
                    or not any(node is parent for node in model.steps)):
                return (), ()
            cited, nodes = _project_eta_definition_evidence(model, parent)
            if not cited:
                return (), ()
            numbers.extend(cited)
            definitions.extend(node for node in nodes if not any(old is node for old in definitions))
        return tuple(dict.fromkeys(numbers)), tuple(definitions)
    if isinstance(claim, GeneratorSuspension):
        expected = _eta_pair(claim)
        if expected is None:
            return (), ()
    else:
        if (type(claim) is not Relation or claim.relation_type is not RelationType.EQUALITY
                or type(claim.lhs) is not Suspension):
            return (), ()
        left, right = claim.lhs.expression, claim.rhs
        if type(left) is Multiple or type(right) is Multiple:
            if (type(left) is not Multiple or type(right) is not Multiple
                    or type(left.coefficient) is not int or left.coefficient != right.coefficient):
                return (), ()
            left, right = left.expression, right.expression
        n = getattr(getattr(right, 'generator', None), 'index', None)
        if type(n) is not int or n < 3:
            return (), ()
        older, newer = (toda_eta_family_definition_statement(k) for k in (n - 1, n))
        if not (_matching_eta_name(left, older.element) and _matching_eta_name(right, newer.element)):
            return (), ()
        expected = (newer,) if n == 3 and len(step.premises) == 1 else (older, newer)
    if len(step.premises) != len(expected) or not replayable_inference(claim, step):
        return (), ()
    numbers = []
    for parent, definition in zip(step.premises, expected):
        if (parent.rule is not ProofRule.INFERENCE
                or type(parent.conclusion) is not TodaEtaFamilyDefinitionStatement
                or parent.conclusion != definition or len(parent.premises) != 1
                or parent.inference_rule is None
                or parent.inference_rule.name != 'specialize cited eta-family general definition'
                or not any(node is parent for node in model.steps)
                or not replayable_inference(definition, parent)):
            return (), ()
        source = parent.premises[0]
        if (type(source.conclusion) is not TodaEtaFamilyGeneralDefinition
                or source.conclusion != TodaEtaFamilyGeneralDefinition()):
            return (), ()
        number = source_number(model, source)
        if number is None or not any(
                c.number == number and c.reference.locator == 'Chapter V, i)'
                for c in model.citations):
            return (), ()
        numbers.append(number)
    return tuple(dict.fromkeys(numbers)), step.premises


def project_eta_definition_citation_numbers(model, step):
    """Compatibility view of the common checked eta definition evidence."""
    return _project_eta_definition_evidence(model, step)[0]


def project_specialization_citation_evidence(model, step, hidden=frozenset()):
    """Return checked source numbers and the exact definition premise nodes.

    A definition is evidence for displayed prose only when the source has a
    reference body. Preserve the existing citation policy and zero-chain guard.
    No new proof node or literature reference is created.
    """
    numbers, definition_steps = _project_eta_definition_evidence(model, step)
    if not numbers and hidden:
        from phase168_r3_29_order_projection import project_scoped_step_representatives
        from phase179_r18_common_finite_order_renderer.projection import replayable_inference

        rel = step.conclusion
        if (step.rule is not ProofRule.INFERENCE or step.inference_rule is None
                or step.inference_rule.name != 'zero equality implies zero'
                or len(step.premises) != 2 or not is_zero_relation(rel)
                or not replayable_inference(rel, step)):
            return (), ()
        zero, eq = step.premises
        if (type(eq.conclusion) is not Relation or eq.conclusion.relation_type is not RelationType.EQUALITY
                or not is_zero_relation(zero.conclusion)
                or eq.conclusion.lhs != rel.lhs or eq.conclusion.rhs != zero.conclusion.lhs):
            return (), ()
        lookup = {id(s): i for i, s in enumerate(model.steps)}
        if id(eq) not in lookup:
            return (), ()
        reps = project_scoped_step_representatives(model)
        if reps[lookup[id(eq)]] not in hidden:
            return (), ()
        numbers, definition_steps = _project_eta_definition_evidence(model, eq)
    if not all(any(c.number == n and c.statement_bodies for c in model.citations)
               for n in numbers):
        definition_steps = ()
    return numbers, definition_steps


def project_specialization_citation_numbers(model, step, hidden=frozenset()):
    """Compatibility projection of the same checked specialization evidence."""
    return project_specialization_citation_evidence(model, step, hidden)[0]


def is_zero_relation(value, *, lhs_type=object):
    """Recognize a typed zero relation, optionally constraining its left operand."""
    from expression import Zero
    return (type(value) is Relation and value.relation_type is RelationType.ZERO
            and type(value.rhs) is Zero and isinstance(value.lhs, lhs_type))


def project_generator_order_reason(step):
    """Name the already displayed finite cyclic presentation as the reason."""
    from expression import Multiple
    from phase179_r18_common_finite_order_renderer.projection import replayable_inference

    rel = step.conclusion
    if (step.rule is not ProofRule.INFERENCE or not is_zero_relation(rel)
            or type(rel.lhs) is not Multiple or len(step.premises) != 1):
        return None
    parent = step.premises[0].conclusion
    if (type(parent) is Relation and parent.relation_type is RelationType.EQUALITY
            and type(parent.lhs) is TodaPrimaryGroup and type(parent.rhs) is FiniteCyclicGroup
            and type(parent.rhs.order) is int and parent.rhs.order >= 2
            and rel.lhs.coefficient == parent.rhs.order
            and rel.lhs.expression == parent.rhs.generator
            and replayable_inference(rel, step)):
        return '生成元の位数より, '
    return None


def project_exhaustive_case_sentences(model, order, body_by_step, *, suppressed=(), replaced=()):
    """Consolidate exclusive, replayable exhaustive cases before emitting prose.

    The case statements and replayed elimination supply the mathematical
    evidence; the rendered text is only a presentation guard. The underlying
    steps and citation ownership remain unchanged.
    """
    from phase165_r52_partial_proof import ProofSearchStatus
    from phase168_r3_3_proof_narrative_model import narrative_graph_context
    from phase168_r3_29_order_projection import project_scoped_step_representatives
    from phase179_r18_common_finite_order_renderer.projection import replayable_inference
    from phase182_lemma52_double import CaseClaim, IndexCase
    from web_group_proof_common import _group_proof_statement_latex

    empty = (frozenset(), {})
    if model.status is not ProofSearchStatus.COMPLETE or model.open_goals:
        return empty
    try:
        reps = project_scoped_step_representatives(model)
    except ValueError:
        return empty
    context = narrative_graph_context(model, representatives=reps)
    if context is None:
        return empty
    scope, parents, consumers, _ = context
    order = tuple(order)
    positions = {i: p for p, i in enumerate(order)}
    if len(positions) != len(order) or any(type(i) is not int or i not in reps or i not in scope for i in order):
        return empty
    protected = {reps[i] for i in model.root_indices + model.hypothesis_indices}
    occupied = set(suppressed) | set(replaced) | protected
    hidden, sentences = set(), {}

    def display(i):
        latex = getattr(body_by_step.get(i), 'statement_latex', None)
        expected, fallback = _group_proof_statement_latex(model.steps[i].conclusion, scoped=True)
        return latex if isinstance(latex, str) and latex and latex == expected and fallback is None else None

    for i in order:
        step = model.steps[i]
        if (i in occupied or i in hidden or i in sentences or step.rule is not ProofRule.INFERENCE
                or len(parents[i]) != 2 or model.step_citation_numbers[i]):
            continue
        branches = tuple(reps[p] for p in parents[i])
        claims = tuple(model.steps[p].conclusion for p in branches)
        if (not all(type(c) is CaseClaim for c in claims)
                or {c.case for c in claims} != {IndexCase.POSITIVE_STEM, IndexCase.LOW_DIMENSION}
                or claims[0].index != claims[1].index
                or any(type(c.statement) is not type(step.conclusion) or c.statement != step.conclusion for c in claims)):
            continue
        if not replayable_inference(step.conclusion, step):
            continue
        if any(p not in positions or p in occupied or p in hidden or p in sentences
               or consumers[p] != {i} or model.steps[p].rule is not ProofRule.INFERENCE
               or model.step_citation_numbers[p] or not replayable_inference(model.steps[p].conclusion, model.steps[p])
               for p in branches):
            continue
        start = min(positions[p] for p in branches)
        if positions[i] != start + 2 or set(order[start:positions[i]]) != set(branches):
            continue
        target = display(i)
        if not target or any(not (text := display(p)) or text.count(r'\quad\Longrightarrow\quad ') != 1
                             or text.split(r'\quad\Longrightarrow\quad ')[1] != target for p in branches):
            continue
        citations = set()
        admissible = True
        for p, claim in zip(branches, claims):
            prior_case = False
            for original in parents[p]:
                premise, r = model.steps[original], reps[original]
                if r not in positions or positions[r] >= start or r in suppressed or r in replaced or r in hidden or r in sentences:
                    admissible = False
                    break
                if premise.rule is ProofRule.GIVEN:
                    numbers = model.step_citation_numbers[original]
                    if not numbers or not all(len([c for c in model.citations if c.number == n
                                                  and original in c.step_indices and c.statement_bodies]) == 1
                                              for n in numbers):
                        admissible = False
                        break
                    citations.update(numbers)
                elif (premise.rule is ProofRule.INFERENCE and type(premise.conclusion) is CaseClaim
                      and premise.conclusion.index == claim.index and premise.conclusion.case is claim.case
                      and display(r)):
                    prior_case = True
                else:
                    admissible = False
                    break
            if not admissible or not prior_case:
                admissible = False
                break
        if not admissible or not citations:
            continue
        tags = ', '.join(f'[R{n}]' for n in sorted(citations))
        hidden.update(branches)
        sentences[i] = tags + 'および既に示した各場合の結果より, いずれの場合も $' + target + '$.'
    return frozenset(hidden), sentences
