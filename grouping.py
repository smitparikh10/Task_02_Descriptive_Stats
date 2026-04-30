"""Groupby engine: applies the same column stats as global column summaries."""

from __future__ import annotations

from typing import Any, Sequence

from election_analysis.stdlib_impl.inference import InferredKind, coerce_column, infer_column_kind
from election_analysis.stdlib_impl.stats import column_level_stats


def _serialize_group_key(parts: tuple[str | None, ...]) -> str:
    import json

    return json.dumps(list(parts), ensure_ascii=False, separators=(",", ":"))


def groupby_engine(
    *,
    rows: list[dict[str, str]],
    column_order: Sequence[str],
    group_columns: Sequence[str],
) -> dict[str, Any]:
    """Partition rows by tuple of group_columns; re-infer and stats per partition."""
    for gc in group_columns:
        if gc not in column_order:
            raise KeyError(f"group column not in schema: {gc}")

    buckets: dict[str, list[dict[str, str]]] = {}
    for row in rows:
        key_parts = tuple(row.get(gc, "") for gc in group_columns)
        k = _serialize_group_key(key_parts)
        buckets.setdefault(k, []).append(row)

    groups_out: dict[str, Any] = {}
    for key_str, subrows in sorted(buckets.items()):
        col_stats: dict[str, Any] = {}
        inferred: dict[str, InferredKind] = {}
        missing_pc: dict[str, int] = {}
        for col in column_order:
            raw = [r.get(col) for r in subrows]
            kind = infer_column_kind(raw)
            inferred[col] = kind
            coerced = coerce_column(raw, kind)
            missing_pc[col] = sum(1 for x in raw if x is None or x.strip() == "")
            col_stats[col] = column_level_stats(
                column=col,
                kind=kind,
                raw_values=raw,
                coerced=coerced,
            )
        groups_out[key_str] = {
            "row_count": len(subrows),
            "dataset": {
                "row_count": len(subrows),
                "column_count": len(column_order),
                "columns": list(column_order),
                "missing_per_column": missing_pc,
                "inferred_types": {c: inferred[c] for c in column_order},
            },
            "columns": col_stats,
        }
    return groups_out
