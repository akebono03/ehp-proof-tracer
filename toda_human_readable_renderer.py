from expression import (
  Composition,
  GeneratorSymbol,
  HomotopyElement,
  IteratedSuspension,
  MapApplication,
  MapSymbol,
  Multiple,
  ScalarPower,
  ScalarProduct,
  ScalarSum,
  ScalarSymbol,
  SmashProduct,
  Sum,
  Suspension,
  TodaBracket,
  WhiteheadProduct,
  Zero,
)
from toda_end_to_end_presentation import (
  TodaEndToEndCandidatePresentation,
)
from toda_ehp_presentation import (
  TodaEHPSequencePresentation,
)
from toda_presentation import (
  TodaGroupResultPresentation,
  TodaGroupStructureKind,
  TodaGroupStructurePresentation,
  TodaTargetPresentation,
)
from toda_proof_dependency import (
  TodaProofDependencyRole,
)


_GREEK_LATEX = {
  "β": r"\beta",
  "η": r"\eta",
  "ν": r"\nu",
  "σ": r"\sigma",
  "ι": r"\iota",
  "Δ": r"\Delta",
}

_SUBSCRIPT_DIGITS = {
  "₀": "0",
  "₁": "1",
  "₂": "2",
  "₃": "3",
  "₄": "4",
  "₅": "5",
  "₆": "6",
  "₇": "7",
  "₈": "8",
  "₉": "9",
}

_SUPERSCRIPT_DIGITS = {
  "⁰": "0",
  "¹": "1",
  "²": "2",
  "³": "3",
  "⁴": "4",
  "⁵": "5",
  "⁶": "6",
  "⁷": "7",
  "⁸": "8",
  "⁹": "9",
}

_PRIME_CHARS = {
  "'",
  "′",
  "″",
  "‴",
}

_ROLE_LABELS = {
  TodaProofDependencyRole.EHP_EXACTNESS: "EHP exactness",
  TodaProofDependencyRole.EHP_WINDOW: "EHP window",
  TodaProofDependencyRole.GROUP_STRUCTURE: "group structure",
  TodaProofDependencyRole.RELATION: "relation",
  TodaProofDependencyRole.ORDER: "order",
  TodaProofDependencyRole.MAP_PROPERTY: "map property",
  TodaProofDependencyRole.DEFINITION: "definition",
  TodaProofDependencyRole.LITERATURE: "literature",
  TodaProofDependencyRole.OTHER: "other",
}


def _render_unicode_math_name_latex(
  name: str,
) -> str:
  if not isinstance(
    name,
    str,
  ):
    raise TypeError(
      "name must be a str"
    )

  if not name:
    raise ValueError(
      "name must not be empty"
    )

  # Normalize exceptional DB labels without altering their typed identity.
  # The source HyoujiGen.csv stores these labels as Unicode, while their
  # mathematical TeX equivalents use nested bars and numeric subscripts.
  import re

  bar_pattern = re.compile(r"([Α-Ωα-ω])([\u0304\u0305]+)")

  def render_bars(match):
    base = _GREEK_LATEX.get(match.group(1), match.group(1))
    level = len(match.group(2))
    for _ in range(level):
      base = r"\bar{" + base + "}"
    return base

  name = bar_pattern.sub(render_bars, name)
  index_pattern = re.compile(r"([Α-Ωα-ω])([0-9]+)")
  name = index_pattern.sub(
    lambda match: match.group(1) + "".join(
      next(key for key, value in _SUBSCRIPT_DIGITS.items() if value == digit)
      for digit in match.group(2)
    ),
    name,
  )

  pieces: list[str] = []
  subscript_digits: list[str] = []
  superscript_digits: list[str] = []
  prime_count = 0

  def flush_scripts() -> None:
    nonlocal subscript_digits
    nonlocal superscript_digits

    if subscript_digits:
      pieces.append(
        "_{"
        + "".join(
          subscript_digits
        )
        + "}"
      )
      subscript_digits = []

    if superscript_digits:
      pieces.append(
        "^{"
        + "".join(
          superscript_digits
        )
        + "}"
      )
      superscript_digits = []

  for character in name:
    if character in _SUBSCRIPT_DIGITS:
      subscript_digits.append(
        _SUBSCRIPT_DIGITS[
          character
        ]
      )
      continue

    if character in _SUPERSCRIPT_DIGITS:
      superscript_digits.append(
        _SUPERSCRIPT_DIGITS[
          character
        ]
      )
      continue

    if character in _PRIME_CHARS:
      flush_scripts()

      if character == "″":
        prime_count += 2
      elif character == "‴":
        prime_count += 3
      else:
        prime_count += 1
      continue

    flush_scripts()

    pieces.append(
      _GREEK_LATEX.get(
        character,
        character,
      )
    )

  flush_scripts()

  if prime_count:
    pieces.append(
      "'" * prime_count
    )

  return "".join(
    pieces
  )


