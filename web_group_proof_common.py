from dataclasses import dataclass, field
from toda_conclusion_latex_renderer import render_repository_conclusion_latex
from toda_human_readable_renderer import render_toda_public_group_relation_latex
from toda_proof_narrative_renderer import render_toda_proof_statement_latex

@dataclass(frozen=True)
class WebGroupProofStepView:
  depth: int
  statement_latex: str | None
  fallback_type_name: str | None
  rule_name: str
  role_name: str

  def __post_init__(
    self,
  ) -> None:
    if (
      isinstance(
        self.depth,
        bool,
      )
      or not isinstance(
        self.depth,
        int,
      )
    ):
      raise TypeError(
        "depth must be an int"
      )

    if self.depth < 0:
      raise ValueError(
        "depth must be nonnegative"
      )

    if (
      self.statement_latex is not None
      and not isinstance(
        self.statement_latex,
        str,
      )
    ):
      raise TypeError(
        "statement_latex must be a str or None"
      )

    if (
      self.fallback_type_name is not None
      and not isinstance(
        self.fallback_type_name,
        str,
      )
    ):
      raise TypeError(
        "fallback_type_name must be a str or None"
      )

    if (
      self.statement_latex is None
      and self.fallback_type_name is None
    ):
      raise ValueError(
        "proof step must have statement_latex "
        "or fallback_type_name"
      )

    if (
      self.statement_latex is not None
      and self.fallback_type_name is not None
    ):
      raise ValueError(
        "proof step must not have both "
        "statement_latex and fallback_type_name"
      )

    if not isinstance(
      self.rule_name,
      str,
    ):
      raise TypeError(
        "rule_name must be a str"
      )

    if not self.rule_name:
      raise ValueError(
        "rule_name must not be empty"
      )

    if not isinstance(
      self.role_name,
      str,
    ):
      raise TypeError(
        "role_name must be a str"
      )

    if not self.role_name:
      raise ValueError(
        "role_name must not be empty"
      )

@dataclass(frozen=True)
class WebGroupProofInlineSegmentView:
  kind: str
  value: str

  def __post_init__(
    self,
  ) -> None:
    if self.kind not in (
      "text",
      "strong",
      "inline_math",
      "display_math",
    ):
      raise ValueError(
        "kind must be text, strong, "
        "inline_math, or display_math"
      )

    if not isinstance(
      self.value,
      str,
    ):
      raise TypeError(
        "value must be a str"
      )

    if not self.value:
      raise ValueError(
        "value must not be empty"
      )

@dataclass(frozen=True)
class WebGroupProofRenderedLineView:
  kind: str
  indent_level: int
  prefix: str
  statement_latex: str | None
  suffix: str
  segments: tuple[
    WebGroupProofInlineSegmentView,
    ...,
  ] = ()

  def __post_init__(
    self,
  ) -> None:
    if self.kind not in (
      "heading",
      "separator",
      "text",
    ):
      raise ValueError(
        "kind must be heading, separator, or text"
      )

    if (
      isinstance(
        self.indent_level,
        bool,
      )
      or not isinstance(
        self.indent_level,
        int,
      )
    ):
      raise TypeError(
        "indent_level must be an int"
      )

    if self.indent_level < 0:
      raise ValueError(
        "indent_level must be nonnegative"
      )

    if not isinstance(
      self.prefix,
      str,
    ):
      raise TypeError(
        "prefix must be a str"
      )

    if (
      self.statement_latex is not None
      and not isinstance(
        self.statement_latex,
        str,
      )
    ):
      raise TypeError(
        "statement_latex must be a str or None"
      )

    if not isinstance(
      self.suffix,
      str,
    ):
      raise TypeError(
        "suffix must be a str"
      )

    if not isinstance(
      self.segments,
      tuple,
    ):
      raise TypeError(
        "segments must be a tuple"
      )

    for segment in self.segments:
      if not isinstance(
        segment,
        WebGroupProofInlineSegmentView,
      ):
        raise TypeError(
          "segments must contain only "
          "WebGroupProofInlineSegmentView values"
        )

