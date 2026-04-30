"""End-to-end analysis: dataset summary, column stats, grouped stats."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Sequence

from election_analysis.stdlib_impl.csv_loader import load_csv_rows
from election_analysis.stdlib_impl.grouping import groupby_engine
from election_analysis.stdlib_impl.inference import coerce_column, infer_column_kind
from election_analysis.stdlib_impl.stats import column_level_stats, dataset_summary


def analyze_table(
    *,
    rows: list[dict[str, str]],
    column_order: Sequence[str],
    group_specs: Sequence[tuple[str, ...]],
) -> dict[str, Any]:
    """Run dataset-level, column-level, and configured group analyses."""
    row_count = len(rows)
    inferred: dict[str, str] = {}
    missing_pc: dict[str, int] = {}
    col_payload: dict[str, Any] = {}

    cols_list = list(column_order)
    for col in cols_list:
        raw = [r.get(col) for r in rows]
        kind = infer_column_kind(raw)
        inferred[col] = kind
        missing_pc[col] = sum(1 for x in raw if x is None or x.strip() == "")
        coerced = coerce_column(raw, kind)
        col_payload[col] = column_level_stats(column=col, kind=kind, raw_values=raw, coerced=coerced)

    ds = dataset_summary(
        row_count=row_count,
        column_names=cols_list,
        missing_per_column=missing_pc,
        inferred_kind=inferred,
    )

    grouped: dict[str, Any] = {}
    for spec in group_specs:
        label = ",".join(spec)
        grouped[label] = groupby_engine(rows=rows, column_order=cols_list, group_columns=spec)

    return {
        "dataset": ds,
        "columns": col_payload,
        "groups": grouped,
    }


def analyze_csv_path(path: Path, group_specs: Sequence[tuple[str, ...]]) -> dict[str, Any]:
    column_order, rows = load_csv_rows(path)
    return analyze_table(rows=rows, column_order=column_order, group_specs=group_specs)