def _render_scalar_latex(
  value,
) -> str:
  if isinstance(
    value,
    bool,
  ):
    raise TypeError(
      "scalar bool is not supported"
    )

  if isinstance(
    value,
    int,
  ):
    return str(
      value
    )

  if isinstance(
    value,
    ScalarSymbol,
  ):
    return _render_unicode_math_name_latex(
      value.name
    )

  if isinstance(
    value,
    ScalarSum,
  ):
    if (
      isinstance(
        value.right,
        int,
      )
      and not isinstance(
        value.right,
        bool,
      )
      and value.right < 0
    ):
      return (
        _render_scalar_latex(
          value.left
        )
        + " - "
        + _render_scalar_latex(
          -value.right
        )
      )

    if (
      isinstance(
        value.right,
        ScalarProduct,
      )
      and value.right.left == -1
    ):
      return (
        _render_scalar_latex(
          value.left
        )
        + " - "
        + _render_scalar_latex(
          value.right.right
        )
      )

    return (
      _render_scalar_latex(
        value.left
      )
      + " + "
      + _render_scalar_latex(
        value.right
      )
    )

  if isinstance(
    value,
    ScalarProduct,
  ):
    return (
      _render_scalar_latex(
        value.left
      )
      + r"\,"
      + _render_scalar_latex(
        value.right
      )
    )

  if isinstance(
    value,
    ScalarPower,
  ):
    return (
      "{"
      + _render_scalar_latex(
        value.base
      )
      + "}^{"
      + _render_scalar_latex(
        value.exponent
      )
      + "}"
    )

  raise TypeError(
    "unsupported scalar value for LaTeX rendering"
  )


def _render_generator_symbol_latex(
  symbol: GeneratorSymbol,
) -> str:
  if not isinstance(
    symbol,
    GeneratorSymbol,
  ):
    raise TypeError(
      "symbol must be a GeneratorSymbol"
    )

  # A registered TeX fragment ending in an open numeric subscript
  # (e.g. \\mu_{3,) takes its final index inside the same braces.
  if symbol.family.startswith("\\"):
    import re
    if (
      symbol.index is not None
      and re.search(r"_\{\d+,$", symbol.family)
    ):
      return (
        symbol.family
        + _render_scalar_latex(symbol.index)
        + "}"
      )
    latex = symbol.family
  else:
    latex = _render_unicode_math_name_latex(symbol.family)

  if symbol.index is not None:
    latex += (
      "_{"
      + _render_scalar_latex(symbol.index)
      + "}"
    )

  if symbol.decoration is not None:
    latex += _render_unicode_math_name_latex(symbol.decoration)

  return latex


def _render_map_symbol_latex(
  map_symbol: MapSymbol,
) -> str:
  if not isinstance(
    map_symbol,
    MapSymbol,
  ):
    raise TypeError(
      "map_symbol must be a MapSymbol"
    )

  return _render_unicode_math_name_latex(
    map_symbol.name
  )


