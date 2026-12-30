# FEP Plugin

Package: `caddforge-fep`

!!! info "Version 0.13.0"
    This page describes `caddforge-fep==0.13.0` with core 0.28.1 and GUI 0.12.0.
    See the [version matrix](version-matrix.md).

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

## `rbfe`

Hybrid RBFE supports affinity-guided planning. The workbench builds and edits ligand transformation networks
for one prepared receptor state. It uses OpenFE 1.13.0 in the same scientific
environment on the planning host and workers. Start with a prepared PDB and
receptor-frame ligand SDFs. In **Network**, build, extend or merge a network,
inspect atom mappings and any proposed intermediates, then save the reviewed
bundle before selecting simulation and compute settings.

Use `operation_mode: plan` to build a network from CLI inputs, then pass its bundle
to `operation_mode: run`. The [downloadable example](../examples/tools/fep-rbfe.yaml)
runs an already reviewed bundle.

```yaml
operation_mode: run
network_bundle: reviewed-rbfe.zip
backend: local
settings_overrides:
  protocol_repeats: 3
  simulation_settings.production_length: 5 ns
```

```bash
caddforge show-config fep rbfe
caddforge run fep rbfe --config rbfe.yaml
```

In Network, **Compare topologies** evaluates alternative
transformations for the ligands already in the Network editor. Preview Star,
Minimal spanning tree, Minimal redundant, and LOMAP on the molecular canvas.
Compare mapping strength, closure cycles, and sampling task counts. Choose
**Apply topology** to adopt an alternative, then save the network and continue
to **Review** for the RBFE calculation. The saved map stays on the canvas. To
reopen a reviewed bundle in a different draft, choose **Inputs → Saved network**.
The bundle carries the prepared receptor and selected poses. Review lists their
source filenames when available and identifies selected ligand records. Use **Network layout** and **Arrange**
to reposition the cards while keeping the same transformations.
When the mapping cutoff splits the ligands, the editor compares the mapped groups
and lists isolated ligands. It offers a weaker-link preview when the tested
mappings can connect the set. Previously approved mappings remain eligible.
To connect the current network, choose **Find connections**. It lists the strongest
tested links between components and lets you inspect the atom mappings before
adding the set. Adding the set approves the listed below-cutoff mappings and
keeps existing transformations. New below-cutoff edges in a topology preview
appear dashed. After applying the topology, review and approve them together in
**Weak mappings in this network** before saving.

### Affinity datasets

Choose **Affinity dataset** in Inputs to plan a validation subset from an SDF or
compressed SDF. Supply prepared poses in the receptor coordinate frame and values
from one comparable assay. Provide the SDF field name, measurement type, unit and,
when needed, the conversion temperature. Kd and Ki use concentration units, while
pKd and pKi use `unitless`. IC50 and pIC50 are supported as apparent-affinity
proxies for same-assay comparisons.

```yaml
operation_mode: plan
backend: local
protein_pdb: prepared-receptor.pdb
validation_sdf: affinity-poses.sdf.gz
validation_topology: star
reference: "1"
prioritize_reference_analogue: true
validation:
  affinity_field: experimental_Kd
  measurement: Kd
  unit: nM
  temperature_kelvin: 298.15
  ligand_budget: 24
  transformation_budget: 36
  affinity_bins: 5
  max_closure_cycle: 5
```

Choose **Validation map topology** before planning. **Automatic** compares all four
topologies and recommends a proposal. **Star** selects the subset directly from
eligible hub-to-ligand mappings. It may select fewer compounds when only a small
set can map to that hub. The planner reports affinity bins it could not cover.
In the workbench, click **Generate validation map** in **Network**. Compare the
available maps, then **Use this map** and **Save network**. **Review** is for
submitting the RBFE calculation with the saved network.
The optional reference can identify a one-based SDF record, an unambiguous name,
or a stable ligand ID. It serves as the star hub unless `star_hub` is provided.
Without either, the planner chooses a hub by the coverage of its eligible spokes.

**Prioritize a close analogue of the reference** is off by default. When enabled,
the planner gives one ligand slot to the shortlisted analogue with the largest
measured affinity difference and a direct atom map that passes the usual checks.
The map must cover at least 80% of the heavy atoms in each compound, leaving at
most two unmapped heavy atoms per compound and at least one across the pair.
There is no minimum affinity difference. The remaining slots follow the usual
coverage policy. A star with a different hub can only prioritize the direct
reference-to-hub comparison. If the planner cannot prioritize an analogue, it
reports the reason and tries the usual coverage plan.

