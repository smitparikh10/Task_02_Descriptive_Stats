"""Output contract and canonical serialization (stdlib only).

Milestone B: CLI and schema discovery plug in here without changing stat math.
"""

from __future__ import annotations

import json
import math
from typing import Any, Mapping, Sequence


NUMERIC_STAT_KEYS = ("count", "mean", "min", "max", "std", "median")
CATEGORICAL_STAT_KEYS = ("count", "unique_count", "mode", "mode_frequency", "top_5")
INFERRED_TYPES = ("numeric", "categorical")


def parse_float_cell(raw: str | None) -> float | None:
    """Parse a CSV cell to float; empty or invalid → None (missing / non-numeric)."""
    if raw is None:
        return None
    s = raw.strip()
    if s == "":
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    if not math.isfinite(v):
        return None
    return v


def _normalize_scalar(x: Any) -> Any:
    if isinstance(x, float):
        if math.isnan(x):
            return None
        if x == int(x) and abs(x) < 2**53:
            return int(x) if x == int(x) else x
        return round(x, 12)
    if x is True or x is False:
        return x
    return x


def normalize_for_compare(obj: Any) -> Any:
    """Recursively normalize floats/NaN for deterministic equality checks."""
    if obj is None:
        return None
    if isinstance(obj, float):
        return _normalize_scalar(obj)
    if isinstance(obj, dict):
        return {k: normalize_for_compare(obj[k]) for k in sorted(obj)}
    if isinstance(obj, (list, tuple)):
        return [normalize_for_compare(v) for v in obj]
    return obj


def dumps_canonical(payload: Mapping[str, Any]) -> str:
    """JSON with sorted keys at every object level; NaN → null."""
    return json.dumps(normalize_for_compare(dict(payload)), sort_keys=True, ensure_ascii=False)


def load_canonical_json(s: str) -> Any:
    return json.loads(s)