@dataclass(frozen=True)
class WebGroupProofView:
  n: int
  k: int
  conclusion_latex: str
  theorem: str | None
  phase: str | None
  key: str
  steps: tuple[
    WebGroupProofStepView,
    ...,
  ]
  max_depth: int
  mode: str = "trace"
  rendered_lines: tuple[
    WebGroupProofRenderedLineView,
    ...,
  ] = ()
  partial_result: bool = False
  abstract_structure_certified: bool = False
  # Browsing metadata is deliberately outside the existing view comparison.
  prior_group_links: tuple = field(default=(), compare=False)

  def __post_init__(
    self,
  ) -> None:
    for name, value in (
      ("n", self.n),
      ("k", self.k),
    ):
      if (
        isinstance(
          value,
          bool,
        )
        or not isinstance(
          value,
          int,
        )
      ):
        raise TypeError(
          f"{name} must be an int"
        )

    if not isinstance(
      self.conclusion_latex,
      str,
    ):
      raise TypeError(
        "conclusion_latex must be a str"
      )

    if not self.conclusion_latex:
      raise ValueError(
        "conclusion_latex must not be empty"
      )

    if (
      self.theorem is not None
      and not isinstance(
        self.theorem,
        str,
      )
    ):
      raise TypeError(
        "theorem must be a str or None"
      )

    if (
      self.phase is not None
      and not isinstance(
        self.phase,
        str,
      )
    ):
      raise TypeError(
        "phase must be a str or None"
      )

    if not isinstance(
      self.key,
      str,
    ):
      raise TypeError(
        "key must be a str"
      )

    if not self.key:
      raise ValueError(
        "key must not be empty"
      )

    if not isinstance(
      self.steps,
      tuple,
    ):
      raise TypeError(
        "steps must be a tuple"
      )

    if not isinstance(self.partial_result, bool):
      raise TypeError("partial_result must be a bool")

    if not isinstance(self.abstract_structure_certified, bool):
      raise TypeError("abstract_structure_certified must be a bool")

    if self.abstract_structure_certified and not self.partial_result:
      raise ValueError("abstract certificate cannot mark a complete named proof")

    if not self.steps and not self.partial_result:
      raise ValueError(
        "steps must not be empty"
      )

    for step in self.steps:
      if not isinstance(
        step,
        WebGroupProofStepView,
      ):
        raise TypeError(
          "steps must contain only "
          "WebGroupProofStepView values"
        )

    if (
      isinstance(
        self.max_depth,
        bool,
      )
      or not isinstance(
        self.max_depth,
        int,
      )
    ):
      raise TypeError(
        "max_depth must be an int"
      )

    if self.max_depth < 0:
      raise ValueError(
        "max_depth must be nonnegative"
      )

    if self.mode not in (
      "trace",
      "outline",
      "narrative",
    ):
      raise ValueError(
        "mode must be trace, outline, or narrative"
      )

    if not isinstance(
      self.rendered_lines,
      tuple,
    ):
      raise TypeError(
        "rendered_lines must be a tuple"
      )

    for line in self.rendered_lines:
      if not isinstance(
        line,
        WebGroupProofRenderedLineView,
      ):
        raise TypeError(
          "rendered_lines must contain only "
          "WebGroupProofRenderedLineView values"
        )

    if (
      self.mode == "trace"
      and self.rendered_lines
    ):
      raise ValueError(
        "trace mode must not have rendered_lines"
      )

    if (
      self.mode != "trace"
      and not self.rendered_lines
    ):
      raise ValueError(
        "outline and narrative modes require "
        "rendered_lines"
      )

    if not isinstance(self.prior_group_links, tuple):
      raise TypeError("prior_group_links must be a tuple")
    if self.prior_group_links:
      from web_prior_group_proof_links import PriorGroupProofLink
      if self.partial_result or self.mode == "trace":
        raise ValueError("prior group links require a complete narrative")
      if not all(isinstance(link, PriorGroupProofLink) for link in self.prior_group_links):
        raise TypeError("prior_group_links must contain PriorGroupProofLink values")