Open **Reference comparisons** to see signed differences from the reference,
selection and mapping statuses, and the recorded atom map for direct comparisons.
Negative values indicate stronger affinity. IC50 and pIC50 comparisons are labeled
as apparent affinity. The CLI publishes the same evidence as
`reference-comparisons.csv`, including evidence for unavailable map options.
In YAML, use `validation_topology` with `automatic`, `star`, `spanning_tree`,
`redundant` or `lomap`. Existing dataset configs can also use `planning_mode`.
Use `compare_topologies: true` with ordinary prepared poses to compare all four.
On the CLI, a planning job performs atom mapping and publishes bundles, a topology
report and, for datasets, the input-record report. Run the reviewed bundle to
calculate binding free energies.

Affinity bins are equal-width over the usable affinity range. The planner searches
for a connected map that covers the range within the ligand and transformation
budgets. A compatible connector can be included to reach another affinity bin.
Weak mappings are subject to the configured minimum score. The report identifies
empty or uncovered bins, disconnected options, missing short closure cycles and
long shortest paths. The closure limit applies when a redundant edge is added.
The dataset reader accepts up to 10,000 records or 128 MiB of decoded SDF data.

### Ranking and diagnostics

The Network editor can assign a reference compound and its measured ΔG. Results
fit each fully calculated component independently and report ΔΔG relative to the
component reference. A measured reference gives an anchored ΔG. An unweighted
fit is labelled explicitly when repeat-spread weights cannot connect the component.

**Experimental vs computed** shows paired ligand points, the identity line,
fit errors where available, and a CSV download. The reference point is identified
as calibration and excluded from MAE, RMSE and Spearman correlation. If an entered
reference energy differs from the dataset value, the anchored plot identifies which
value each axis uses. These are
retrospective metrics on the selected compounds.

The Results graph shows 2D structures, directed transformations, sampling spreads,
and links to per-leg, per-repeat diagnostics. Adjacent λ states are outlined in
the overlap and exchange matrices. Forward and reverse convergence share an axis
and preserve their analytical MBAR error bands. **Download network bundle** exports
the recorded signed ΔΔG, spread, status and provenance. Reopening it in Setup
shows historical values where the exact mapping and chemical context match.
The existing verified reuse checks govern whether a sampling result can be reused.

### Network bundle format

Hybrid RBFE and SepTop export the same versioned ZIP container. Its
`bundle_manifest.json` records the protocol and the SHA-256 checksum of each payload file.
It includes the reviewed network under `network/` and prepared receptor PDB files
under `proteins/`. Keep the ZIP intact when moving it between installations.
Legacy bundles still open in the tool that created them. Each tool validates
its own network and applies its own calculation reuse rules.

## `openfe-abfe`

Prepares and optionally runs OpenFE absolute binding free energy calculations.

The default is one independent protocol repeat per leg using `CUDA`. Protocol
repeats are distinct from the lambda replicas within each leg.

| Settings group | NVT equilibration | Equilibration | Production | Lambda replicas | Analysis interval |
| --- | --- | --- | --- | --- | --- |
| Complex pre-equilibration | 0.10 ns | 0.2 ns | 0.5 ns | — | — |
| Complex alchemical simulation | — | 0.2 ns | 2.0 ns | 68 | 10 ps |
| Solvent pre-equilibration | 0.05 ns | 0.1 ns | 0.5 ns | — | — |
| Solvent alchemical simulation | — | 0.1 ns | 1 ns | 60 | 10 ps |

The complex and solvent lambda schedules contain 68 and 60 entries respectively;
solvent restraints remain zero throughout. The full schedules are shown below and
included in the [downloadable configuration](../examples/tools/fep-openfe-abfe.yaml).

