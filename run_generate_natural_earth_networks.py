"""Generate Natural Earth top-100 network state and derived analysis inputs."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from config import (
    CITY_POPULATION_CSV,
    CITY_SET_NAME,
    DEFAULT_DYNAMIC_STATE_UPDATE_INTERVAL_MS,
    DEFAULT_NUM_THREADS,
    DEFAULT_SIMULATION_END_TIME_SECONDS,
    HYPATIA_GROUND_STATIONS_BASIC_FILE,
    NATURAL_EARTH_DATA_NAMES,
    PAPER_NETWORK_STATE_DIR,
    PROJECT_ANALYSIS_DIR,
    PROJECT_NETWORK_STATE_GEN_DIR,
    SATGENPY_DIR,
    dynamic_state_dir,
    graph_dir,
    network_generation_manifest,
    path_dir,
    paths_file,
    project_network_dir,
    rtt_dir,
    usage_ranking_dir,
)
from natural_earth_city_set import ensure_natural_earth_city_set

sys.path.insert(0, str(SATGENPY_DIR))
sys.path.insert(0, str(PAPER_NETWORK_STATE_DIR))


CONSTELLATION_MODULES = {
    "starlink": "main_starlink_550",
    "kuiper": "main_kuiper_630",
}


def load_constellation_helper(constellation: str):
    module = __import__(CONSTELLATION_MODULES[constellation])
    return module.main_helper


def selected_constellations(name: str) -> list[str]:
    if name == "both":
        return ["starlink", "kuiper"]
    return [name]


def ensure_base_network_state(constellation: str, duration_s: int, interval_ms: int, num_threads: int) -> dict[str, object]:
    import satgen

    helper = load_constellation_helper(constellation)
    data_name = NATURAL_EARTH_DATA_NAMES[constellation]
    network_dir = project_network_dir(data_name)
    network_dir.mkdir(parents=True, exist_ok=True)

    satgen.extend_ground_stations(str(HYPATIA_GROUND_STATIONS_BASIC_FILE), str(network_dir / "ground_stations.txt"))
    satgen.generate_tles_from_scratch_manual(
        str(network_dir / "tles.txt"),
        helper.NICE_NAME,
        helper.NUM_ORBS,
        helper.NUM_SATS_PER_ORB,
        helper.PHASE_DIFF,
        helper.INCLINATION_DEGREE,
        helper.ECCENTRICITY,
        helper.ARG_OF_PERIGEE_DEGREE,
        helper.MEAN_MOTION_REV_PER_DAY,
    )
    satgen.generate_plus_grid_isls(
        str(network_dir / "isls.txt"),
        helper.NUM_ORBS,
        helper.NUM_SATS_PER_ORB,
        isl_shift=0,
        idx_offset=0,
    )
    satgen.generate_description(str(network_dir / "description.txt"), helper.MAX_GSL_LENGTH_M, helper.MAX_ISL_LENGTH_M)

    ground_stations = satgen.read_ground_stations_extended(str(network_dir / "ground_stations.txt"))
    satellite_count = helper.NUM_ORBS * helper.NUM_SATS_PER_ORB
    satgen.generate_simple_gsl_interfaces_info(
        str(network_dir / "gsl_interfaces_info.txt"),
        satellite_count,
        len(ground_stations),
        1,
        1,
        1,
        1,
    )
    satgen.help_dynamic_state(
        str(PROJECT_NETWORK_STATE_GEN_DIR),
        num_threads,
        data_name,
        interval_ms,
        duration_s,
        helper.MAX_GSL_LENGTH_M,
        helper.MAX_ISL_LENGTH_M,
        "algorithm_free_one_only_over_isls",
        True,
    )
    return {
        "data_name": data_name,
        "network_dir": network_dir,
        "satellite_count": satellite_count,
        "ground_station_count": len(ground_stations),
    }


def generate_graph_paths_rtt(
    data_name: str,
    network_dir: Path,
    satellite_count: int,
    ground_station_count: int,
    duration_s: int,
    interval_ms: int,
) -> dict[str, Path]:
    from satellite_networks.construct_graph import construct_graph
    from satellite_networks.gen_path import gen_path
    from satgen_analysis.analyze_rtt_with_graph import analyze_rtt_with_graph

    duration_ns = duration_s * 1_000_000_000
    interval_ns = interval_ms * 1_000_000
    graph_output_dir = graph_dir(data_name, 0)
    path_output_dir = path_dir(data_name, 0)
    usage_output_dir = usage_ranking_dir(data_name, 0, interval_ms, duration_s)

    construct_graph(
        str(graph_output_dir),
        str(usage_output_dir / "total_satellite_usage_ranking.txt"),
        str(network_dir),
        0,
        duration_ns,
        interval_ns,
    )
    gen_path(
        str(graph_output_dir),
        duration_ns,
        interval_ns,
        str(usage_output_dir),
        satellite_count,
        ground_station_count,
        str(network_dir),
        str(path_output_dir),
    )
    analyze_rtt_with_graph(
        duration_ns,
        interval_ns,
        str(network_dir),
        str(SATGENPY_DIR) + "/",
        str(PROJECT_ANALYSIS_DIR),
        "rtt_delete_0",
        str(paths_file(data_name, 0)),
        str(graph_output_dir),
        500,
    )
    return {
        "graph_dir": graph_output_dir,
        "paths_file": paths_file(data_name, 0),
        "usage_ranking_dir": usage_output_dir,
        "rtt_dir": rtt_dir(data_name, 0, interval_ms, duration_s),
    }


def verify_outputs(data_name: str, generated: dict[str, Path], duration_s: int, interval_ms: int) -> list[str]:
    warnings: list[str] = []
    expected = [
        dynamic_state_dir(data_name, interval_ms, duration_s),
        generated["graph_dir"] / "graph_at_0.pkl",
        generated["paths_file"],
        generated["usage_ranking_dir"] / "total_satellite_usage_ranking.txt",
        generated["rtt_dir"] / "data",
    ]
    for path in expected:
        if not path.exists():
            warnings.append(f"Missing expected output: {path}")
    return warnings


def write_manifest(
    data_name: str,
    constellation: str,
    city_stats: dict[str, object],
    generated: dict[str, Path],
    duration_s: int,
    interval_ms: int,
    warnings: list[str],
) -> None:
    manifest_path = network_generation_manifest(data_name, interval_ms, duration_s)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest = {
        "constellation": constellation,
        "data_name": data_name,
        "city_set_name": CITY_SET_NAME,
        "city_population_source": "Natural Earth ne_10m_populated_places_simple POP_MAX",
        "city_population_csv": str(CITY_POPULATION_CSV),
        "ground_station_file": str(HYPATIA_GROUND_STATIONS_BASIC_FILE),
        "population_available": True,
        "num_cities": city_stats["num_cities"],
        "min_population": city_stats["min_population"],
        "max_population": city_stats["max_population"],
        "median_population": city_stats["median_population"],
        "simulation_duration": duration_s,
        "dynamic_update_interval": interval_ms,
        "generated_fstate_path": str(dynamic_state_dir(data_name, interval_ms, duration_s)),
        "generated_paths_path": str(generated["paths_file"]),
        "generated_usage_ranking_path": str(generated["usage_ranking_dir"]),
        "generated_rtt_path": str(generated["rtt_dir"]),
        "warnings": warnings,
    }
    manifest_path.write_text(json.dumps(manifest, indent=2))


def run(constellation_arg: str, duration_s: int, interval_ms: int, num_threads: int) -> dict[str, object]:
    city_rows, city_stats = ensure_natural_earth_city_set()
    summaries = []
    warnings: list[str] = []
    for constellation in selected_constellations(constellation_arg):
        base = ensure_base_network_state(constellation, duration_s, interval_ms, num_threads)
        generated = generate_graph_paths_rtt(
            str(base["data_name"]),
            Path(base["network_dir"]),
            int(base["satellite_count"]),
            int(base["ground_station_count"]),
            duration_s,
            interval_ms,
        )
        output_warnings = verify_outputs(str(base["data_name"]), generated, duration_s, interval_ms)
        warnings.extend(output_warnings)
        write_manifest(str(base["data_name"]), constellation, city_stats, generated, duration_s, interval_ms, output_warnings)
        summaries.append(
            {
                "constellation": constellation,
                "data_name": base["data_name"],
                "network_dir": str(base["network_dir"]),
                "generated": {key: str(value) for key, value in generated.items()},
            }
        )

    summary = {"top_10_cities": city_rows[:10], "constellations": summaries, "warnings": warnings}
    print(json.dumps(summary, indent=2))
    return summary


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate Natural Earth top-100 Hypatia network state.")
    parser.add_argument("--constellation", choices=["starlink", "kuiper", "both"], default="both")
    parser.add_argument("--simulation_end_time_seconds", type=int, default=DEFAULT_SIMULATION_END_TIME_SECONDS)
    parser.add_argument("--dynamic_state_update_interval_ms", type=int, default=DEFAULT_DYNAMIC_STATE_UPDATE_INTERVAL_MS)
    parser.add_argument("--num_threads", type=int, default=DEFAULT_NUM_THREADS)
    parser.add_argument("--smoke", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> dict[str, object]:
    args = parse_args(argv)
    duration_s = 2 if args.smoke else args.simulation_end_time_seconds
    constellation = "starlink" if args.smoke and args.constellation == "both" else args.constellation
    try:
        return run(constellation, duration_s, args.dynamic_state_update_interval_ms, args.num_threads)
    except ModuleNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
