"""Common typed reference sentence projection. No source lookup."""
from phase168_r3_27_typed_statement_projection import typed_sentence
from web_group_proof_common import _group_proof_statement_latex


def _verified_source_sentence(statement: object) -> str | None:
    """Render only a uniquely verified, canonical typed source statement."""
    from phase178_r17r3_common_renderer.projection import cited_512_reference_sentence
    cited_512 = cited_512_reference_sentence(statement)
    if cited_512 is not None:
        return cited_512
    from phase173_r4_r1_lemma54_source_bridge.source import TodaLemma54TypedSource

    if type(statement) is TodaLemma54TypedSource and statement == TodaLemma54TypedSource():
        return (
            r"$\nu_4\in\pi_7^4$, "
            r"$H(\nu_4)=\iota_7$ および "
            r"$2E\nu_4=E^2\nu'$."
        )

    from phase175_r4r12r10r1_cited_511_public.source import (
        CitedToda511, canonical_511, verify_cited_511,
    )
    if type(statement) is CitedToda511:
        if statement != CitedToda511(canonical_511()):
            return None
        verify_cited_511()
        latex, fallback = _group_proof_statement_latex(statement.statement)
        if latex is None or fallback is not None:
            return None
        return "$" + latex + "$."

    from phase175_r4r10_cited_58_prop25_public.source import (
        CitedToda58SignedDelta, canonical_toda58, source_positions,
    )
    if type(statement) is CitedToda58SignedDelta:
        if statement != CitedToda58SignedDelta(canonical_toda58()):
            return None
        source_positions()
        return r"$\Delta(\iota_9)=\pm(2\nu_4-E\nu')$."
    return None


def project_cited_proof_step_reference_bodies(
    reference: object, cited_steps: tuple[object, ...],
) -> tuple[str, ...]:
    """Render an actual cited GIVEN when an assertion-ID body was not attached.

    Preserve the established Lemma 5.4 fallback. For Toda (4.8) and (5.5),
    require a unique canonical cited GIVEN with explicit source provenance,
    plus reverified adopted source text and chronological position. This is
    display-only: neither source links nor ProofSteps are created here.
    """
    from proof import LiteratureReference, ProofRule, ProofStep

    if not isinstance(reference, LiteratureReference) or not isinstance(cited_steps, tuple):
        return ()
    locator = reference.locator or reference.label
    candidates = tuple(
        (step, _verified_source_sentence(step.conclusion))
        for step in cited_steps
        if isinstance(step, ProofStep) and step.rule is ProofRule.GIVEN
        and not step.premises
    )
    verified = tuple(
        sentence for step, sentence in candidates
        if sentence is not None and locator == "Lemma 5.4"
    )
    if verified:
        return verified if len(verified) == 1 else ()

    from phase174_r3_r6_r4_common_reference.projection import (
        project_verified_cited_toda_given_reference_body,
    )
    return project_verified_cited_toda_given_reference_body(reference, cited_steps)


