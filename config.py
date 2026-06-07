"""Relative paths for the standalone risk displacement experiment."""

from __future__ import annotations

from pathlib import Path


RISK_PROJECT_DIR = Path(__file__).resolve().parent
HYPATIA_ROOT = RISK_PROJECT_DIR.parent

PAPER_INPUT_DATA_DIR = HYPATIA_ROOT / "paper" / "satellite_networks_state" / "input_data"
HYPATIA_PROJECT_NETWORKS_DIR = HYPATIA_ROOT / "project" / "satellite_networks" / "gen_data"

PROJECT_OUTPUTS_DIR = RISK_PROJECT_DIR / "outputs"

STARLINK_DATA_NAME = "starlink_550_isls_plus_grid_ground_stations_top_100_algorithm_free_one_only_over_isls"
KUIPER_DATA_NAME = "kuiper_590_isls_plus_grid_ground_stations_top_100_algorithm_free_one_only_over_isls"

DEFAULT_SATELLITE_DATA_NAME = KUIPER_DATA_NAME
DEFAULT_GROUND_STATIONS_FILE = (
    PAPER_INPUT_DATA_DIR / "ground_stations_cities_sorted_by_estimated_2025_pop_top_100.basic.txt"
)


def deletion_label(num_deletions: int) -> str:
    return f"delete_{num_deletions}"


def graph_dir(data_name: str, num_deletions: int) -> Path:
    return HYPATIA_PROJECT_NETWORKS_DIR / data_name / "graph" / deletion_label(num_deletions)
