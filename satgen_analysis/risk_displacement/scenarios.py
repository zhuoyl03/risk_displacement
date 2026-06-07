"""Ground-station loading and flow data structures for risk displacement runs."""

from __future__ import annotations

import csv
import warnings
from dataclasses import dataclass
from pathlib import Path
from statistics import median
from typing import Iterable


@dataclass(frozen=True)
class GroundStation:
    """Fixed ground-station metadata used by traffic scenarios."""

    gid: int
    name: str
    latitude: float
    longitude: float
    population: float | None = None
    region: str | None = None


@dataclass(frozen=True)
class Flow:
    """Offered-load flow between two fixed ground stations."""

    scenario_name: str
    traffic_model: str
    seed: int
    flow_id: str
    src_gs: int
    dst_gs: int
    src_city: str | None
    dst_city: str | None
    demand_weight: float


def load_ground_stations(path: Path) -> tuple[list[GroundStation], bool]:
    """Load project ground-station rows.

    Natural Earth rows use ``gid,city,latitude,longitude,population``. Older
    Hypatia basic rows use the fifth column as elevation, so they will fall back
    to uniform population unless a sixth population column is present.
    """

    if not path.exists():
        raise FileNotFoundError(f"Missing fixed top-100 ground station file: {path}")

    stations: list[GroundStation] = []
    population_available = False
    with open(path, newline="") as f:
        reader = csv.reader(f)
        for row in reader:
            if not row or len(row) < 4:
                continue
            try:
                gid = int(row[0])
                name = row[1] if row[1] else f"gs_{gid}"
                latitude = float(row[2])
                longitude = float(row[3])
            except ValueError as exc:
                raise ValueError(f"Invalid ground station row in {path}: {row}") from exc

            population = None
            population_index = 4 if "natural_earth" in path.name else 5
            if len(row) > population_index:
                try:
                    parsed_population = float(row[population_index])
                    if parsed_population > 0:
                        population = parsed_population
                        population_available = True
                except ValueError:
                    population = None

            stations.append(
                GroundStation(
                    gid=gid,
                    name=name,
                    latitude=latitude,
                    longitude=longitude,
                    population=population,
                    region=infer_region(latitude, longitude),
                )
            )

    if not stations:
        raise ValueError(f"No ground stations loaded from {path}")
    if not population_available:
        warnings.warn(
            "Population is unavailable in the current ground station file; "
            "using uniform population weights.",
            RuntimeWarning,
            stacklevel=2,
        )
    return stations, population_available


def ground_station_population_stats(stations: list[GroundStation]) -> dict[str, float | int | None]:
    populations = [float(station.population) for station in stations if station.population is not None and station.population > 0]
    if not populations:
        return {
            "num_cities": len(stations),
            "min_population": None,
            "max_population": None,
            "median_population": None,
        }
    return {
        "num_cities": len(stations),
        "min_population": min(populations),
        "max_population": max(populations),
        "median_population": median(populations),
    }


def infer_region(latitude: float, longitude: float) -> str:
    """Assign a coarse region from latitude/longitude."""

    if -170 <= longitude <= -30 and latitude >= 5:
        return "North America"
    if -30 <= longitude <= 60 and latitude >= 35:
        return "Europe"
    if 95 <= longitude <= 150 and latitude >= 10:
        return "East Asia"
    if 60 < longitude < 95 and latitude >= 5:
        return "South Asia"
    if -90 <= longitude <= -30 and latitude < 15:
        return "Latin America"
    if -20 <= longitude <= 55 and latitude < 35:
        return "Africa"
    if 110 <= longitude <= 180 and latitude < 0:
        return "Oceania"
    return "Other"


def population_or_uniform(station: GroundStation) -> float:
    """Return population when available, otherwise a uniform weight."""

    if station.population is None or station.population <= 0:
        return 1.0
    return station.population


def flows_to_rows(flows: Iterable[Flow]) -> list[dict[str, object]]:
    """Serialize flows for CSV output."""

    return [
        {
            "scenario_name": flow.scenario_name,
            "traffic_model": flow.traffic_model,
            "seed": flow.seed,
            "flow_id": flow.flow_id,
            "src_gs": flow.src_gs,
            "dst_gs": flow.dst_gs,
            "src_city": flow.src_city,
            "dst_city": flow.dst_city,
            "demand_weight": flow.demand_weight,
        }
        for flow in flows
    ]