def _project_reviewed_source_schema(assertion, registry, statement):
    """Render the reviewed part of a registered source, never an entire chapter.

    This is presentation only. No archive entry becomes a proof premise.
    The canonical schema, locator, position and adopted text digest must agree.
    """
    scope = assertion.scope
    if not (isinstance(scope, tuple) and len(scope) == 3
            and scope[0] == 'reviewed adopted source schema'):
        return None
    from hashlib import sha256
    from phase182_lemma52_hopf import (
        REVIEWED, Toda21CompositionSchema, Toda26HopfBracketSchema,
        Toda45SuspensionCompositionSchema,
    )
    from phase182_lemma52_double import (
        DOUBLE_REVIEWED, Toda11CosetSchema, Toda12ZeroEntrySchema,
        Toda13SuspensionSchema, Toda14CompositionSchema,
        Toda37RepresentativeSchema,
    )
    from phase182_lemma52_closure import (
        PRIMARY_ID, PRIMARY_DIGEST, Toda43PrimaryGroupDefinition,
    )
    from unified_statement_registry import AssertionKind, AssertionOrigin

    reviewed = REVIEWED + DOUBLE_REVIEWED + (
        (PRIMARY_ID.removeprefix('phase182:typed:'), '(4.3)', 6600,
         PRIMARY_DIGEST, Toda43PrimaryGroupDefinition()),
    )
    matches = tuple(row for row in reviewed if row[0] == scope[1])
    if len(matches) != 1:
        return None
    source_id, locator, position, digest, canonical = matches[0]
    if (scope[2] != digest
            or assertion.assertion_id != 'phase182:typed:' + source_id
            or assertion.kind is not AssertionKind.STATEMENT
            or assertion.origin is not AssertionOrigin.FIXED_STATEMENT
            or assertion.dependencies or assertion.content is not statement
            or type(statement) is not type(canonical) or statement != canonical):
        return None
    reference = registry.reference(assertion.reference_id)
    if (reference.locator != locator or reference.publication_position != position
            or reference.publication_order_domain is None):
        return None
    archives = tuple(entry for entry in registry.assertions_for(assertion.reference_id)
                     if entry.origin is AssertionOrigin.SOURCE_ARCHIVE
                     and isinstance(entry.content, dict)
                     and entry.content.get('source_statement_id') == source_id)
    if len(archives) != 1:
        return None
    archived = archives[0].content
    source_text = archived.get('source_text')
    if (not isinstance(source_text, str)
            or archived.get('source_sha256') != digest
            or archived.get('proof_eligible') is not False
            or sha256(source_text.encode('utf-8')).hexdigest() != digest):
        return None

    if type(statement) is Toda26HopfBracketSchema:
        return (
            r'$\alpha\in[K,S^m]$, $\beta\in\pi_k(K)$, '
            r'$\gamma\in\pi_i(S^k)$ とする.' '\n'
            r'$E(\alpha\circ\beta)=\beta\circ\gamma=0$ のとき,' '\n'
            r'$H\{E\alpha,E\beta,E\gamma\}_1='
            r'-\Delta^{-1}(\alpha\circ\beta)\circ E^2\gamma$.'
        )
    if type(statement) is Toda45SuspensionCompositionSchema:
        return (
            r'$n=2,4,8$ のとき, 任意の $i$ に対して,' '\n'
            r'$E:\pi_{i-1}(S^{n-1})\to\pi_i(S^n)$ は単射である.' '\n'
            r'任意の整数 $r$ と $\beta\in\pi_{i-1}(S^{n-1})$ に対して,' '\n'
            r'$(r\iota_{n-1})\circ\beta=r\beta$.'
        )
    if type(statement) is Toda21CompositionSchema:
        return (
            r'合成が定義されるとき,' '\n'
            r'$\alpha\circ(\beta_1\pm\beta_2)='
            r'\alpha\circ\beta_1\pm\alpha\circ\beta_2$.' '\n'
            r'$(\alpha_1\pm\alpha_2)\circ E\beta='
            r'\alpha_1\circ E\beta\pm\alpha_2\circ E\beta$.'
        )
    if type(statement) is Toda13SuspensionSchema:
        return (
            r'$n\ge0$ に対して,' '\n'
            r'$-E\{\alpha,E^n\beta,E^n\gamma\}_n'
            r'\subset\{E\alpha,E^{n+1}\beta,E^{n+1}\gamma\}_{n+1}$.'
        )
    if type(statement) is Toda14CompositionSchema:
        return (
            r'$\alpha\circ E^n\beta=\beta\circ\gamma='
            r'\gamma\circ\delta=0$ のとき,' '\n'
            r'$\{\alpha,E^n\beta,E^n\gamma\}_n\circ E^{n+1}\delta'
            r'=(-1)^{n+1}\alpha\circ E^n\{\beta,\gamma,\delta\}$.'
        )
    if type(statement) is Toda37RepresentativeSchema:
        return (
            r'$r$ を整数, $\beta\in\pi_{m+k}(S^m)$, '
            r'$k>0$, $r\beta=0$ とする.' '\n'
            r'$r\equiv2\pmod{4}$ のとき,' '\n'
            r'$E\beta\circ\eta_{m+k+1}\in'
            r'\{r\iota_{m+1},E\beta,r\iota_{m+k+1}\}_1$.' '\n'
            r'ここで $\eta_{m+k+1}$ は '
            r'$\pi_{m+k+2}(S^{m+k+1})\cong\mathbb{Z}/2$ の生成元である.'
        )
    if type(statement) is Toda12ZeroEntrySchema:
        return (
            r'$\alpha,\beta,\gamma$ のいずれかが $0$ ならば,' '\n'
            r'$0\in\{\alpha,E^n\beta,E^n\gamma\}_n$.'
        )
    if type(statement) is Toda11CosetSchema:
        return (
            r'$[E^{n+1}W,Z]$ がアーベル群, 特に $n>0$ の場合,' '\n'
            r'$\{\alpha,E^n\beta,E^n\gamma\}_n$ は '
            r'$[E^{n+1}W,Z]$ の中で次の部分群の剰余類である.' '\n'
            r'$[E^{n+1}X,Z]\circ E^{n+1}\gamma'
            r'+\alpha\circ E^n([EW,Y])$.'
        )
    if type(statement) is Toda43PrimaryGroupDefinition:
        return (
            r'$\pi_i(S^n;2)$ を通常のホモトピー群の $2$-primary 成分とする.' '\n'
            r'$\pi_i^n:=\begin{cases}'
            r'\pi_n(S^n)&i=n,\\'
            r'E^{-1}(\pi_{2n}(S^{n+1};2))&i=2n-1,\\'
            r'\pi_i(S^n;2)&i\ne n,2n-1'
            r'\end{cases}$.'
        )
    return None


