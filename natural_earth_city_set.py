"""Build Natural Earth top-100 city population inputs."""

from __future__ import annotations

import csv
import sys
from pathlib import Path
from statistics import median

from config import (
    CITY_POPULATION_CSV,
    DEFAULT_GROUND_STATIONS_FILE,
    HYPATIA_GROUND_STATIONS_BASIC_FILE,
    NATURAL_EARTH_SHAPEFILE,
)

POPULATION_SOURCE = "POP_MAX"
SOURCE_DATASET = "Natural Earth ne_10m_populated_places_simple"


def _load_geopandas():
    try:
        import geopandas as gpd
    except ModuleNotFoundError as exc:
        raise ModuleNotFoundError(
            "geopandas is required to read Natural Earth shapefiles. "
            "Install it in the active environment, for example: "
            "conda install -n risk-displacement -c conda-forge geopandas"
        ) from exc
    return gpd


def _required_sidecars(shapefile: Path) -> list[Path]:
    stem = shapefile.with_suffix("")
    return [stem.with_suffix(ext) for ext in [".shp", ".dbf", ".shx", ".prj", ".cpg"]]


def validate_shapefile_bundle(shapefile: Path = NATURAL_EARTH_SHAPEFILE) -> None:
    missing = [path for path in _required_sidecars(shapefile) if not path.exists()]
    if missing:
        missing_list = "\n".join(str(path) for path in missing)
        raise FileNotFoundError(
            "Natural Earth shapefile bundle is incomplete. Keep .shp/.dbf/.shx/.prj/.cpg together.\n"
            f"Missing:\n{missing_list}"
        )


def sanitize_ground_station_name(name: object) -> str:
    return str(name).replace(",", " ").strip()


def build_city_rows(shapefile: Path = NATURAL_EARTH_SHAPEFILE, limit: int = 100) -> list[dict[str, object]]:
    validate_shapefile_bundle(shapefile)
    gpd = _load_geopandas()
    frame = gpd.read_file(shapefile)
    columns_by_upper = {column.upper(): column for column in frame.columns}

    required = {"ADM0NAME", "LATITUDE", "LONGITUDE", "POP_MAX"}
    missing = sorted(required - set(columns_by_upper))
    if missing:
        raise ValueError(f"Natural Earth file is missing required columns: {missing}")

    if "NAMEASCII" in columns_by_upper:
        city_col = columns_by_upper["NAMEASCII"]
    elif "NAME" in columns_by_upper:
        city_col = columns_by_upper["NAME"]
    else:
        raise ValueError("Natural Earth file must contain NAMEASCII or NAME")

    country_col = columns_by_upper["ADM0NAME"]
    latitude_col = columns_by_upper["LATITUDE"]
    longitude_col = columns_by_upper["LONGITUDE"]
    population_col = columns_by_upper["POP_MAX"]

    cleaned = frame.dropna(subset=[city_col, country_col, latitude_col, longitude_col, population_col]).copy()
    cleaned = cleaned[cleaned[population_col] > 0].sort_values(population_col, ascending=False).head(limit)

    rows: list[dict[str, object]] = []
    for gid, (_, row) in enumerate(cleaned.iterrows()):
        rows.append(
            {
                "ground_station_id": gid,
                "city": sanitize_ground_station_name(row[city_col]),
                "country": str(row[country_col]),
                "latitude": float(row[latitude_col]),
                "longitude": float(row[longitude_col]),
                "population": int(row[population_col]),
                "population_source": POPULATION_SOURCE,
                "source_dataset": SOURCE_DATASET,
            }
        )

    if len(rows) != limit:
        raise ValueError(f"Expected {limit} valid populated places, got {len(rows)}")
    return rows


def write_city_files(
    rows: list[dict[str, object]],
    population_csv: Path = CITY_POPULATION_CSV,
    ground_station_file: Path = DEFAULT_GROUND_STATIONS_FILE,
    hypatia_basic_file: Path = HYPATIA_GROUND_STATIONS_BASIC_FILE,
) -> None:
    population_csv.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "ground_station_id",
        "city",
        "country",
        "latitude",
        "longitude",
        "population",
        "population_source",
        "source_dataset",
    ]
    with open(population_csv, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    with open(ground_station_file, "w", newline="") as f:
        writer = csv.writer(f)
        for row in rows:
            writer.writerow([row["ground_station_id"], row["city"], row["latitude"], row["longitude"], row["population"]])

    with open(hypatia_basic_file, "w", newline="") as f:
        writer = csv.writer(f)
        for row in rows:
            writer.writerow([row["ground_station_id"], row["city"], row["latitude"], row["longitude"], 0])


def population_stats(rows: list[dict[str, object]]) -> dict[str, object]:
    populations = [float(row["population"]) for row in rows]
    return {
        "num_cities": len(rows),
        "min_population": min(populations),
        "max_population": max(populations),
        "median_population": median(populations),
    }


def ensure_natural_earth_city_set() -> tuple[list[dict[str, object]], dict[str, object]]:
    rows = build_city_rows()
    write_city_files(rows)
    return rows, population_stats(rows)


def main() -> None:
    try:
        rows, stats = ensure_natural_earth_city_set()
    except ModuleNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1)
    print(f"Wrote {CITY_POPULATION_CSV}")
    print(f"Wrote {DEFAULT_GROUND_STATIONS_FILE}")
    print(f"Wrote {HYPATIA_GROUND_STATIONS_BASIC_FILE}")
    print("Top 10 generated cities by population:")
    for row in rows[:10]:
        print(f"{row['ground_station_id']}: {row['city']}, {row['country']} ({row['population']})")
    print(f"Population stats: {stats}")


if __name__ == "__main__":
    main()
