#!/usr/bin/env python3
"""Run stdlib, pandas, and polars pipelines and assert byte-identical canonical JSON."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # Task_02_Descriptive_Stats


def _run(script: str, csv_path: Path, out: Path) -> None:
    subprocess.run(
        [sys.executable, str(ROOT / "scripts" / script), str(csv_path), "--out", str(out)],
        check=True,
        cwd=str(ROOT),
        env={**__import__("os").environ, "PYTHONPATH": str(ROOT)},
    )


def main() -> int:
    csv_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/Users/smit/Downloads/2024_facebook_political_ads.csv")
    if not csv_path.is_file():
        print(f"missing csv: {csv_path}", file=sys.stderr)
        return 2
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        pure = td_path / "pure.json"
        pd = td_path / "pandas.json"
        pl = td_path / "polars.json"
        _run("analyze_pure.py", csv_path, pure)
        _run("analyze_pandas.py", csv_path, pd)
        _run("analyze_polars.py", csv_path, pl)
        a, b, c = pure.read_bytes(), pd.read_bytes(), pl.read_bytes()
        if a != b or a != c:
            print("Mismatch between engines.", file=sys.stderr)
            jp = json.loads(a.decode())
            jpd = json.loads(b.decode())
            assert jp.keys() == jpd.keys()
            print("Keys match; payload differs — inspect files in", td_path, file=sys.stderr)
            return 1
        print("OK: identical canonical JSON", len(a), "bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
