# Risk Displacement

Standalone first-step risk displacement experiment for LEO satellite resilience
analysis.

This repository is intended to live inside a local Hypatia checkout as a sibling
of `project/`:

```text
hypatia/
  paper/
  project/
  risk_displacement/
  satgenpy/
```

The repository does not include the Hypatia `project/` folder, generated graph
data, RTT outputs, or figures. It reads an existing representative graph
snapshot from the sibling Hypatia checkout by default, and writes new outputs
under `risk_displacement/outputs/`.

This experiment does not claim to model real Starlink or Kuiper user traffic. It
uses synthetic offered-load scenarios over the fixed Hypatia top-100 ground
station set.

## Setup

Create the local Python environment:

```bash
conda env create -f environment.yml
conda activate risk-displacement
```

The default paths assume the repository is located at:

```text
/home/leo/hypatia/risk_displacement
```

For another machine, keep the same sibling layout under a Hypatia checkout.

## Inputs

Default ground stations:

```text
../paper/satellite_networks_state/input_data/ground_stations_cities_sorted_by_estimated_2025_pop_top_100.basic.txt
```

Default graph snapshot:

```text
../project/satellite_networks/gen_data/kuiper_590_isls_plus_grid_ground_stations_top_100_algorithm_free_one_only_over_isls/graph/delete_0/graph_at_0.pkl
```

If the default graph is not available, pass `--graph_path` explicitly.

## Run

Smoke-style run:

```bash
python run_risk_displacement_first_step.py \
  --num_seeds 1 \
  --num_pairs 10 \
  --reciprocal \
  --routing_policies shortest_path stress_aware_two_pass \
  --link_capacity 10
```

Normal first-step run:

```bash
python run_risk_displacement_first_step.py \
  --traffic_models random_permutation_equal population_weighted gravity_model regional_hotspot \
  --num_seeds 3 \
  --num_pairs 50 \
  --reciprocal \
  --routing_policies shortest_path stress_aware_two_pass k_shortest_load_balancing \
  --link_capacity 10.0 \
  --alpha 2.0 \
  --beta 0.5 \
  --k_paths 3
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

`demand_weight` is a synthetic offered-load proxy, not Mbps. `link_capacity` is
a controlled experiment parameter used to normalize link stress.
