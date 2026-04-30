#!/usr/bin/env python3
"""Milestone A — Polars Utf8 IO; grouping/statistics use the shared analysis core."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from election_analysis.config import DEFAULT_CSV_PATH, milestone_a_group_specs
from election_analysis.contract import normalize_for_compare
from election_analysis.polars_impl.io import load_csv_as_string_rows
from election_analysis.stdlib_impl.pipeline import analyze_table


def _json_default(o: object) -> object:
    if isinstance(o, float) and (math.isnan(o) or math.isinf(o)):
        return None
    raise TypeError(f"not JSON serializable: {type(o)}")


def main() -> int:
    p = argparse.ArgumentParser(description="Analyze CSV using polars read_csv + shared stats.")
    p.add_argument(
        "csv_path",
        nargs="?",
        default=str(DEFAULT_CSV_PATH),
        type=Path,
    )
    p.add_argument("--out", type=Path, default=None)
    args = p.parse_args()
    column_order, rows = load_csv_as_string_rows(args.csv_path)
    payload = analyze_table(rows=rows, column_order=column_order, group_specs=milestone_a_group_specs())
    normalized = normalize_for_compare(payload)
    text = json.dumps(normalized, sort_keys=True, ensure_ascii=False, default=_json_default)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
