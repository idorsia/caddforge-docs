# FEP Plugin

Package: `caddforge-fep`

!!! info "Public source snapshot"
    This page describes the untagged public sources, copied from baseline `0.6.0`.
    New public versions and tags are pending; see the [version matrix](version-matrix.md).

The FEP plugin provides OpenFE-based absolute and relative free-energy workflows.

Install optional GUI support with:

```bash
python -m pip install "caddforge-fep[gui]"
```

## Requirements and example status

The [example library](../examples/index.md) provides downloadable configuration
templates for every workflow on this page, plus a shared Python runner. File paths
refer to inputs you must prepare; these are not bundled research datasets. Schema
validation does not establish scientific validity or engine availability. See the
[version matrix](version-matrix.md) for release tags and publication status.

## `openfe-abfe`

Prepares and optionally runs OpenFE absolute binding free energy calculations.

CLI:

```bash
caddforge run fep openfe-abfe --config abfe.yaml
```

YAML:

```yaml
ligand_sdf: data/ligand_neutral.sdf
protein_pdb: data/protein_fixed.pdb
ligand_index: 0
fix_protein_pdb: false
partial_charge_method: am1bcc
off_toolkit_backend: ambertools
host_min_distance_nm: 0.5
host_max_distance_nm: 1.5
protocol_repeats: 3
settings_overrides:
  complex_simulation_settings.production_length: 5 nanosecond
  engine_settings.compute_platform: CUDA
run_quickrun: true
quickrun_extra_args: []
```

Python:

```python
from caddforge.core.execution import load_result_for_job, submit_workflow
from caddforge.plugins import get_tool

spec = get_tool("fep", "openfe-abfe")
cfg = spec.config_cls(
    ligand_sdf="data/ligand_neutral.sdf",
    protein_pdb="data/protein_fixed.pdb",
    ligand_index=0,
    run_quickrun=True,
    backend="local",
)
workflow = spec.workflow_cls(cfg)
job = submit_workflow(
    workflow, cfg, backend_name=cfg.backend,
    input_ports=tuple(getattr(spec.plugin, "input_ports", ())),
)
result = load_result_for_job(job)
if result is not None:
    print(result.metrics)
```

Outputs to inspect: `abfe_json/`, `results/openfe_results.json`,
`results/openfe_stdout.log`, `results/result_record.json`.

## `openfe-rbfe-septop`

Plans, prepares, and optionally runs OpenFE SepTop RBFE campaigns.

CLI:

```bash
caddforge run fep openfe-rbfe-septop --config rbfe_septop.yaml
```

YAML:

```yaml
operation_mode: run
ligand_sdf: data/ligands.sdf
ligand_sdfs: []
protein_pdb: data/protein.pdb
complexes: []
project_compound_ids:
  - proj_anchor_01
  - proj_anchor_02
export_network_bundle: true
reuse_completed_edges: true
partial_charge_method: am1bcc
off_toolkit_backend: ambertools
protocol_repeats: 3
settings_overrides:
  engine_settings.compute_platform: CUDA
compatibility_threshold: 0.45
project_assignment_threshold: 0.35
local_cluster_threshold: 0.55
max_clash_score: 0.35
diagnostic_cycle_edges_per_component: 1
run_quickrun: true
quickrun_extra_args: []
```

Python:

```python
from caddforge.core.execution import load_result_for_job, submit_workflow
from caddforge.plugins import get_tool

spec = get_tool("fep", "openfe-rbfe-septop")
cfg = spec.config_cls(
    ligand_sdf="data/ligands.sdf",
    protein_pdb="data/protein.pdb",
    project_compound_ids=["proj_anchor_01", "proj_anchor_02"],
    operation_mode="run",
    protocol_repeats=3,
    backend="local",
)
workflow = spec.workflow_cls(cfg)
job = submit_workflow(
    workflow, cfg, backend_name=cfg.backend,
    input_ports=tuple(getattr(spec.plugin, "input_ports", ())),
)
result = load_result_for_job(job)
if result is not None:
    print(result.metrics)
```

Outputs to inspect: `network/ligand_network.json`, `results/ligand_network_bundle.zip`,
`results/transformations_manifest.json`, `results/edge_records/`, `results/result_record.json`.

## Compressed inputs

ABFE and RBFE ligand, protein, network, manifest, and bundle inputs accept transparent gzip where
declared by the workflow, including paths nested in RBFE complex collections. Existing-network JSON
and transformation manifests are read natively when required to preserve relative reference
resolution; other wrappers are staged as plain runtime inputs.
