"""Relative paths and dataset names for the standalone risk displacement project."""

from __future__ import annotations

from pathlib import Path


RISK_PROJECT_DIR = Path(__file__).resolve().parent
HYPATIA_ROOT = RISK_PROJECT_DIR.parent

SATGENPY_DIR = HYPATIA_ROOT / "satgenpy"
PAPER_NETWORK_STATE_DIR = HYPATIA_ROOT / "paper" / "satellite_networks_state"
PAPER_INPUT_DATA_DIR = PAPER_NETWORK_STATE_DIR / "input_data"

PROJECT_DATA_DIR = RISK_PROJECT_DIR / "data"
PROJECT_OUTPUTS_DIR = RISK_PROJECT_DIR / "outputs"
PROJECT_NETWORK_STATE_DIR = RISK_PROJECT_DIR / "satellite_networks_state"
PROJECT_NETWORK_STATE_GEN_DIR = PROJECT_NETWORK_STATE_DIR / "gen_data"
PROJECT_ANALYSIS_DIR = PROJECT_OUTPUTS_DIR / "natural_earth_network_generation"

NATURAL_EARTH_DIR = HYPATIA_ROOT / "ne_10m_populated_places_simple"
NATURAL_EARTH_SHAPEFILE = NATURAL_EARTH_DIR / "ne_10m_populated_places_simple.shp"
CITY_SET_NAME = "natural_earth_top100"
CITY_POPULATION_CSV = PROJECT_DATA_DIR / "top_100_city_population.csv"
DEFAULT_GROUND_STATIONS_FILE = PROJECT_DATA_DIR / "ground_stations_top_100_natural_earth.txt"
HYPATIA_GROUND_STATIONS_BASIC_FILE = PROJECT_DATA_DIR / "ground_stations_top_100_natural_earth.basic.txt"

STARLINK_NATURAL_EARTH_DATA_NAME = "starlink_natural_earth_top100"
KUIPER_NATURAL_EARTH_DATA_NAME = "kuiper_630_natural_earth_top100"
NATURAL_EARTH_DATA_NAMES = {
    "starlink": STARLINK_NATURAL_EARTH_DATA_NAME,
    "kuiper": KUIPER_NATURAL_EARTH_DATA_NAME,
}

DEFAULT_SATELLITE_DATA_NAME = KUIPER_NATURAL_EARTH_DATA_NAME
DEFAULT_DYNAMIC_STATE_UPDATE_INTERVAL_MS = 1000
DEFAULT_SIMULATION_END_TIME_SECONDS = 200
DEFAULT_NUM_THREADS = 4


def deletion_label(num_deletions: int) -> str:
    return f"delete_{num_deletions}"


def project_network_dir(data_name: str) -> Path:
    return PROJECT_NETWORK_STATE_GEN_DIR / data_name


def analysis_window_dir(data_name: str, interval_ms: int = 1000, duration_s: int = 200) -> Path:
    return PROJECT_ANALYSIS_DIR / data_name / f"{interval_ms}ms_for_{duration_s}s"


def graph_dir(data_name: str, num_deletions: int) -> Path:
    return project_network_dir(data_name) / "graph" / deletion_label(num_deletions)


def path_dir(data_name: str, num_deletions: int) -> Path:
    return project_network_dir(data_name) / "path" / deletion_label(num_deletions)


def paths_file(data_name: str, num_deletions: int) -> Path:
    return path_dir(data_name, num_deletions) / "all_paths.pkl"


def usage_ranking_dir(data_name: str, num_deletions: int, interval_ms: int = 1000, duration_s: int = 200) -> Path:
    return analysis_window_dir(data_name, interval_ms, duration_s) / "satellite_usage_ranking" / deletion_label(num_deletions)


def rtt_dir(data_name: str, num_deletions: int, interval_ms: int = 1000, duration_s: int = 200) -> Path:
    return analysis_window_dir(data_name, interval_ms, duration_s) / f"rtt_{deletion_label(num_deletions)}"


def dynamic_state_dir(data_name: str, interval_ms: int = 1000, duration_s: int = 200) -> Path:
    return project_network_dir(data_name) / f"dynamic_state_{interval_ms}ms_for_{duration_s}s"


def network_generation_manifest(data_name: str, interval_ms: int = 1000, duration_s: int = 200) -> Path:
    return analysis_window_dir(data_name, interval_ms, duration_s) / "network_generation_manifest.json"
