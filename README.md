# Risk Displacement

Standalone LeoNet risk displacement project for Natural Earth top-100 city
ground stations.

This repository is intended to live inside a local Hypatia checkout as a sibling
of `project/`:

```text
hypatia/
  paper/
  project/
  risk_displacement/
  satgenpy/
```

It does not include the Hypatia `project/` folder or old generated outputs. It
copies the small amount of graph/path/RTT helper code needed to regenerate new
data under this repository.

The experiment does not implement ML, RL, GNNs, agents, or ns-3. It also does
not claim to model real Starlink or Kuiper user traffic.

## Setup

```bash
conda env create -f environment.yml
conda activate risk-displacement
```

The local Natural Earth shapefile bundle is expected at:

```text
../ne_10m_populated_places_simple/
```

Keep `.shp`, `.dbf`, `.shx`, `.prj`, and `.cpg` together.

## Generate Natural Earth City Inputs

```bash
python natural_earth_city_set.py
```

Outputs:

```text
data/top_100_city_population.csv
data/ground_stations_top_100_natural_earth.txt
data/ground_stations_top_100_natural_earth.basic.txt
```

The project ground-station file uses:

```text
id,city,latitude,longitude,population
```

The `.basic.txt` file uses elevation `0` in the fifth column for Hypatia
compatibility.

## Regenerate Network State

Smoke run, 2 seconds, one constellation:

```bash
python run_generate_natural_earth_networks.py --constellation starlink --smoke
```

Full run, 200 seconds, both Starlink and Kuiper:

```bash
python run_generate_natural_earth_networks.py \
  --constellation both \
  --simulation_end_time_seconds 200 \
  --dynamic_state_update_interval_ms 1000
```

Dataset names:

```text
starlink_natural_earth_top100
kuiper_630_natural_earth_top100
```

Generated data is written under:

```text
satellite_networks_state/gen_data/<dataset>/
outputs/natural_earth_network_generation/<dataset>/
```

These directories are ignored by git.

## Run First-Step Risk Displacement

Smoke run:

```bash
python run_risk_displacement_first_step.py \
  --constellation starlink \
  --simulation_end_time_seconds 2 \
  --num_seeds 1 \
  --num_pairs 10 \
  --reciprocal \
  --traffic_models random_permutation_equal population_weighted gravity_model regional_hotspot \
  --routing_policies shortest_path stress_aware_two_pass \
  --link_capacity 10
```

Normal run:

```bash
python run_risk_displacement_first_step.py \
  --constellation kuiper \
  --simulation_end_time_seconds 200 \
  --num_seeds 3 \
  --num_pairs 50 \
  --reciprocal \
  --traffic_models random_permutation_equal population_weighted gravity_model regional_hotspot \
  --routing_policies shortest_path stress_aware_two_pass k_shortest_load_balancing \
  --link_capacity 10
```

Outputs:

```text
outputs/risk_displacement/flows_by_scenario.csv
outputs/risk_displacement/traffic_scenario_manifest.json
outputs/risk_displacement/per_policy_scenario_metrics.csv
outputs/risk_displacement/path_summary_by_policy.csv
outputs/risk_displacement/link_stress_by_policy.csv
outputs/risk_displacement/first_step_manifest.json
```

## Model Scope

Traffic scenarios:

- `random_permutation_equal`
- `population_weighted`
- `gravity_model`
- `regional_hotspot`

Routing policies:

- `shortest_path`
- `stress_aware_two_pass`
- `k_shortest_load_balancing`

`population_weighted` uses real `POP_MAX` values from Natural Earth.
`gravity_model` uses `pop_src * pop_dst / distance_km(src,dst)^beta`.

`demand_weight` is a synthetic offered-load proxy, not Mbps. `link_capacity` is
a controlled experiment parameter used to normalize link stress.
