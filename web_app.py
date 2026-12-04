from flask import (
  Flask,
  render_template,
  request,
)

from web_generator_exploration import (
  WebGeneratorExplorationView,
  build_standard_web_generator_exploration_view,
)
from phase165_r52_r4_flask_bridge import (
  build_group_proof_progress_view,
)
from phase165_r54_explicit_web_goal import build_explicit_free_cyclic_eta_web_view

from web_group_proof import (
  WebGroupProofView,
  build_standard_web_group_proof_view,
)
from web_group_navigation import completed_group_grid, prior_group_link_rows
from web_statement_proof import register_statement_routes
from web_group_query import (
  WebGroupQueryView,
  build_standard_web_group_query_view,
)
from web_operation_query import (
  WebOperationQueryView,
  build_standard_web_operation_query_view,
)
from web_operation_query_proof import (
  WebOperationQueryProofView,
  build_standard_web_operation_query_proof_view,
)


def _parse_integer_form_value(
  value: str | None,
  field_name: str,
) -> int:
  if value is None or not value.strip():
    raise ValueError(
      f"{field_name} is required"
    )

  try:
    return int(
      value
    )
  except ValueError as error:
    raise ValueError(
      f"{field_name} must be an integer"
    ) from error


def create_app(
) -> Flask:
  app = Flask(
    __name__,
  )

  @app.route(
    "/",
    methods=(
      "GET",
      "POST",
    ),
  )
  def index(
  ) -> str:
    form_kind = request.form.get(
      "form_kind",
      "group",
    )

    n_value = request.form.get(
      "n",
      "",
    )
    k_value = request.form.get(
      "k",
      "",
    )
    operation_query_value = (
      request.form.get(
        "operation_query",
        "",
      )
    )
    proof_depth_value = request.form.get(
      "proof_depth",
      "1",
    )
    group_proof_depth_value = request.form.get(
      "group_proof_depth",
      "2",
    )
    group_proof_mode_value = request.form.get(
      "group_proof_mode",
      "narrative",
    )
    generator_input_value = request.form.get(
      "generator_input",
      "",
    )
    generator_proof_depth_value = request.form.get(
      "generator_proof_depth",
      "1",
    )
    exploration_generator_input_value = request.form.get(
      "exploration_generator_input",
      "",
    )
    proof_scope_generator_input_value = request.form.get(
      "proof_scope_generator_input",
      "",
    )
    applicability_generator_input_value = request.form.get(
      "applicability_generator_input",
      "",
    )
    execution_generator_input_value = request.form.get(
      "execution_generator_input",
      "",
    )

    view: WebGroupQueryView | None = None
    group_proof_view: (
      WebGroupProofView
      | None
    ) = None
    operation_query_view: (
      WebOperationQueryView
      | None
    ) = None
    operation_query_proof_view: (
      WebOperationQueryProofView
      | None
    ) = None
    generator_exploration_view: (
      WebGeneratorExplorationView
      | None
    ) = None
    error_message: str | None = None

    if request.method == "GET" and ("n" in request.args or "k" in request.args):
      n_value = request.args.get("n", "")
      k_value = request.args.get("k", "")
      try:
        if len(request.args.getlist("n")) != 1 or len(request.args.getlist("k")) != 1:
          raise ValueError("Catalog navigation requires exactly one n and one k.")
        n = _parse_integer_form_value(n_value, "n")
        k = _parse_integer_form_value(k_value, "k")
        group_proof_view = build_standard_web_group_proof_view(
          n=n, k=k, require_catalog_match=True,
        )
        if group_proof_view.partial_result:
          error_message = "The current search did not complete; the catalog records an earlier measurement."
      except (TypeError, ValueError) as error:
        error_message = str(error)

    if request.method == "POST":
      try:
        if form_kind == "explicit_group_proof":
          n = _parse_integer_form_value(n_value, "n")
          k = _parse_integer_form_value(k_value, "k")
          group_proof_depth = _parse_integer_form_value(group_proof_depth_value, "group_proof_depth")
          if group_proof_depth not in (0, 1, 2):
            raise ValueError("group_proof_depth must be 0, 1, or 2")
          group_proof_view = build_explicit_free_cyclic_eta_web_view(
            n=n,
            k=k,
            generator=request.form.get("goal_generator", ""),
            max_depth=group_proof_depth,
            mode=group_proof_mode_value,
          )
        elif form_kind == "group_proof":
          n = _parse_integer_form_value(
            n_value,
            "n",
          )
          k = _parse_integer_form_value(
            k_value,
            "k",
          )
          group_proof_depth = (
            _parse_integer_form_value(
              group_proof_depth_value,
              "group_proof_depth",
            )
          )

          if group_proof_depth not in (
            0,
            1,
            2,
          ):
            raise ValueError(
              "group_proof_depth must be 0, 1, or 2"
            )

          group_proof_view = build_group_proof_progress_view(
            n=n,
            k=k,
            max_depth=group_proof_depth,
          )
        elif form_kind == "group_proof_progress":
          n = _parse_integer_form_value(n_value, "n")
          k = _parse_integer_form_value(k_value, "k")
          group_proof_view = build_group_proof_progress_view(
            n=n, k=k,
          )
        elif form_kind == "operation":
          operation_query_view = (
            build_standard_web_operation_query_view(
              operation_query_value
            )
          )
        elif form_kind == "operation_proof":
          fact_number = (
            _parse_integer_form_value(
              request.form.get(
                "fact_number"
              ),
              "fact_number",
            )
          )
          proof_depth = (
            _parse_integer_form_value(
              proof_depth_value,
              "proof_depth",
            )
          )

          if proof_depth not in (
            0,
            1,
            2,
          ):
            raise ValueError(
              "proof_depth must be 0, 1, or 2"
            )

          operation_query_proof_view = (
            build_standard_web_operation_query_proof_view(
              operation_query_value,
              fact_number,
              max_depth=proof_depth,
            )
          )
        elif form_kind == "generator_proof":
          raise ValueError('Legacy generator workflow is disabled; use the unified group proof search')
        elif form_kind == "generator_execution":
          raise ValueError('Legacy generator workflow is disabled; use the unified group proof search')
        elif form_kind == "generator_exploration":
          generator_exploration_view = (
            build_standard_web_generator_exploration_view(
              exploration_generator_input_value
            )
          )
        elif form_kind == "generator_proof_scope":
          raise ValueError('Legacy generator workflow is disabled; use the unified group proof search')
        elif form_kind == "generator_applicability":
          raise ValueError('Legacy generator workflow is disabled; use the unified group proof search')
        else:
          n = _parse_integer_form_value(
            n_value,
            "n",
          )
          k = _parse_integer_form_value(
            k_value,
            "k",
          )

          view = (
            build_standard_web_group_query_view(
              n=n,
              k=k,
            )
          )
          if n >= 2 and k >= 0:
            group_proof_view = build_group_proof_progress_view(
              n=n, k=k,
            )
      except (
        TypeError,
        ValueError,
      ) as error:
        error_message = str(
          error
        )

    catalog_columns, catalog_rows = completed_group_grid()
    return render_template(
      "index.html",
      catalog_columns=catalog_columns,
      catalog_rows=catalog_rows,
      prior_group_link_rows=prior_group_link_rows(group_proof_view),
      n_value=n_value,
      k_value=k_value,
      operation_query_value=(
        operation_query_value
      ),
      proof_depth_value=(
        proof_depth_value
      ),
      group_proof_depth_value=(
        group_proof_depth_value
      ),
      group_proof_mode_value=(
        group_proof_mode_value
      ),
      generator_input_value=(
        generator_input_value
      ),
      generator_proof_depth_value=(
        generator_proof_depth_value
      ),
      exploration_generator_input_value=(
        exploration_generator_input_value
      ),
      proof_scope_generator_input_value=(
        proof_scope_generator_input_value
      ),
      applicability_generator_input_value=(
        applicability_generator_input_value
      ),
      execution_generator_input_value=(
        execution_generator_input_value
      ),
      view=view,
      group_proof_view=(
        group_proof_view
      ),
      operation_query_view=(
        operation_query_view
      ),
      operation_query_proof_view=(
        operation_query_proof_view
      ),
      generator_proof_view=(
        None
      ),
      generator_execution_view=(
        None
      ),
      generator_exploration_view=(
        generator_exploration_view
      ),
      generator_proof_scope_view=(
        None
      ),
      generator_applicability_view=(
        None
      ),
      error_message=error_message,
    )

  register_statement_routes(app)
  return app