def _group_proof_rule_name(
  proof_step,
) -> str:
  if proof_step.inference_rule is not None:
    return proof_step.inference_rule.name

  return proof_step.rule.value

def _ordinary_group(dimension, sphere):
    from toda_human_readable_renderer import _render_scalar_latex
    return rf'\pi_{{{_render_scalar_latex(dimension)}}}(S^{{{_render_scalar_latex(sphere)}}})'


def _bracket_projection(statement):
    from toda_human_readable_renderer import render_toda_expression_latex
    expr = render_toda_expression_latex
    bracket = expr(statement.bracket)
    if statement.bracket_suspension_exponent:
        exponent = statement.bracket_suspension_exponent
        bracket = ('E' if exponent == 1 else rf'E^{{{exponent}}}') + bracket
    if statement.bracket_sign == -1:
        bracket = '-' + bracket
    return expr(statement.outer_left) + r'\circ\left(' + bracket + r'\right)'


def _expression_latex(value):
    from expression import Multiple
    from toda_human_readable_renderer import render_toda_expression_latex, _render_scalar_latex
    if isinstance(value, Multiple) and isinstance(value.expression, Multiple):
        return _render_scalar_latex(value.coefficient) + r"\left(" + _expression_latex(value.expression) + r"\right)"
    return render_toda_expression_latex(value)


