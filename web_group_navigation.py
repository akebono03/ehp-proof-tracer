"""Web navigation layout only: no mathematical search or inference."""
from __future__ import annotations

from web_completed_group_catalog import completed_groups


def completed_group_grid():
    """Return stem rows and sphere columns from the measured catalog only."""
    entries = completed_groups()
    by_coordinate = {(entry.n, entry.k): entry for entry in entries}
    columns = tuple(range(min(e.n for e in entries), max(e.n for e in entries) + 1))
    stems = tuple(range(min(e.k for e in entries), max(e.k for e in entries) + 1))
    rows = tuple((k, tuple(by_coordinate.get((n, k)) for n in columns)) for k in stems)
    return columns, rows


def prior_group_link_rows(view):
    """Attach already typed links to uniquely identifiable citation headings.

    Citation numbers locate display anchors only. Coordinates are exclusively
    from R3 metadata. Never extract a destination from prose or mathematics.
    Missing/ambiguous anchors fail closed, with no alteration of rendered lines.
    """
    if view is None or view.partial_result or view.mode == "trace" or not view.prior_group_links:
        return {}
    lines = view.rendered_lines
    starts = [i for i, line in enumerate(lines)
              if line.kind == "heading" and line.prefix == "使用する結果"]
    if len(starts) != 1:
        return {}
    start = starts[0]
    ends = [i for i in range(start + 1, len(lines)) if lines[i].kind == "separator"]
    if not ends:
        return {}
    end = ends[0]
    by_row = {}
    for link in view.prior_group_links:
        marker = f"[R{link.citation_number}] "
        anchors = [i for i in range(start + 1, end)
                   if lines[i].kind == "text" and lines[i].segments
                   and lines[i].segments[0].kind == "strong"
                   and lines[i].segments[0].value.startswith(marker)]
        if len(anchors) != 1:
            continue
        by_row.setdefault(anchors[0], []).append(link)
    return {row: tuple(links) for row, links in by_row.items()}
