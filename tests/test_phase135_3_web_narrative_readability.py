from pathlib import Path

from web_app import create_app


ROOT = Path(
  __file__
).resolve().parents[
  1
]


def _build_test_client():
  app = create_app()
  app.config.update(
    TESTING=True,
  )
  return app.test_client()


def test_phase135_3_inline_math_uses_inline_katex_mode():
  javascript = (
    ROOT
    / "static"
    / "web_math.js"
  ).read_text(
    encoding="utf-8"
  )

  assert (
    '"group-proof-rendered-inline-math"'
    in javascript
  )
  assert (
    "displayMode: displayMode"
    in javascript
  )
  assert (
    "!element.classList.contains"
    in javascript
  )


def test_phase135_3_group_proof_has_compact_reading_width():
  stylesheet = (
    ROOT
    / "static"
    / "web_style.css"
  ).read_text(
    encoding="utf-8"
  )

  # Both proof pages use the shared class; their element IDs remain distinct.
  for filename, element_id in (
    ("index.html", "group-proof-rendered-lines"),
    ("statement_query.html", "statement-proof-rendered-lines"),
  ):
    template = (ROOT / "templates" / filename).read_text(encoding="utf-8")
    anchor = f'id="{element_id}"'
    assert template.count(anchor) == 1
    opening = template.split(anchor, 1)[1].split(">", 1)[0]
    assert 'class="proof-rendered-lines"' in opening

  selector = ".proof-rendered-lines {"
  assert stylesheet.count(selector) == 1
  rule = stylesheet.split(selector, 1)[1].split("}", 1)[0]
  assert "max-width: 52rem;" in rule
  assert "margin-left: auto;" in rule
  assert "margin-right: auto;" in rule


def test_phase135_3_group_proof_reduces_display_math_vertical_spacing():
  stylesheet = (
    ROOT
    / "static"
    / "web_style.css"
  ).read_text(
    encoding="utf-8"
  )

  selector = ".proof-rendered-lines .katex-display {"
  assert stylesheet.count(selector) == 1
  rule = stylesheet.split(selector, 1)[1].split("}", 1)[0]
  assert "margin-top: 0.5rem;" in rule
  assert "margin-bottom: 0.5rem;" in rule