Defaults apply consistently through the CLI, Python API, and GUI. Omitted, empty,
or partial `settings_overrides` dictionaries retain unspecified defaults; explicit
entries replace individual values. An explicit `settings_overrides.protocol_repeats`
entry takes precedence over top-level `protocol_repeats`. Explicit top-level
`protocol_repeats: null` keeps OpenFE's repeat default. When changing lambda
schedules, update all three arrays and `n_replicas` together for the affected leg.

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
protocol_repeats: 1
settings_overrides:
  complex_simulation_settings.real_time_analysis_interval: 10 picosecond
  complex_equil_simulation_settings.equilibration_length: 0.2 nanosecond
  complex_equil_simulation_settings.production_length: 0.5 nanosecond
  complex_equil_simulation_settings.equilibration_length_nvt: 0.10 nanosecond
  complex_simulation_settings.equilibration_length: 0.2 nanosecond
  complex_simulation_settings.production_length: 2.0 nanosecond
  complex_simulation_settings.n_replicas: 68
  solvent_equil_simulation_settings.equilibration_length: 0.1 nanosecond
  solvent_equil_simulation_settings.production_length: 0.5 nanosecond
  solvent_equil_simulation_settings.equilibration_length_nvt: 0.05 nanosecond
  solvent_simulation_settings.equilibration_length: 0.1 nanosecond
  solvent_simulation_settings.production_length: 1 nanosecond
  solvent_simulation_settings.real_time_analysis_interval: 10 picosecond
  solvent_simulation_settings.n_replicas: 60
  engine_settings.compute_platform: CUDA
  complex_lambda_settings.lambda_elec:
    [0, 0.05, 0.1, 0.14, 0.19, 0.24, 0.29, 0.33, 0.38, 0.43, 0.48, 0.52, 0.57, 0.62, 0.67, 0.71,
      0.76, 0.81, 0.86, 0.9, 0.95, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
      1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
  complex_lambda_settings.lambda_vdw:
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.06, 0.12, 0.18, 0.24,
      0.28, 0.32, 0.36, 0.4, 0.44, 0.48, 0.52, 0.56, 0.6, 0.62, 0.64, 0.66, 0.68, 0.69, 0.7, 0.71,
      0.72, 0.73, 0.74, 0.75, 0.76, 0.77, 0.78, 0.79, 0.8, 0.81, 0.82, 0.83, 0.83, 0.84, 0.85,
      0.86, 0.87, 0.88, 0.89, 0.9, 0.91, 0.92, 0.94, 0.96, 0.98, 1]
  complex_lambda_settings.lambda_restraints:
    [0, 0, 0, 0.01, 0.01, 0.02, 0.03, 0.04, 0.06, 0.07, 0.09, 0.11, 0.13, 0.16, 0.18, 0.21, 0.24,
      0.27, 0.3, 0.33, 0.37, 0.4, 0.44, 0.49, 0.53, 0.57, 0.62, 0.67, 0.72, 0.77, 0.83, 0.88,
      0.94, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
      1, 1, 1, 1, 1, 1, 1]
  solvent_lambda_settings.lambda_elec:
    [0, 0.01, 0.02, 0.03, 0.04, 0.07, 0.09, 0.11, 0.13, 0.15, 0.17, 0.22, 0.26, 0.3, 0.35, 0.39,
      0.43, 0.48, 0.52, 0.57, 0.61, 0.65, 0.7, 0.74, 0.78, 0.83, 0.87, 0.91, 0.96, 1, 1, 1, 1,
      1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
  solvent_lambda_settings.lambda_vdw:
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
      0.1, 0.18, 0.26, 0.32, 0.38, 0.42, 0.46, 0.5, 0.53, 0.56, 0.59, 0.62, 0.65, 0.68, 0.71,
      0.74, 0.76, 0.78, 0.8, 0.81, 0.83, 0.84, 0.86, 0.88, 0.9, 0.92, 0.94, 0.96, 0.98, 1]
  solvent_lambda_settings.lambda_restraints:
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
      0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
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

Current source reports measured production-stage ETAs in the existing GUI and
`caddforge logs JOB_ID --follow`, separately for each complex/solvent leg, repeat
and attempt. A nonzero early-termination target labels the ETA to the stage maximum;
other stages and scheduler waiting are excluded. Setup, blocking equilibration
and analysis remain explicitly indeterminate. Stopped measurements invalidate
an ETA independently of worker heartbeats.