def _scoped_typed_statement_latex(statement):
    """Use typed expressions and distinguish ordinary groups from Toda groups."""
    from barratt_hilton_rules import HomotopyGroupMembershipStatement
    from expression import Expression
    from homotopy_groups import PrimaryComponentMembershipStatement, TodaPrimaryGroupMembershipStatement, TodaSuspensionMap, TodaDeltaMap
    from phase165_r14_r6_generic_iso import MapInjective
    from phase182_lemma52_hopf import HopfValueUpToSign
    from phase182_lemma52_double import CaseClaim, DefinedBracket, UniversalGroupClaim, ProjectedBracketCoset, ProjectedBracketSingleton
    from proof import Relation, RelationType
    from toda_human_readable_renderer import render_toda_expression_latex, _render_scalar_latex
    from toda_proof_narrative_renderer import render_toda_primary_group_latex
    from toda_rules import (
        TodaBracketMembershipStatement, TodaLemma52BracketCompositionMembershipStatement,
        TodaLemma52BracketRepresentativeStatement, TodaProp26HopfBracketConsequenceStatement,
        TodaDeltaPreimageUpToSignStatement, TodaDeltaImageUpToSignStatement,
        TodaProp42ExactnessStatement,
    )
    expr = _expression_latex
    group = render_toda_primary_group_latex
    if isinstance(statement, Relation) and isinstance(statement.lhs, Expression) and isinstance(statement.rhs, Expression) and statement.relation_type in (RelationType.EQUALITY, RelationType.ZERO):
        return expr(statement.lhs) + " = " + expr(statement.rhs)
    if isinstance(statement, HomotopyGroupMembershipStatement):
        return expr(statement.element) + r'\in ' + _ordinary_group(statement.group_dimension, statement.sphere_dimension)
    if isinstance(statement, TodaPrimaryGroupMembershipStatement):
        return expr(statement.element) + r'\in ' + group(statement.group)
    if isinstance(statement, PrimaryComponentMembershipStatement):
        c = statement.component
        return expr(statement.element) + r'\in ' + rf'\pi_{{{_render_scalar_latex(c.group_dimension)}}}(S^{{{_render_scalar_latex(c.sphere_dimension)}}};{c.prime})'
    if isinstance(statement, TodaBracketMembershipStatement):
        return expr(statement.element) + r'\in ' + render_toda_expression_latex(statement.bracket)
    if isinstance(statement, CaseClaim):
        latex = _group_proof_statement_latex(statement.statement, scoped=True)[0]
        if latex is None:
            return None
        variable = _render_scalar_latex(statement.index)
        condition = variable + '>3' if statement.case.value == 'i > 3' else r'1\le ' + variable + r'\le3'
        return condition + r'\quad\Longrightarrow\quad ' + latex
    if isinstance(statement, UniversalGroupClaim):
        latex = _group_proof_statement_latex(statement.relation, scoped=True)[0]
        if latex is None:
            return None
        return r'\forall\,' + _group_proof_statement_latex(statement.binding, scoped=True)[0] + r':\quad ' + latex
    if isinstance(statement, TodaLemma52BracketCompositionMembershipStatement):
        return expr(statement.element) + r'\in ' + _bracket_projection(statement)
    if isinstance(statement, TodaLemma52BracketRepresentativeStatement):
        return expr(statement.representative) + r'\in ' + _bracket_projection(statement.membership)
    if isinstance(statement, DefinedBracket):
        return expr(statement.bracket) + r'\ne\varnothing'
    if isinstance(statement, ProjectedBracketCoset):
        first = r'\{' + expr(statement.first_image) + r'\mid ' + _group_proof_statement_latex(statement.first_binding, scoped=True)[0] + r'\}'
        second = r'\{' + expr(statement.second_image) + r'\mid ' + _group_proof_statement_latex(statement.second_binding, scoped=True)[0] + r'\}'
        return r'\operatorname{Ind}\left(' + _bracket_projection(statement.membership) + r'\right)=' + first + '+' + second
    if isinstance(statement, ProjectedBracketSingleton):
        return r'\left|' + _bracket_projection(statement.membership) + r'\right|=1'
    if isinstance(statement, HopfValueUpToSign):
        return 'H(' + expr(statement.element) + r')=\pm ' + expr(statement.positive_value)
    if isinstance(statement, TodaProp26HopfBracketConsequenceStatement):
        return 'H(' + expr(statement.bracket_element) + r')\in ' + ('-' if statement.sign == -1 else '') + r'\Delta^{-1}\left(' + expr(statement.delta_preimage_value) + r'\right)\circ ' + expr(statement.right_factor)
    if isinstance(statement, TodaDeltaPreimageUpToSignStatement):
        return r'\Delta^{-1}(' + expr(statement.value) + r')=\{\varepsilon ' + expr(statement.positive_preimage) + r'\},\quad\varepsilon\in\{1,-1\}'
    if isinstance(statement, TodaDeltaImageUpToSignStatement):
        return r'\Delta(' + expr(statement.element) + r')=\pm ' + expr(statement.positive_value)
    if isinstance(statement, MapInjective):
        m = statement.map
        if isinstance(m, TodaSuspensionMap):
            return 'E:' + _ordinary_group(m.source_group.group_dimension, m.source_group.sphere_dimension) + r'\hookrightarrow ' + _ordinary_group(m.target_group.group_dimension, m.target_group.sphere_dimension)
        if isinstance(m, TodaDeltaMap):
            return r'\Delta:' + group(m.source_group) + r'\hookrightarrow ' + group(m.target_group)
    if isinstance(statement, TodaProp42ExactnessStatement):
        w = statement.window
        names = {'H': 'H', 'E': 'E', 'Δ': r'\Delta'}
        return group(w.source_term) + r'\xrightarrow{' + names[w.first_map.name] + '}' + group(w.middle_term) + r'\xrightarrow{' + names[w.second_map.name] + '}' + group(w.target_term) + r'\quad\text{ is exact}'
    return None



