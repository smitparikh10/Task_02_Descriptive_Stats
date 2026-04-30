"""CSV loading: raw string table (stdlib csv)."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterator, Sequence


def load_csv_rows(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    """Return (column_names_in_order, list of row dicts with string values)."""
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            return [], []
        fieldnames = list(reader.fieldnames)
        rows: list[dict[str, str]] = []
        for row in reader:
            rows.append({k: row.get(k, "") for k in fieldnames})
        return fieldnames, rows
