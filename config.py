"""Milestone A defaults; Milestone B replaces with CLI / registry-driven config."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _default_csv_path() -> Path:
    env = os.environ.get("ELECTION_ADS_CSV")
    if env:
        return Path(env).expanduser()
    here = Path(__file__).resolve().parents[1]
    candidate = here / "data" / "sample_election_ads.csv"
    return candidate


DEFAULT_CSV_PATH = _default_csv_path()


def milestone_a_group_specs() -> tuple[tuple[str, ...], ...]:
    return (("page_id",), ("page_id", "ad_id"))


@dataclass(frozen=True)
class AnalysisConfig:
    """Milestone B hook: swap csv_path and group_specs from CLI or a dataset registry."""

    csv_path: Path
    group_specs: tuple[tuple[str, ...], ...] = milestone_a_group_specs()

    @staticmethod
    def milestone_a_default() -> "AnalysisConfig":
        return AnalysisConfig(csv_path=DEFAULT_CSV_PATH, group_specs=milestone_a_group_specs())
