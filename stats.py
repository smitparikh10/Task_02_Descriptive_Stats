"""Statistical primitives reused by dataset, column, and group summaries."""

from __future__ import annotations

import math
from typing import Any


def numeric_stats(values: list[float | None]) -> dict[str, Any]:
    """count, mean, min, max, std (ddof=1), median over non-null values."""
    xs = [v for v in values if v is not None]
    n = len(xs)
    if n == 0:
        return {
            "count": 0,
            "mean": None,
            "min": None,
            "max": None,
            "std": None,
            "median": None,
        }
    srt = sorted(xs)
    mean_val = sum(xs) / n
    med = _median_sorted(srt)
    # Match pandas/polars default sample std (ddof=1): undefined for a single value.
    if n <= 1:
        std_val = float("nan") if n == 1 else None
    else:
        var = sum((x - mean_val) ** 2 for x in xs) / (n - 1)
        std_val = math.sqrt(var)
    return {
        "count": n,
        "mean": mean_val,
        "min": srt[0],
        "max": srt[-1],
        "std": std_val,
        "median": med,
    }


def _median_sorted(srt: list[float]) -> float:
    n = len(srt)
    mid = n // 2
    if n % 2 == 1:
        return srt[mid]
    return (srt[mid - 1] + srt[mid]) / 2


def categorical_stats(values: list[str | None]) -> dict[str, Any]:
    """count, unique_count, mode + frequency, top 5 by frequency (deterministic ties)."""
    present = [v for v in values if v is not None]
    n = len(present)
    if n == 0:
        return {
            "count": 0,
            "unique_count": 0,
            "mode": None,
            "mode_frequency": 0,
            "top_5": [],
        }
    freq: dict[str, int] = {}
    for v in present:
        freq[v] = freq.get(v, 0) + 1
    unique_count = len(freq)
    mode_val = _mode_from_freq(freq)
    mode_frequency = freq[mode_val] if mode_val is not None else 0
    top_5 = _top_k_freq(freq, k=5)
    return {
        "count": n,
        "unique_count": unique_count,
        "mode": mode_val,
        "mode_frequency": mode_frequency,
        "top_5": top_5,
    }


def _mode_from_freq(freq: dict[str, int]) -> str | None:
    if not freq:
        return None
    best_c = max(freq.values())

    def key_fn(item: tuple[str, int]) -> tuple[int, str]:
        val, c = item
        return (-c, val)

    return min(((v, c) for v, c in freq.items() if c == best_c), key=key_fn)[0]


def _top_k_freq(freq: dict[str, int], k: int) -> list[dict[str, Any]]:
    items = sorted(freq.items(), key=lambda it: (-it[1], it[0]))
    return [{"value": v, "count": c} for v, c in items[:k]]


def dataset_summary(
    *,
    row_count: int,
    column_names: list[str],
    missing_per_column: dict[str, int],
    inferred_kind: dict[str, str],
) -> dict[str, Any]:
    return {
        "row_count": row_count,
        "column_count": len(column_names),
        "columns": column_names,
        "missing_per_column": {c: missing_per_column[c] for c in column_names},
        "inferred_types": {c: inferred_kind[c] for c in column_names},
    }


def column_level_stats(
    *,
    column: str,
    kind: str,
    raw_values: list[str | None],
    coerced: list[float | None] | list[str | None],
) -> dict[str, Any]:
    out: dict[str, Any] = {"name": column, "inferred_type": kind}
    if kind == "numeric":
        assert isinstance(coerced, list)
        out.update(numeric_stats(coerced))  # type: ignore[arg-type]
    else:
        assert isinstance(coerced, list)
        out.update(categorical_stats(coerced))  # type: ignore[arg-type]
    out["missing_count"] = sum(1 for r in raw_values if r is None or r.strip() == "")
    return out