def _group_proof_statement_latex(
  statement,
  *, scoped=False,
) -> tuple[
  str | None,
  str | None,
]:
  if scoped:
    try:
      scoped_latex = _scoped_typed_statement_latex(statement)
    except (TypeError, ValueError, AttributeError, NotImplementedError):
      return None, type(statement).__name__
    if scoped_latex is not None:
      return scoped_latex, None
    try:
      return _group_proof_statement_latex(statement)
    except (TypeError, ValueError, AttributeError, NotImplementedError):
      return None, type(statement).__name__
  from expression import Expression
  from homotopy_groups import FiniteCyclicGroup, FreeCyclicGroup, TodaPrimaryGroup
  from phase165_r12_r2_quotient_rules import CyclicStructureStatement
  from proof import Relation, RelationType
  from homotopy_groups import TodaDeltaMap, TodaHopfInvariantMap, TodaSuspensionMap
  from phase165_r14_r6_generic_iso import MapInjective, MapIsomorphism, MapSurjective
  from phase168_r3_27_typed_statement_projection import group_tex, map_symbol_tex

  from map_property_rules import ImageZeroStatement

  # Phase 179 R18: common finite-order statement display, including open goals.
  from phase179_r18_common_finite_order_renderer.projection import finite_statement_latex
  finite_latex = finite_statement_latex(statement)
  if finite_latex is not None:
    return finite_latex, None

  if isinstance(statement, ImageZeroStatement):
    mapping = statement.map
    if isinstance(mapping, (TodaDeltaMap, TodaSuspensionMap, TodaHopfInvariantMap)):
      source = group_tex(mapping.source_group)
      target = group_tex(mapping.target_group)
      symbol = map_symbol_tex(mapping)
      if source is not None and target is not None and symbol is not None:
        return (rf'{symbol}: {source} \xrightarrow{{0}} {target}', None)

  # A display projection of the typed map property, never a proof claim.
  if isinstance(statement, (MapInjective, MapSurjective, MapIsomorphism)):
    mapping = statement.map
    if isinstance(mapping, (TodaDeltaMap, TodaSuspensionMap, TodaHopfInvariantMap)):
      source = group_tex(mapping.source_group)
      target = group_tex(mapping.target_group)
      symbol = map_symbol_tex(mapping)
      if source is not None and target is not None and symbol is not None:
        arrow = (
          r'\hookrightarrow' if isinstance(statement, MapInjective)
          else r'\twoheadrightarrow' if isinstance(statement, MapSurjective)
          else r'\xrightarrow{\cong}'
        )
        return (f'{symbol}: {source} {arrow} {target}', None)

  if (
    isinstance(statement, CyclicStructureStatement)
    and isinstance(statement.group, TodaPrimaryGroup)
    and isinstance(statement.generator, Expression)
    and (
      statement.order is None
      or (type(statement.order) is int and statement.order >= 1)
    )
  ):
    structure = (
      FreeCyclicGroup(statement.generator)
      if statement.order is None
      else FiniteCyclicGroup(statement.order, statement.generator)
    )
    try:
      cyclic_latex = render_toda_public_group_relation_latex(
        Relation(
          lhs=statement.group,
          rhs=structure,
          relation_type=RelationType.EQUALITY,
        )
      )
    except (TypeError, ValueError):
      cyclic_latex = None
    if cyclic_latex is not None:
      return cyclic_latex, None

  abstract_group = getattr(statement, "group", None)
  abstract_invariants = getattr(statement, "invariant_summands", None)
  if (isinstance(abstract_group, TodaPrimaryGroup)
      and type(abstract_group.group_dimension) is int
      and type(abstract_group.sphere_dimension) is int
      and isinstance(abstract_invariants, tuple)):
    # A typed, already verified abstract invariant has no named generator.
    # This is a generic statement formatter, not an inference or Narrative.
    from phase173_r4_r15r9_shared_abstract_renderer.projection import (
      abstract_invariants_latex,
    )
    invariant_latex = abstract_invariants_latex(abstract_invariants)
    return (
      rf"\pi_{{{abstract_group.group_dimension}}}^{{{abstract_group.sphere_dimension}}}"
      rf" \cong {invariant_latex}",
      None,
    )

  public_group_latex = (
    render_toda_public_group_relation_latex(
      statement
    )
  )

  if public_group_latex is not None:
    return (
      public_group_latex,
      None,
    )

  try:
    latex = (
      render_repository_conclusion_latex(
        statement
      )
    )
  except (
    TypeError,
    ValueError,
  ):
    latex = (
      render_toda_proof_statement_latex(
        statement
      )
    )

  if latex is None:
    return (
      None,
      type(
        statement
      ).__name__,
    )

  return (
    latex,
    None,
  )