The adapter checks engine capabilities rather than requiring exact package versions.
Stage observation and production timing are qualified separately. An isolated,
deterministic OpenMM Reference CPU probe compares native and observed execution;
successful evidence is cached under `$XDG_CACHE_HOME/caddforge/engine-qualification`
(or `~/.cache`), keyed by interpreter, engine sources, versions and adapter contents.
The optional probe has a 30-second budget. Timeouts, cache outages and unavailable
probe platforms use guarded runtime reporting. Detected timing incompatibility
retains available stage reporting and disables ETA. Two advancing, consistent
production measurements are required before a running ETA appears; regressions
clear it. Qualification evidence is retained beside the engine sidecar as
`results/openfe-engine-*.qualification.json` and reported in engine logs.
Scientific dynamics, settings, stopping criteria and retry policies remain unchanged.
Install coordinated updated core/FEP workers and rebuild the worker environment
pack; already-running processes retain their original reporting.
These capabilities are included in FEP 0.8.0.

Plain `/usr/bin/env python` and versioned Python launchers generated by `conda-pack`
are resolved through the worker's `PATH`, including its working directory for relative
entries. A different Python environment is supported when its native console launcher,
OpenFE/GUFE/OpenMMtools interfaces qualify; package versions are diagnostic metadata. CADDForge stages
a hash-verified observational bundle without installing packages there. Interpreter flags,
environment-changing wrappers and incompatible packages retain the original command
with an unavailable ETA; waiting longer does not enable observation for that invocation.

### ABFE workbench settings and recorded analysis

The shared Inputs → Method → Compute → Review flow now provides typed protocol
settings rather than requiring JSON edits. Method separates complex/solvent
pre-equilibration from alchemical sampling. Only independent repeats, complex and
solvent production time per replica, and temperature are initially visible. All
remaining protocol controls, including equilibration, samplers, force fields,
restraints, lambda tables and JSON, start inside a collapsed Advanced simulation
settings section. Search and changed-only filtering reveal matching groups;
changed hidden values have a visible Review changes link. Charge assignment,
input repair and execution options also start collapsed. All native settings,
defaults, overrides and resets remain available. Unit symbols
retain their correct case. Imported override literals are retained until edited.
The linked lambda tables/plots edit all three components together and explicitly
update replica counts; independent protocol repeats are a separate setting.

When OpenFE is installed on the GUI server, its models are authoritative, using
CADDForge's existing ABFE defaults. Otherwise the bundled OpenFE 1.9.1 reference
catalogue is identified explicitly and full native validation is deferred. Workers
verify the reviewed OpenFE version before preparing science. Rebuild the GUI/core/
FEP installations and Slurm environment together; existing running jobs are unchanged.
No published release or default scientific protocol change is implied.

Result views distinguish authoritative overall binding free energy and OpenFE's
reported between-repeat spread from leg MBAR errors and standard-state corrections.
A single repeat's zero spread is explicitly qualified. Per-leg/repeat views use
native identities and show recorded forward/reverse curves (bands are the recorded
±MBAR errors, not an invented confidence level), overlap/exchange heatmaps and any
recorded prepared structure. Complete curve/matrix CSVs and original outputs remain
available. Diagnostics are normalized in the worker, with bounded views in the web
server. Missing diagnostics and partial outcomes are explicit; preparation-only jobs
do not claim a binding free energy. Legacy jobs retain bounded summary/File fallback.

Custom force-field XML Includes are retained together with verified content copies;
allocated workers stage required structures and custom XML on scratch. The canonical
transformation retains durable XML references, while its execution variant uses the
local copies. These are path changes only, preserving scientific parameter values.

## `openfe-rbfe-septop`

Plans, prepares, and optionally runs OpenFE SepTop RBFE campaigns.

The workbench uses the same interactive network canvas as Hybrid RBFE. SepTop
Results show the directed transformations, ligand depictions when published, and
the binding ΔΔG and OpenFE-reported repeat spread for committed edges. Edges without
a recorded spread use a dashed line.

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
Set `export_bundle_edge_records: false` to export the reviewed inputs without
copying native edge records and logs into the ZIP. For Slurm campaigns, use
`operation_mode: refresh_bundle` after the edge jobs finish to export their
completed records.

## Compressed inputs

ABFE and RBFE ligand, protein, network, manifest, and bundle inputs accept transparent gzip where
declared by the workflow, including paths nested in RBFE complex collections. Existing-network JSON
and transformation manifests are read natively when required to preserve relative reference
resolution; other wrappers are staged as plain runtime inputs.

