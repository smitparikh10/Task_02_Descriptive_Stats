"""Load CSV with pandas while preserving raw string semantics for inference."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd


def load_csv_as_string_rows(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    """Read entire file as strings (no automatic NA parsing for empty cells)."""
    df = pd.read_csv(path, dtype=str, keep_default_na=False, na_filter=False)
    column_order = list(df.columns)
    rows: list[dict[str, str]] = []
    for rec in df.to_dict(orient="records"):
        row: dict[str, str] = {}
        for c in column_order:
            v = rec.get(c, "")
            if v is None or (isinstance(v, float) and pd.isna(v)):
                row[c] = ""
            else:
                row[c] = str(v)
        rows.append(row)
    return column_order, rows