def render_toda_expression_latex(
  expression,
) -> str:
  def prefix_argument(value):
    latex = render_toda_expression_latex(value)
    # Scope of E or an integer multiple must remain the entire composite.
    # A compressed power is already one display atom.
    if isinstance(value, Composition) and r"\circ " in latex:
      return r"\left(" + latex + r"\right)"
    return latex

  def composition_operand(value):
    latex = render_toda_expression_latex(value)
    if isinstance(value, (Sum, Multiple)):
      return r"\left(" + latex + r"\right)"
    return latex

  if isinstance(
    expression,
    Zero,
  ):
    return "0"

  if isinstance(
    expression,
    HomotopyElement,
  ):
    if expression.generator is not None:
      return (
        _render_generator_symbol_latex(
          expression.generator
        )
      )

    return (
      _render_unicode_math_name_latex(
        expression.name
      )
    )

  if isinstance(
    expression,
    Multiple,
  ):
    if expression.coefficient == -1:
      return (
        "-"
        + prefix_argument(
          expression.expression
        )
      )

    coefficient = (
      _render_scalar_latex(
        expression.coefficient
      )
    )

    return (
      coefficient
      + prefix_argument(
        expression.expression
      )
    )

  if isinstance(
    expression,
    Sum,
  ):
    left_latex = (
      render_toda_expression_latex(
        expression.left
      )
    )

    if (
      isinstance(
        expression.right,
        Multiple,
      )
      and isinstance(
        expression.right.coefficient,
        int,
      )
      and not isinstance(
        expression.right.coefficient,
        bool,
      )
      and expression.right.coefficient < 0
    ):
      magnitude = -expression.right.coefficient

      right_latex = (
        prefix_argument(
          expression.right.expression
        )
      )

      if magnitude != 1:
        right_latex = (
          str(
            magnitude
          )
          + right_latex
        )

      return (
        left_latex
        + " - "
        + right_latex
      )

    return (
      left_latex
      + " + "
      + render_toda_expression_latex(
        expression.right
      )
    )

  if isinstance(
    expression,
    SmashProduct,
  ):
    return (
      render_toda_expression_latex(
        expression.left
      )
      + r" \wedge "
      + render_toda_expression_latex(
        expression.right
      )
    )

  if isinstance(
    expression,
    WhiteheadProduct,
  ):
    return (
      "["
      + render_toda_expression_latex(
        expression.left
      )
      + ", "
      + render_toda_expression_latex(
        expression.right
      )
      + "]"
    )

  if isinstance(
    expression,
    Composition,
  ):
    from phase169_r10eb_typed_composition_power.display import (
      typed_stable_composition_power_latex,
    )
    power = typed_stable_composition_power_latex(expression)
    if power is not None:
      return power
    # Keep the legacy sigma fallback for historical non-canonical display names.
    # Compress only a well-typed consecutive sigma family composition.
    # This is a presentation rule: the Composition tree is unchanged.
    factors = []

    def collect_composition_factors(value):
      if isinstance(value, Composition):
        collect_composition_factors(value.left)
        collect_composition_factors(value.right)
      else:
        factors.append(value)

    collect_composition_factors(expression)
    if len(factors) >= 2:
      sigma_indices = []
      for factor in factors:
        if not isinstance(factor, HomotopyElement):
          break
        symbol = factor.generator
        if (
          symbol is None
          or symbol.family not in ("σ", r"\sigma")
          or type(symbol.index) is not int
          or factor.target != symbol.index
          or factor.source != symbol.index + 7
        ):
          break
        sigma_indices.append(symbol.index)
      if len(sigma_indices) == len(factors) and all(
        following == preceding + 7
        for preceding, following in zip(sigma_indices, sigma_indices[1:])
      ):
        return (
          render_toda_expression_latex(factors[0])
          + "^{" + str(len(factors)) + "}"
        )

    # A mixed composition can contain a consecutive typed power as one part.
    # Do not compress an ill-typed composite or infer equality from labels.
    if (
      len(factors) >= 3
      and all(isinstance(factor, HomotopyElement) for factor in factors)
      and all(
        type(left.source) is int
        and type(right.target) is int
        and left.source == right.target
        for left, right in zip(factors, factors[1:])
      )
    ):
      parts = []
      index = 0
      compressed = False
      while index < len(factors):
        end_of_run = index + 1
        run_latex = None
        for end in range(index + 2, len(factors) + 1):
          segment = factors[end - 1]
          for factor in reversed(factors[index:end - 1]):
            segment = Composition(factor, segment)
          candidate = typed_stable_composition_power_latex(segment)
          if candidate is not None:
            end_of_run = end
            run_latex = candidate
        if run_latex is None:
          parts.append(render_toda_expression_latex(factors[index]))
          index += 1
        else:
          parts.append(run_latex)
          index = end_of_run
          compressed = True
      if compressed:
        return r" \circ ".join(parts)

    return (
      composition_operand(
        expression.left
      )
      + r" \circ "
      + composition_operand(
        expression.right
      )
    )

  if isinstance(
    expression,
    MapApplication,
  ):
    return (
      _render_map_symbol_latex(
        expression.map
      )
      + r"\left("
      + render_toda_expression_latex(
        expression.expression
      )
      + r"\right)"
    )

  if isinstance(
    expression,
    Suspension,
  ):
    return (
      "E"
      + prefix_argument(
        expression.expression
      )
    )

  if isinstance(
    expression,
    IteratedSuspension,
  ):
    prefix = (
      "E"
      if type(expression.exponent) is int and expression.exponent == 1
      else "E^{" + _render_scalar_latex(expression.exponent) + "}"
    )
    return prefix + prefix_argument(expression.expression)

  if isinstance(
    expression,
    TodaBracket,
  ):
    latex = (
      r"\{"
      + render_toda_expression_latex(
        expression.first
      )
      + ", "
      + render_toda_expression_latex(
        expression.second
      )
      + ", "
      + render_toda_expression_latex(
        expression.third
      )
      + r"\}"
    )

    if expression.index is not None:
      latex += (
        "_{"
        + _render_scalar_latex(
          expression.index
        )
        + "}"
      )

    return latex

  raise TypeError(
    "unsupported expression for LaTeX rendering"
  )