def _split_group_proof_rendered_line(
  line: str,
) -> tuple[
  str,
  str | None,
  str,
]:
  first_math = line.find(
    "$"
  )

  if first_math < 0:
    return (
      line,
      None,
      "",
    )

  second_math = line.find(
    "$",
    first_math + 1,
  )

  if second_math < 0:
    return (
      line,
      None,
      "",
    )

  return (
    line[
      :first_math
    ],
    line[
      first_math + 1:
      second_math
    ],
    line[
      second_math + 1:
    ],
  )

def _build_group_proof_inline_segments(
  line: str,
) -> tuple[
  WebGroupProofInlineSegmentView,
  ...,
]:
  if not isinstance(line, str):
    raise TypeError("line must be a str")

  segments = []
  cursor = 0
  while cursor < len(line):
    next_math = line.find("$", cursor)
    next_strong = line.find("**", cursor)
    delimiters = tuple(
      (position, kind)
      for position, kind in (
        (next_math, "inline_math"),
        (next_strong, "strong"),
      )
      if position >= 0
    )
    if not delimiters:
      segments.append(WebGroupProofInlineSegmentView(
        kind="text", value=line[cursor:]
      ))
      break

    position, kind = min(delimiters, key=lambda item: item[0])
    if position > cursor:
      segments.append(WebGroupProofInlineSegmentView(
        kind="text", value=line[cursor:position]
      ))

    if kind == "inline_math":
      closing = line.find("$", position + 1)
      if closing < 0:
        segments.append(WebGroupProofInlineSegmentView(
          kind="text", value=line[position:]
        ))
        break
      math_value = line[position + 1:closing]
      if not math_value:
        segments.append(WebGroupProofInlineSegmentView(
          kind="text", value="$$"
        ))
        cursor = closing + 1
        continue

      is_tagged = r"\tag{" in math_value
      cursor = closing + 1
      if is_tagged:
        # A tagged equation renders as a display block.  A standalone
        # punctuation suffix otherwise becomes an orphaned HTML text span.
        # Keep the punctuation with the equation, before its equation tag.
        suffix = line[cursor:]
        if suffix.strip() in (".", "。", ",", "、"):
          mark = "." if suffix.strip() in (".", "。") else ","
          tag_position = math_value.rfind(r"\tag{")
          math_value = (
            math_value[:tag_position]
            + r"\text{" + mark + "}"
            + math_value[tag_position:]
          )
          cursor = len(line)

      segments.append(WebGroupProofInlineSegmentView(
        kind="display_math" if is_tagged else "inline_math",
        value=math_value,
      ))
      continue

    closing = line.find("**", position + 2)
    if closing < 0:
      segments.append(WebGroupProofInlineSegmentView(
        kind="text", value=line[position:]
      ))
      break
    strong_value = line[position + 2:closing]
    chunks = strong_value.split("$")
    if (len(chunks) > 1 and len(chunks) % 2 == 1
        and all(chunks[i] for i in range(1, len(chunks), 2))):
      for i, chunk in enumerate(chunks):
        if chunk:
          segments.append(WebGroupProofInlineSegmentView(
            kind="inline_math" if i % 2 else "strong", value=chunk,
          ))
    else:
      segments.append(WebGroupProofInlineSegmentView(
        kind="strong" if strong_value else "text",
        value=strong_value if strong_value else "****",
      ))
    cursor = closing + 2

  return tuple(segments)