## GUI workbench

The workbench exposes ABFE and RBFE through the shared job builder. RBFE inserts a scientific network editor with planning, scored edge edits, undo/redo and reviewed-network retention. Submission-only campaign jobs are labelled Submitted, and their child tasks remain independently visible and cancellable. Canonical RBFE outputs now declare `network_json`, `network_bundle`, `transformation_manifest` and `edge_records`. The result adapter displays committed edge estimates and preserves their supplied units; ABFE reads the authoritative top-level estimate.

See the
[GUI walkthrough](../gui/walkthrough.md) and [tool authoring contract](../gui/plugin-authoring.md).

### Shared monitoring in current source

The GUI-exposed workflows use common activity events, canonical stage snapshots and
live engine log discovery, also available with `caddforge logs JOB_ID --follow`.
Use `--registry-path` to select the GUI's registry when it differs from the default.
Measured percentages/ETAs describe the current stage; unknown engine work remains
indeterminate. Parent/replica/edge counts do not imply a scientific percentage. See
the [tool authoring contract](../gui/plugin-authoring.md#mandatory-logging-and-progress-reporting).

## Extend selected ABFE states

The `fep/openfe-abfe-extend` CLI and Python workflow adds sampling to
one completed replica-exchange leg and repeat in a new job. Neutral ABFE works
locally. Use the same OpenFE 1.13.0 environment for parent and extension. Keep
the registered parent and its full native work directory. Find the decimal
repeat key in `results/result_record.json` under
`extra.extension_receipt.legs.complex`. Select a contiguous range of zero-based
state IDs. For example, save the following as `extend.yaml` and substitute
the real job and repeat IDs.

```yaml
parent_job_id: completed-job-id
leg: complex
repeat_id: "123456789"
state_ids: [18, 19, 20, 21, 22, 23]
additional_sampling_per_state: 10 nanosecond
backend: local
```

Run `caddforge run fep openfe-abfe-extend --config extend.yaml`, or use Python.

```python
from caddforge.core.execution import submit_workflow
from caddforge.plugins import get_tool

tool = get_tool("fep", "openfe-abfe-extend")
cfg = tool.config_cls.from_yaml("extend.yaml")
job = submit_workflow(tool.workflow_cls(cfg), cfg, backend_name=cfg.backend)
```

For Slurm use `backend: slurm` and the same absolute `slurm_env_pack_path` as
the parent, accessible on the controller and worker. The submission environment
needs the matching scientific stack. The worker verifies the launched pack digest,
OpenFE Python source digest, package versions and OpenMM platform settings.
Preflight reads the full energy matrix and checks the last committed checkpoint.
Allow sufficient memory and scratch for both reporters and all-state energies.
Retain the parent until the child finishes. Use a separate empty run directory.

Only single-generation swap-all runs with complete cross-energies, one walker
per sampled state, stored Langevin moves and a matching full final checkpoint
are eligible. Choose a duration of at least two whole parent iterations in ps
or ns. The tool checks restored reduced-energy differences within 0.001 kT and
native parent MBAR agreement within 0.0001 kcal/mol. The child starts from the
selected walkers' full positions, boxes and velocities. Stored moves that
reassign velocities retain that behavior. Stochastic streams are fresh.
Missing receipts, older runs, exports alone and incompatible environments
require a new eligible parent. Check `extra.extension_unavailable` for the
reason. Charged-system coverage uses a synthetic archived co-ion and restraints.
Stock OpenFE 1.13.0 still rejects charged ABFE preparation.

Use `results/extension/lineage.json` to interpret `extension.nc` and `full.nc`.
The files record walker and evaluation maps, analysis atom indices, exchange
statistics, coordinates, per-iteration checkpoints, runtime and hashes.
Native parent selection and decorrelated child iterations after initialization
determine the MBAR counts. Compare the sampled segment, pooled fit, time
blocks, adjacent overlap and walker visits. A single-state segment has a
trivial zero self-difference. The binding cycle subtracts the mean corrected
complex free energy from the solvent mean, replacing just one leg estimate.
Within-fit errors and between-repeat spread have different meanings. Inspect
mixing and overlap before interpreting results. Each extension stands alone.
Do not pool sibling extensions or count them as independent repeats.