def _project_certified_general_reference_body(assertion: object, registry: object,
                                         statement: object) -> str | None:
    """Show already-cited general laws when source identity and typed data agree."""
    from unified_statement_registry import (
        AssertionEntry, AssertionKind, AssertionOrigin, ReferenceKind,
        UnifiedStatementRegistry,
    )
    from phase174_r3_r7_r12_toda59_annihilator_source.source import (
        CitedFamilyAnnihilator, SOURCE_ANNIHILATOR_LOCATOR,
    )
    from phase174_r3_r7_r28_prop27_typed_literature_registration.registration import (
        Prop27UniversalLiteratureStatement,
    )

    if not isinstance(registry, UnifiedStatementRegistry) or not isinstance(assertion, AssertionEntry):
        return None
    try:
        if registry.assertion(assertion.assertion_id) is not assertion:
            return None
        reference = registry.reference(assertion.reference_id)
    except KeyError:
        return None
    if (assertion.kind is not AssertionKind.STATEMENT
            or assertion.origin is not AssertionOrigin.FIXED_STATEMENT
            or assertion.dependencies
            or assertion.content is not statement
            or not isinstance(reference.publication_position, int)
            or reference.publication_position <= 0):
        return None

    reviewed_sentence = _project_reviewed_source_schema(assertion, registry, statement)
    if reviewed_sentence is not None:
        return reviewed_sentence

    if type(statement) is CitedFamilyAnnihilator:
        if (statement != CitedFamilyAnnihilator(
                left_family_id=4, right_family_id=2,
                minimum_left_index=6, right_index_offset=3,
                citation_locator=SOURCE_ANNIHILATOR_LOCATOR,
            )
                or not assertion.assertion_id.endswith(
                    ':isolated:toda:(5.9):nu_eta_general:statement')
                or not assertion.reference_id.endswith(
                    ':isolated:toda:(5.9):nu_eta_general')
                or assertion.scope != 'nu_n composed eta_(n+3) = 0, n>=6'
                or reference.kind is not ReferenceKind.EQUATION
                or reference.locator != '(5.9)'
                or reference.source_id != (
                    'sources/toda/Toda_05_2.tex '
                    '(adopted; printed edition unchecked)'
                )):
            return None
        return r'$n\ge6$ に対して, $\nu_n\circ\eta_{n+3}=0$.'

    if type(statement) is Prop27UniversalLiteratureStatement:
        if (statement != Prop27UniversalLiteratureStatement()
                or not assertion.assertion_id.endswith(
                    ':typed_literature:assertion:toda:prop2.7')
                or not assertion.reference_id.endswith(
                    ':typed_literature:toda:prop2.7')
                or assertion.scope != ('n >= 2', 'n even', 'sign undetermined')
                or reference.kind is not ReferenceKind.PROPOSITION
                or reference.locator != 'Proposition 2.7'
                or reference.source_id != 'toda:tex:ch2:0018'):
            return None
        return (r'$n\ge2$ を偶数とすると, '
                r'$H(\Delta(\iota_{2n+1}))=\pm2\iota_{2n-1}$.')

    from phase175_r4r10_cited_58_prop25_public.source import (
        CHAPTER_2, CitedTodaProp25, PROPOSITION_ASSERTION_ID,
        PROPOSITION_REFERENCE_ID, source_positions,
    )
    if type(statement) is CitedTodaProp25:
        import re

        if (statement != CitedTodaProp25()
                or re.fullmatch(r'(?:shared:[0-9]+:)?' + re.escape(PROPOSITION_ASSERTION_ID),
                                assertion.assertion_id) is None
                or re.fullmatch(r'(?:shared:[0-9]+:)?' + re.escape(PROPOSITION_REFERENCE_ID),
                                assertion.reference_id) is None
                or assertion.assertion_id[:-len(PROPOSITION_ASSERTION_ID)]
                    != assertion.reference_id[:-len(PROPOSITION_REFERENCE_ID)]
                or assertion.scope != 'source formula only; not pi_9^5 group result'
                or reference.kind is not ReferenceKind.PROPOSITION
                or reference.locator != statement.locator
                or reference.source_id != CHAPTER_2 + ' (adopted Japanese TeX; original edition unverified)'):
            return None
        if reference.publication_position != source_positions()[PROPOSITION_REFERENCE_ID]:
            return None
        # Quote only the composition law used by the typed cited rule, not
        # the separate Whitehead product clause. Preserve all source conditions.
        return (
            r'$\alpha\in\pi_{i+1}(S^{2m+1})$, '
            r'$\beta\in\pi_{j-1}(S^{i-1})$ に対して, '
            r'$\Delta(\alpha)\circ\beta\subset\Delta(\alpha\circ E^2\beta)$. '
            r'$m$ が奇数, $j<3m-1$, または関係する元が '
            r'$2$-primary 成分にあるとき, 包含は等号に置き換えられる.'
        )
    return None