def render_toda_target_latex(
  target: TodaTargetPresentation,
) -> str:
  if not isinstance(
    target,
    TodaTargetPresentation,
  ):
    raise TypeError(
      "target must be a "
      "TodaTargetPresentation"
    )

  return (
    r"\pi_{"
    + _render_scalar_latex(
      target.group_dimension
    )
    + "}^{"
    + _render_scalar_latex(
      target.sphere_dimension
    )
    + "}"
  )


def _toda_public_eta_composition_factors(
  expression,
) -> tuple[
  HomotopyElement,
  ...,
] | None:
  if isinstance(
    expression,
    Composition,
  ):
    left = (
      _toda_public_eta_composition_factors(
        expression.left
      )
    )
    right = (
      _toda_public_eta_composition_factors(
        expression.right
      )
    )

    if (
      left is None
      or right is None
    ):
      return None

    return (
      left
      + right
    )

  if not isinstance(
    expression,
    HomotopyElement,
  ):
    return None

  generator = expression.generator

  if (
    generator is None
    or generator.family != "η"
    or not isinstance(
      generator.index,
      int,
    )
    or isinstance(
      generator.index,
      bool,
    )
    or generator.decoration is not None
  ):
    return None

  return (
    expression,
  )


def render_toda_public_group_generator_latex(
  expression,
) -> str:
  eta_factors = (
    _toda_public_eta_composition_factors(
      expression
    )
  )

  if (
    eta_factors is not None
    and len(
      eta_factors
    ) >= 2
  ):
    indices = tuple(
      factor.generator.index
      for factor in eta_factors
    )
    start_index = indices[
      0
    ]

    if indices == tuple(
      range(
        start_index,
        start_index
        + len(
          eta_factors
        ),
      )
    ):
      return (
        r"\eta_{"
        + str(
          start_index
        )
        + r"}^{"
        + str(
          len(
            eta_factors
          )
        )
        + "}"
      )

  if isinstance(
    expression,
    Composition,
  ):
    left = expression.left
    right = expression.right

    if (
      isinstance(
        left,
        HomotopyElement,
      )
      and isinstance(
        right,
        HomotopyElement,
      )
    ):
      left_generator = (
        left.generator
      )
      right_generator = (
        right.generator
      )

      if (
        left_generator is not None
        and right_generator is not None
        and left_generator.family
        == "ν"
        and right_generator.family
        == "ν"
        and isinstance(
          left_generator.index,
          int,
        )
        and not isinstance(
          left_generator.index,
          bool,
        )
        and isinstance(
          right_generator.index,
          int,
        )
        and not isinstance(
          right_generator.index,
          bool,
        )
        and left_generator.decoration
        is None
        and right_generator.decoration
        is None
        and right_generator.index
        == left_generator.index + 3
      ):
        return (
          r"\nu_{"
          + str(
            left_generator.index
          )
          + r"}^{2}"
        )

  return (
    render_toda_expression_latex(
      expression
    )
  )


