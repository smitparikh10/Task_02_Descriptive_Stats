"""Column type inference shared contract (stdlib).

A column is *numeric* iff every non-empty cell parses to a finite float.
Otherwise it is *categorical* (string, empty → null).

Milestone B: replace rule table / heuristics without changing stats functions.
"""

from __future__ import annotations

from typing import Literal

from election_analysis.contract import parse_float_cell

InferredKind = Literal["numeric", "categorical"]


def infer_column_kind(raw_values: list[str | None]) -> InferredKind:
    """Infer numeric vs categorical from raw string cells."""
    saw_value = False
    for raw in raw_values:
        if raw is None:
            continue
        if raw.strip() == "":
            continue
        saw_value = True
        if parse_float_cell(raw) is None:
            return "categorical"
    if not saw_value:
        return "categorical"
    return "numeric"


def coerce_column(raw_values: list[str | None], kind: InferredKind) -> list[float | None] | list[str | None]:
    if kind == "numeric":
        out: list[float | None] = []
        for raw in raw_values:
            if raw is None or raw.strip() == "":
                out.append(None)
            else:
                v = parse_float_cell(raw)
                out.append(v)  # guaranteed non-None by infer_column_kind
        return out
    out_s: list[str | None] = []
    for raw in raw_values:
        if raw is None or raw.strip() == "":
            out_s.append(None)
        else:
            out_s.append(raw.strip())
    return out_s