def project_reference_locator(citation, model, *, completed: bool) -> str:
    """Display a verified citation heading without changing source identity.

    Incomplete records retain their raw heading. For completed proofs, apply
    the existing typed DB and family projections and the reviewed source alias.
    The caller supplies the validated model; no lookup or rule replay occurs.
    """
    locator = citation.reference.locator or citation.reference.label
    if not completed:
        return locator

    from phase172_r5_prior_reference_display.projection import display_prior_reference_locator
    from phase174_r3_r6_r3_common_narrative.projection import display_cited_nu_family_locator

    displayed = display_prior_reference_locator(citation, model)
    family = display_cited_nu_family_locator(citation, model)
    if family is not None:
        return family
    if displayed is not None:
        return displayed

    if (locator == "LABEL lem:double-coset"
            and "phase182:typed:toda:tex:ch1:0004" in citation.assertion_ids
            and citation.reference_ids):
        from phase182_lemma52_double import Toda11CosetSchema
        from proof import ProofRule

        for index in citation.step_indices:
            if type(index) is not int or not 0 <= index < len(model.steps):
                continue
            step = model.steps[index]
            reference = getattr(step.inference_rule, "literature_reference", None)
            if (step.rule is ProofRule.GIVEN and not step.premises
                    and type(step.conclusion) is Toda11CosetSchema
                    and step.conclusion == Toda11CosetSchema()
                    and getattr(reference, "locator", None) == locator
                    and index < len(model.step_citation_numbers)
                    and citation.number in model.step_citation_numbers[index]):
                return "Lemma 1.1"
    return locator