def _build_group_proof_rendered_lines(
  markdown: str,
  *, coset_layouts=(),
) -> tuple[
  WebGroupProofRenderedLineView,
  ...,
]:
  if not isinstance(markdown, str):
    raise TypeError("markdown must be a str")

  lines = []
  display_math_lines = None
  display_math_indent_level = 0
  from phase173_r4_r15r13_unified_presentation.layout import (
    canonicalize_proof_layout,
  )
  canonical = canonicalize_proof_layout(markdown).splitlines()
  # Only a typed final-owner hint may request the presentation change. The
  # raw position and unique canonical proof row are checked as a veto.
  coset_layout = None
  if isinstance(coset_layouts, tuple) and len(coset_layouts) == 1:
    from phase183_r6b13a_projected_coset_equation_layout import ProjectedCosetEquationLayout
    hint, = coset_layouts
    raw = markdown.splitlines()
    if (type(hint) is ProjectedCosetEquationLayout
        and type(hint.markdown_position) is int and 0 <= hint.markdown_position < len(raw)
        and raw[hint.markdown_position] == hint.original_row
        and raw.count(hint.original_row) == canonical.count(hint.original_row) == 1
        and canonical.count("---") == 1
        and canonical.index("---") < canonical.index(hint.original_row)
        and hint.original_row ==
            f"{hint.prefix}${hint.subject}$ は部分群 ${hint.subgroup}$ の剰余類である."):
      coset_layout = hint
  for raw_line in canonical:
    stripped = raw_line.lstrip(" ")
    indent_level = (len(raw_line) - len(stripped)) // 2

    if stripped == "---":
      lines.append(WebGroupProofRenderedLineView(
        kind="separator", indent_level=0, prefix="",
        statement_latex=None, suffix="",
      ))
      continue

    if display_math_lines is not None:
      if stripped == r"\]":
        statement_latex = "\n".join(display_math_lines)
        lines.append(WebGroupProofRenderedLineView(
          kind="text", indent_level=display_math_indent_level,
          prefix="", statement_latex=statement_latex, suffix="",
          segments=(WebGroupProofInlineSegmentView(
            kind="display_math", value=statement_latex,
          ),),
        ))
        display_math_lines = None
        display_math_indent_level = 0
        continue
      if stripped:
        display_math_lines.append(stripped)
      continue

    if not raw_line:
      continue
    if raw_line.startswith("# "):
      continue
    if stripped.startswith("### "):
      lines.append(WebGroupProofRenderedLineView(
        kind="heading", indent_level=indent_level,
        prefix=stripped[4:], statement_latex=None, suffix="",
      ))
      continue
    if stripped.startswith("## "):
      lines.append(WebGroupProofRenderedLineView(
        kind="heading", indent_level=0,
        prefix=stripped[3:], statement_latex=None, suffix="",
      ))
      continue
    if stripped == r"\[":
      display_math_lines = []
      display_math_indent_level = indent_level
      continue

    if coset_layout is not None and raw_line == coset_layout.original_row:
      hint = coset_layout
      suffix = " は次の部分群の剰余類である."
      lines.append(WebGroupProofRenderedLineView(
        kind="text", indent_level=indent_level, prefix=hint.prefix,
        statement_latex=hint.subject, suffix=suffix,
        segments=(
          WebGroupProofInlineSegmentView(kind="text", value=hint.prefix),
          WebGroupProofInlineSegmentView(kind="inline_math", value=hint.subject),
          WebGroupProofInlineSegmentView(kind="text", value=suffix),
          WebGroupProofInlineSegmentView(kind="display_math", value=hint.subgroup),
        ),
      ))
      continue

    prefix, statement_latex, suffix = _split_group_proof_rendered_line(stripped)
    lines.append(WebGroupProofRenderedLineView(
      kind="text", indent_level=indent_level, prefix=prefix,
      statement_latex=statement_latex, suffix=suffix,
      segments=_build_group_proof_inline_segments(stripped),
    ))

  if display_math_lines is not None:
    raise ValueError("unterminated display-math block in rendered group proof")
  return tuple(lines)