def render_toda_group_structure_latex(
  group_structure: TodaGroupStructurePresentation,
) -> str:
  if not isinstance(
    group_structure,
    TodaGroupStructurePresentation,
  ):
    raise TypeError(
      "group_structure must be a "
      "TodaGroupStructurePresentation"
    )

  if (
    group_structure.kind
    is TodaGroupStructureKind.ZERO
  ):
    return "0"

  if (
    group_structure.kind
    is TodaGroupStructureKind.FREE_CYCLIC
  ):
    return (
      r"\mathbb{Z}\{"
      + render_toda_public_group_generator_latex(
        group_structure
        .generator
        .source_generator
      )
      + r"\}"
    )

  if (
    group_structure.kind
    is TodaGroupStructureKind.FINITE_CYCLIC
  ):
    return (
      r"\mathbb{Z}/"
      + str(
        group_structure
        .generator
        .order
        .value
      )
      + r"\{"
      + render_toda_public_group_generator_latex(
        group_structure
        .generator
        .source_generator
      )
      + r"\}"
    )

  if (
    group_structure.kind
    is TodaGroupStructureKind.DIRECT_SUM
  ):
    return r" \oplus ".join(
      render_toda_group_structure_latex(
        summand
      )
      for summand in (
        group_structure.summands
      )
    )

  raise ValueError(
    "unsupported group structure kind"
  )

def render_toda_public_group_relation_latex(
  statement,
) -> str | None:
  from homotopy_groups import (
    DirectSumGroup,
    FiniteCyclicGroup,
    FreeCyclicGroup,
    TodaPrimaryGroup,
    TodaPrimaryGroupZeroStatement,
  )
  from proof import (
    Relation,
    RelationType,
  )

  if isinstance(
    statement,
    TodaPrimaryGroupZeroStatement,
  ):
    return (
      r"\pi_{"
      + _render_scalar_latex(
        statement
        .group
        .group_dimension
      )
      + r"}^{"
      + _render_scalar_latex(
        statement
        .group
        .sphere_dimension
      )
      + "} = 0"
    )

  if (
    not isinstance(
      statement,
      Relation,
    )
    or statement.relation_type
    is not RelationType.EQUALITY
    or not isinstance(
      statement.lhs,
      TodaPrimaryGroup,
    )
    or not isinstance(
      statement.rhs,
      (
        FreeCyclicGroup,
        FiniteCyclicGroup,
        DirectSumGroup,
      ),
    )
  ):
    return None

  def render_group_structure(
    group_structure,
  ) -> str:
    if isinstance(
      group_structure,
      FreeCyclicGroup,
    ):
      return (
        r"\mathbb{Z}\{"
        + render_toda_public_group_generator_latex(
          group_structure.generator
        )
        + r"\}"
      )

    if isinstance(
      group_structure,
      FiniteCyclicGroup,
    ):
      return (
        r"\mathbb{Z}/"
        + str(
          group_structure.order
        )
        + r"\{"
        + render_toda_public_group_generator_latex(
          group_structure.generator
        )
        + r"\}"
      )

    if isinstance(
      group_structure,
      DirectSumGroup,
    ):
      return r" \oplus ".join(
        render_group_structure(
          summand
        )
        for summand in (
          group_structure.summands
        )
      )

    raise ValueError(
      "unsupported public group structure"
    )

  return (
    r"\pi_{"
    + _render_scalar_latex(
      statement.lhs.group_dimension
    )
    + r"}^{"
    + _render_scalar_latex(
      statement.lhs.sphere_dimension
    )
    + "} = "
    + render_group_structure(
      statement.rhs
    )
  )


def render_toda_group_result_latex(
  group: TodaGroupResultPresentation,
) -> str:
  if not isinstance(
    group,
    TodaGroupResultPresentation,
  ):
    raise TypeError(
      "group must be a "
      "TodaGroupResultPresentation"
    )

  return (
    render_toda_target_latex(
      group.target
    )
    + r" \cong "
    + render_toda_group_structure_latex(
      group.group_structure
    )
  )


def render_toda_ehp_sequence_latex(
  sequence: TodaEHPSequencePresentation,
) -> str:
  if not isinstance(
    sequence,
    TodaEHPSequencePresentation,
  ):
    raise TypeError(
      "sequence must be a "
      "TodaEHPSequencePresentation"
    )

  pieces = [
    render_toda_target_latex(
      sequence.terms[
        0
      ]
    )
  ]

  for map_presentation, term in zip(
    sequence.maps,
    sequence.terms[
      1:
    ],
  ):
    pieces.append(
      (
        r"\xrightarrow{"
        + _render_map_symbol_latex(
          map_presentation.source_map
        )
        + "} "
        + render_toda_target_latex(
          term
        )
      )
    )

  return " ".join(
    pieces
  )