def project_step_rule_reference(step, *, source_scope=None):
    """Project attached rule metadata under the current source policy.

    A scoped proof must derive its citations from screened source steps.
    Rule metadata alone does not establish a new eligible scoped source.
    Unscoped results retain the historical rule-reference display policy.
    This function does not authenticate or replay evidence.
    """
    from proof import ProofRule

    rule = step.inference_rule
    if rule is None or rule.literature_reference is None:
        return None
    if source_scope is not None and step.rule is not ProofRule.GIVEN:
        return None
    return rule.literature_reference


def project_reference_bodies(registry, assertion_ids, *, scoped=False):
    """Project only cited, typed source statements, including registered composite fields.

    Reviewed adopted sources use their checked transcription in every context.
    Failed reviewed-source checks do not enter the generic formatting fallback.
    The scoped keyword remains only for the historical generic display fallback.
    Composite expansion follows the assertion's registered field scope. It does
    not read text from a literature catalog or create a new proof premise.
    """
    if registry is None:
        return ()
    from dataclasses import fields, is_dataclass
    from phase165_r12_r20_eta_definition import TodaEtaFamilyGeneralDefinition
    from phase169_r10d2_general_family_definition.family_citation import (
        CitedStableFamilyDefinition, cited_family_reference_sentence,
    )
    from phase165_r12_r11_prop42_unified import TodaProp42GeneralExactnessStatement
    from phase165_r12_r15_toda51 import Toda51BelowDiagonalZeroStatement
    from phase165_r52_r27_r5_literature import Toda52UniversalStatement, TodaProp44UniversalStatement
    from phase174_r3_r6_r2_prop44_lemma54.source import (
        TodaPreProp44SplittingStatement,
    )
    from phase165_r57_r8_eta_specialization import _is_generic_eta_group_relation
    from toda_rules import Toda45IsomorphismStatement
    from expression import ScalarSymbol, ScalarSum, ScalarProduct
    from homotopy_groups import TodaIteratedSuspensionMap, TodaPrimaryGroupZeroStatement
    from proof import Relation
    from phase174_r3_r6_r4_common_reference.projection import (
        project_cited_universal_toda_reference_body,
    )

    result = []
    for assertion_id in assertion_ids:
        assertion = registry.assertion(assertion_id)
        content = assertion.content
        scope = getattr(assertion, "scope", ())
        # The registered namespace is also checked so that changing the scope
        # marker cannot silently downgrade a reviewed source to generic text.
        if (assertion.assertion_id.startswith('phase182:typed:')
                or (isinstance(scope, tuple) and scope
                    and scope[0] == 'reviewed adopted source schema')):
            from unified_statement_registry import AssertionEntry, UnifiedStatementRegistry
            if (not isinstance(registry, UnifiedStatementRegistry)
                    or not isinstance(assertion, AssertionEntry)
                    or registry.assertion(assertion_id) is not assertion):
                continue
            sentence = _project_reviewed_source_schema(
                assertion, registry, content,
            )
            if sentence is not None and sentence not in result:
                result.append(sentence)
            continue
        statements = (content,)
        if (isinstance(scope, tuple) and len(scope) >= 2
                and scope[0] == "typed_composite_fields"):
            field_names = scope[1]
            if not isinstance(field_names, tuple) or len(field_names) < 2:
                raise ValueError("registered composite field scope is inconsistent")
            content_fields = (
                tuple(field.name for field in fields(content))
                if is_dataclass(content) and not isinstance(content, type) else ()
            )
            if content_fields == field_names:
                statements = tuple(getattr(content, field_name) for field_name in field_names)
            else:
                # The registered component bridge retains the parent's scope
                # on an atomic child. Validate the exact parent dependency and
                # field content instead of expanding this child a second time.
                dependencies = getattr(assertion, "dependencies", ())
                if not isinstance(dependencies, tuple) or len(dependencies) != 1:
                    raise ValueError("registered composite field scope is inconsistent")
                parent = registry.assertion(dependencies[0])
                parent_content = parent.content
                parent_fields = (
                    tuple(field.name for field in fields(parent_content))
                    if is_dataclass(parent_content) and not isinstance(parent_content, type) else ()
                )
                if (parent.scope != scope
                        or parent_fields != field_names
                        or not any(
                            type(content) is type(getattr(parent_content, field_name))
                            and content == getattr(parent_content, field_name)
                            for field_name in field_names
                        )):
                    raise ValueError("registered composite field scope is inconsistent")

        for statement in statements:
            sentence = _verified_source_sentence(statement)
            # Correct the source display when a previously checked adopted
            # printed equation is strictly stronger than its conservative
            # internal up-to-sign claim. This is a reference transcription,
            # never a new theorem or Narrative rule.
            from toda_rules import TodaDeltaImageUpToSignStatement
            if type(statement) is TodaDeltaImageUpToSignStatement:
                from phase174_r3_r7_r34_prior_lower_delta_source_wiring.source import (
                    checked_prior_statements,
                )
                from unified_statement_registry import AssertionOrigin
                cited = registry.reference(assertion.reference_id)
                if (assertion.origin is AssertionOrigin.FIXED_STATEMENT
                        and cited.locator == "(5.10)"
                        and statement == checked_prior_statements()[1]):
                    from toda_proof_narrative_renderer import render_toda_expression_latex
                    lhs = render_toda_expression_latex(statement.element)
                    rhs = render_toda_expression_latex(statement.positive_value)
                    sentence = rf"$\Delta({lhs})={rhs}$."
            if isinstance(statement, TodaEtaFamilyGeneralDefinition):
                if statement.lower_bound == 2:
                    sentence = r"$n\ge 2$ に対し, $\eta_n=E^{n-2}\eta_2$ と定義する."
            elif isinstance(statement, CitedStableFamilyDefinition):
                sentence = cited_family_reference_sentence(statement)
            elif (isinstance(statement, TodaPrimaryGroupZeroStatement)
                  and isinstance(statement.group.group_dimension, ScalarSymbol)
                  and statement.group.sphere_dimension == 1):
                sentence = r"$\pi_i^1=0\quad(i>1)$."
            elif isinstance(statement, Toda51BelowDiagonalZeroStatement):
                sentence = r"$\pi_i^n=0\quad(i<n)$."
            elif (type(statement) is TodaProp44UniversalStatement
                  and statement == TodaProp44UniversalStatement()):
                sentence = (
                    r"$\alpha\in\pi_{2n-1}^{n}$ で "
                    r"$H(\alpha)=\pm\iota_{2n-1}$ とする."
                    "\n"
                    r"このとき, 任意の $i$ に対して次の写像は同型である."
                    "\n"
                    r"$\pi_{i-1}^{n-1}\oplus\pi_i^{2n-1}"
                    r"\xrightarrow{\;\cong\;}\pi_i^n,\quad"
                    r"(\beta,\gamma)\longmapsto E\beta+\alpha\circ\gamma$."
                    "\n"
                    r"特に $E:\pi_{i-1}^{n-1}\to\pi_i^{n}$ は単射である."
                )
            elif (type(statement) is TodaPreProp44SplittingStatement
                  and statement == TodaPreProp44SplittingStatement()):
                sentence = (
                    r"$n=2,4,8$ のとき,"
                    "\n"
                    r"Hopf fibration $h:S^{2n-1}\to S^n$ が存在し,"
                    "\n"
                    r"$E+h_*:\pi_{i-1}(S^{n-1})\oplus\pi_i(S^{2n-1})"
                    r"\xrightarrow{\cong}\pi_i(S^n)$"
                    "\n"
                    r"は任意の $i$ で同型である (Steenrod 1951 を引用)."
                )
            elif isinstance(statement, TodaProp42GeneralExactnessStatement):
                sentence = (
                    r"$\pi_i^n\xrightarrow{E}\pi_{i+1}^{n+1}"
                    r"\xrightarrow{H}\pi_{i+1}^{2n+1}"
                    r"\xrightarrow{\Delta}\pi_{i-1}^{n}"
                    r"\xrightarrow{E}\pi_i^{n+1}$ は完全."
                )
            elif isinstance(statement, Toda52UniversalStatement):
                if (statement.variable == "i" and statement.minimum_i == 3
                        and statement.map_formula == "alpha -> eta_2 o alpha"
                        and statement.source_group == "pi_i^3"
                        and statement.target_group == "pi_i^2"):
                    sentence = (
                        r"$i\ge 3$ に対し, "
                        r"$\eta_2\circ(-):\pi_i^3\xrightarrow{\cong}\pi_i^2$ は同型."
                    )
            elif isinstance(statement, Toda45IsomorphismStatement):
                mapping = statement.map
                n, m, k = ScalarSymbol("n"), ScalarSymbol("m"), ScalarSymbol("k")
                if (
                    isinstance(mapping, TodaIteratedSuspensionMap)
                    and mapping.exponent == ScalarSum(left=m, right=ScalarProduct(left=-1, right=n))
                    and mapping.source_group.sphere_dimension == n
                    and mapping.target_group.sphere_dimension == m
                    and mapping.source_group.group_dimension == ScalarSum(left=n, right=k)
                    and mapping.target_group.group_dimension == ScalarSum(left=m, right=k)
                ):
                    sentence = (
                        r"$n\ge k+2$, $m\ge n$, $k\ge0$ に対し, "
                        r"$E^{m-n}:\pi_{n+k}^{n}\xrightarrow{\cong}\pi_{m+k}^{m}$ "
                        r"が成り立つ."
                    )
            elif isinstance(statement, Relation) and _is_generic_eta_group_relation(statement):
                # The typed source schema, already guarded by the general
                # eta-group recognizer, has the documented n >= 4 range.
                variable = statement.lhs.sphere_dimension.name
                sentence = (
                    r"$\pi_{" + variable + r"+1}^{" + variable + r"}="
                    r"\mathbb{Z}/2\{\eta_{" + variable + r"}\}"
                    r"\quad(" + variable + r"\ge4)$."
                )
            if sentence is None:
                sentence = _project_certified_general_reference_body(
                    assertion, registry, statement,
                )
            if sentence is None:
                sentence = project_cited_universal_toda_reference_body(
                    assertion, registry, statement,
                )
            if sentence is None and not scoped:
                sentence = typed_sentence(statement, None)
            if sentence is None:
                latex, fallback = (_group_proof_statement_latex(statement, scoped=True)
                                   if scoped else _group_proof_statement_latex(statement))
                if latex is not None and fallback is None:
                    sentence = "$" + latex + "$."
            if (sentence is not None and r"\pi_{n}^{n}" in sentence
                    and r"\mathbb{Z}" in sentence and r"n\ge" not in sentence
                    and sentence.endswith("$.")):
                sentence = sentence[:-2] + r"\quad(n\ge 1)$."
            if sentence is not None and sentence not in result:
                result.append(sentence)
    return tuple(result)