def _role_label(
  role: TodaProofDependencyRole,
) -> str:
  if not isinstance(
    role,
    TodaProofDependencyRole,
  ):
    raise TypeError(
      "role must be a "
      "TodaProofDependencyRole"
    )

  return _ROLE_LABELS[
    role
  ]


def _render_source_markdown(
  presentation: TodaEndToEndCandidatePresentation,
) -> tuple[
  str,
  ...,
]:
  goal_source = (
    presentation
    .source
    .goal_source
  )

  if goal_source is None:
    return (
      "- Discovery source: direct repository result",
    )

  repository_source = (
    goal_source.repository_source
  )

  lines = [
    (
      "- Phase: "
      + (
        repository_source.phase
        if repository_source.phase
        is not None
        else "unknown"
      )
    ),
    (
      "- Theorem: "
      + (
        repository_source.theorem
        if repository_source.theorem
        is not None
        else "unknown"
      )
    ),
    (
      "- Branch: `"
      + goal_source.branch_name
      + "`"
    ),
  ]

  return tuple(
    lines
  )


def _render_exactness_markdown(
  presentation: TodaEndToEndCandidatePresentation,
) -> tuple[
  str,
  ...,
]:
  if presentation.exactness is None:
    return (
      "No EHP exactness presentation is attached.",
    )

  lines: list[str] = []

  for index, use in enumerate(
    presentation.exactness.uses,
    start=1,
  ):
    window = use.window

    window_latex = (
      render_toda_target_latex(
        window.source_term
      )
      + r" \xrightarrow{"
      + _render_map_symbol_latex(
        window.first_map.source_map
      )
      + "} "
      + render_toda_target_latex(
        window.middle_term
      )
      + r" \xrightarrow{"
      + _render_map_symbol_latex(
        window.second_map.source_map
      )
      + "} "
      + render_toda_target_latex(
        window.target_term
      )
    )

    lines.append(
      (
        str(index)
        + ". $"
        + window_latex
        + "$"
        + " — direct consumers: "
        + str(
          len(
            use.consumer_steps
          )
        )
      )
    )

  return tuple(
    lines
  )


def _render_proof_flow_markdown(
  presentation: TodaEndToEndCandidatePresentation,
) -> tuple[
  str,
  ...,
]:
  lines: list[str] = []

  for index, node in enumerate(
    presentation.proof_flow.nodes,
    start=1,
  ):
    conclusion_type = (
      type(
        node.step.conclusion
      ).__name__
    )

    shared_suffix = ""

    if node.is_shared_dependency:
      shared_suffix = (
        " — shared dependency, used "
        + str(
          node.incoming_use_count
        )
        + " times"
      )

    lines.append(
      (
        str(index)
        + ". **"
        + _role_label(
          node.step.role
        )
        + "** — `"
        + conclusion_type
        + "`"
        + shared_suffix
      )
    )

  return tuple(
    lines
  )


def render_toda_end_to_end_markdown(
  presentation: TodaEndToEndCandidatePresentation,
) -> str:
  if not isinstance(
    presentation,
    TodaEndToEndCandidatePresentation,
  ):
    raise TypeError(
      "presentation must be a "
      "TodaEndToEndCandidatePresentation"
    )

  target_latex = (
    render_toda_target_latex(
      presentation.group.target
    )
  )

  lines = [
    (
      "# $"
      + target_latex
      + "$"
    ),
    "",
    "## Result",
    "",
    r"\[",
    render_toda_group_result_latex(
      presentation.group
    ),
    r"\]",
    "",
    "## Source",
    "",
    *_render_source_markdown(
      presentation
    ),
  ]

  if presentation.ehp is not None:
    lines.extend(
      (
        "",
        "## EHP sequence",
        "",
        r"\[",
        render_toda_ehp_sequence_latex(
          presentation.ehp
        ),
        r"\]",
      )
    )

  lines.extend(
    (
      "",
      "## Exactness",
      "",
      *_render_exactness_markdown(
        presentation
      ),
      "",
      "## Proof flow",
      "",
      *_render_proof_flow_markdown(
        presentation
      ),
    )
  )

  return "\n".join(
    lines
  ) + "\n"
