# Descriptors Plugin

Package: `caddforge-descriptors`

!!! info "Version 0.16.0"
    This page describes `caddforge-descriptors==0.16.0` with core 0.27.0 and GUI 0.12.0.
    See the [version matrix](version-matrix.md).

The descriptors plugin provides molecular descriptor, conformer, shape/pharmacophore similarity,
and clustering workflows.

## Requirements and example status

PheSA imports `pyocl`, supplied by `pyocl-idor>=0.8.3`. Its OpenChemLib runtime
requires Java 21 or newer and a configured `JAVA_HOME`.

The [example library](../examples/index.md) provides downloadable configuration
templates for every workflow on this page, plus a shared Python runner. File paths
refer to inputs you must prepare; these are not bundled research datasets. Schema
validation does not establish scientific validity or engine availability. See the
[version matrix](version-matrix.md) for release tags and publication status.

### AIMNet2-2025 runtime

The AIMNet2 extra installs AIMNet 0.2.6, PyTorch 2.10+ and ASE for Python 3.11+.
ANI workflows remain available on Python 3.10.

```bash
python -m pip install "caddforge-descriptors[aimnet2]"
aimnet download aimnet2-2025
```

The full bundle includes the runtime on supported Python versions. Set `AIMNET_CACHE_DIR`
before downloading and point offline workers to that same cache. Otherwise the first
calculation downloads weights. Discovery and configuration need no model download.
The [AIMNet2-2025 model](https://isayevlab.github.io/aimnetcentral/models/aimnet2_2025/)
uses B97-3c member `aimnet2-b973c-2025-d3_0`. Each run records the model, package
version, device and formal charge. Supported closed-shell molecules contain H, B, C,
N, O, F, Si, P, S, Cl, As, Se, Br or I. Choose protonation upstream. The net charge
comes from the supplied molecular graph. Use `device: cpu` (default), `cuda`,
`cuda:0` or `null` for automatic selection.

Each tool writes `results/results.json` and `results/result_record.json` alongside
its tables. Successful records retain one-based input positions even if other
molecules fail. Any record failure marks the job failed. Compare relative energies
only within a molecule at a fixed charge and model.

## `aimnet2-single-point`

Score existing 3D structures without changing atom order, coordinates or protonation.
Use one geometry per SD record with all hydrogens present as atoms. No MMFF parameters
are needed. The tool writes `energies.csv` (eV, Hartree and kcal/mol) and
`atomic_charges.csv` (elementary charges, one-based input atom index), joined
by `source_record`. The charge sum must agree with formal charge within 0.001 e.

```bash
caddforge run descriptors aimnet2-single-point --config descriptors-aimnet2-single-point.yaml
```

```yaml
structure_file: molecules.sdf
device: cpu
```

## `aimnet2-conformers`

Choose exactly one of `smiles`, `smiles_list`, `smiles_file` or `structure_file` (SDF).
The workflow regenerates coordinates, including for SDF inputs. It generates ETKDGv3
conformers, minimizes with MMFF94s, clusters by RMSD and ranks cluster representatives
by isolated-ligand AIMNet2 energy after geometry optimization. The defaults generate
up to 500 conformers and keep up to 50. Each input must be connected and have MMFF
parameters.

### Geometry settings for both AIMNet2 workflows

| `optimize_geometry` | `water_shell` | Geometry used for ranking and PSA |
| --- | --- | --- |
| `true` | `false` | Default. AIMNet2 optimization in vacuum |
| `true` | `true` | Experimental. AIMNet2 optimization with four temporary water molecules |
| `false` | `false` | MMFF94s geometry with AIMNet2 single-point scoring |

Set `optimize_geometry: false` to skip AIMNet2 optimization. Enabling
`water_shell` requires optimization. Both controls are available in the GUI and
Host. Neither applies to `aimnet2-single-point`.

Each MMFF94s cluster representative is optimized before the top-N selection.
ASE BFGS targets a maximum force of 0.01 eV/Å including restraints. The limit
is 200 steps in vacuum and 400 with waters. A spring of 100 eV/Å² opposes
stretching a heteroatom–hydrogen bond beyond its starting length plus 0.03 Å.
The workflow preserves the input formal charges and hydrogen counts and
checks the original hydrogen attachments, covalent contacts, bond lengths and
specified stereochemistry. These geometry checks are heuristics. Select the
intended protonation state before running the tool.

A failed or unconverged representative is excluded. Check the run metrics
`conformers_optimized` and `conformers_rejected`, then inspect `optimization_steps`
and `rejected_conformers` in the molecule's JSON record. If all fail, the record
fails with the rejection reason. Optimized geometries that coincide within
0.05 Å aligned all-atom RMSD (or a smaller requested clustering threshold)
contribute once, keeping the lowest-energy representative. Conformer IDs refer to
the initial MMFF ensemble.

With `water_shell: true`, the workflow places four waters deterministically,
prioritizing exposed charged and hydrogen-bonding sites and filling remaining
positions on the ligand surface. A 0.5 eV/Å² spring holds each water atom near
its starting position while the entire cluster relaxes. A water oxygen more than
5 Å from its original ligand site fails the check. Hydrogen attachments and
connectivity are checked before stripping the waters.

The exported coordinates, MMFF energies, AIMNet2 energies, ranking and PSA all
use the ligand alone. The scores exclude restraint energies. This small cluster
samples one local water arrangement. It cannot predict bulk hydration free energies
or solution-state populations. Optimization can cost substantially more than scoring.

Use `ranked_conformers.csv` and `ranked_conformers.sdf` together via `sdf_record`.
Each conformer includes a within-molecule rank, AIMNet2 energies in Hartree and
kcal/mol, relative energy in kcal/mol, formal charge and MMFF energy evaluated
at the final ligand geometry. The CSV and SDF report `optimize_geometry`,
`optimization_steps` and `water_count`.

```bash
caddforge run descriptors aimnet2-conformers --config descriptors-aimnet2-conformers.yaml
```

```yaml
smiles: "OCCCCO"
num_confs: 50
top_n: 5
rmsd_cluster_thresh: 0.5
max_mmff_iters: 200
optimize_geometry: true
water_shell: false
output_sdf_name: ranked_conformers.sdf
device: cpu
```

## `aimnet2-psa`

Choose one SMILES, a list or a SMILES file. File inputs support named SMILES and
CSV/TSV with a configurable `smiles_column`. The conformer settings and MMFF
requirements match `aimnet2-conformers`. The workflow calculates polar surface area
on the top representatives, sums contributions from N, O, P, S and their attached
hydrogens, and weights by relative AIMNet2 energies at the selected temperature.

Inspect `results.csv` for `boltzmann_avg_psa` in Å², conformer IDs, individual areas,
energies in Hartree and normalized weights. Both PSA tools use only the corrected
surface definition below. The CSV and JSON results record `surface_method`.

```bash
caddforge run descriptors aimnet2-psa --config descriptors-aimnet2-psa.yaml
```

```yaml
smiles_list: ["OCCCCO", "CC[NH3+]"]
num_confs: 50
top_n: 5
rmsd_cluster_thresh: 0.5
max_mmff_iters: 200
optimize_geometry: true
water_shell: false
temperature: 298.15
device: cpu
```

## `ani-psa`

Computes ANI-weighted 3D polar surface area values from one molecule or a batch.

### Corrected 3D PSA in descriptors 0.16.0

ANI and AIMNet2 both use positive RDKit van der Waals radii for **every** ligand
atom. FreeSASA uses Lee–Richards with a 1.4 Å probe. Only N, O, P, S and their
attached hydrogens contribute to the polar sum, while all atoms shield the
surface. An absent or nonpositive radius fails the record.

Earlier ANI results could use zero radii for unclassified ligand atoms. Recompute
older values before pooling data, applying cutoffs or training models. The
`boltzmann_avg_psa` column remains in Å². ANI still scores MMFF94s geometries.

CLI:

```bash
caddforge run descriptors ani-psa --config ani_psa.yaml
```

YAML:

```yaml
smiles: "CC(=O)Oc1ccccc1C(=O)O"
num_confs: 100
top_n: 10
rmsd_cluster_thresh: 0.5
max_mmff_iters: 200
temperature: 298.15
model_name: ANI2x
device: cpu
```

Python:

```python
from caddforge.core.execution import load_result_for_job, submit_workflow
from caddforge.plugins import get_tool

spec = get_tool("descriptors", "ani-psa")
cfg = spec.config_cls(smiles="CCO", top_n=10, backend="local")
workflow = spec.workflow_cls(cfg)
job = submit_workflow(
    workflow, cfg, backend_name=cfg.backend,
    input_ports=tuple(getattr(spec.plugin, "input_ports", ())),
)
result = load_result_for_job(job)
if result is not None:
    print(result.metrics)
```

Outputs to inspect: `results/results.json`, `results/results.csv`, `results/result_record.json`.

## `phesa`

Computes OpenChemLib PheSA shape/pharmacophore similarities between one reference molecule and one
or more candidate molecules. The reference can be provided as SMILES, SDF, or an encoded
PheSA descriptor file; candidates can be
provided as SMILES strings or single-/multi-compound SDF files.

!!! note "Reference mode"
    When `reference_smiles` is used, the reference descriptor is generated with
    `DescriptorHandlerShape` and the configured `max_confs` and `pp_weight`. When `reference_sdf`
    is used, the reference descriptor is generated with OpenChemLib's one-conformation handler.
    Candidate descriptors always use `DescriptorHandlerShape` with the configured `max_confs` and
    `pp_weight`.

Only SDF-reference mode restores aligned coordinates into the original SDF coordinate frame.
SMILES and encoded-reference modes retain the generated PheSA alignment frame.
Do not combine those coordinates with a receptor's coordinates without a validated transformation.

Choose exactly one of `reference_smiles`, `reference_sdf`, and `reference_phesa_file`:

```yaml
# Template: supply one encoded descriptor generated by a compatible public runtime.
reference_phesa_file: data/reference_phesa.txt
candidate_smiles: ["CCCO", "CCCCO"]
max_confs: 200
pp_weight: 0.5
```

The whole UTF-8 file contains one encoded descriptor; surrounding whitespace is
stripped before decoding. This mode reuses its stored reference representation.
`max_confs` and `pp_weight` configure generated candidate descriptors. The aligned
reference and candidate SDFs, including any merged candidate SDF, remain in the
PheSA frame because an original SDF-coordinate transformation is unavailable.

CLI:

```bash
caddforge run descriptors phesa --config phesa.yaml
```

YAML:

```yaml
reference_smiles: "CCO"
candidate_smiles:
  - "CCCO"
  - "CCCCO"
max_confs: 200
pp_weight: 0.5
```

SDF reference and candidate files:

```yaml
reference_sdf: data/reference.sdf
candidate_sdf_files:
  - data/candidates.sdf
  - data/extra_candidate.sdf
max_confs: 200
pp_weight: 0.5
write_merged_aligned_candidates_sdf: true
```

Each valid molecule record in `candidate_sdf_files` is scored as one candidate. PHESA uses SDF
record names as `candidate_id` values when present, falling back to the source file stem plus the
record index.

Set `write_merged_aligned_candidates_sdf: true` to additionally write a merged SDF containing all
successfully aligned candidate molecules. The default filename is
`results/aligned/aligned_candidates.sdf` and can be changed with
`merged_aligned_candidates_sdf_name`.

Python:

```python
from caddforge.core.execution import load_result_for_job, submit_workflow
from caddforge.plugins import get_tool

spec = get_tool("descriptors", "phesa")
cfg = spec.config_cls(
    reference_smiles="CCO",
    candidate_smiles=["CCCO", "CCCCO"],
    max_confs=200,
    pp_weight=0.5,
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

Pipeline stage:

```yaml
stages:
  - id: phesa_similarity
    tool: descriptors/phesa
    config:
      reference_sdf: data/reference.sdf
      max_confs: 200
      pp_weight: 0.5
    inputs:
      candidates: upstream_stage.poses
```

Pipeline ports:

| Direction | Name | Kind | Config/result key |
| --- | --- | --- | --- |
| Input | `reference_sdf` | file | `reference_sdf` |
| Input | `reference_phesa_file` | file | `reference_phesa_file` |
| Input | `candidates` | molecule collection | `candidate_sdf_files` |
| Output | `scores` | tabular scores | `scores_csv` |
| Output | `aligned_reference` | file | `aligned_reference_sdf` |
| Output | `aligned_candidates` | molecule collection | `aligned_manifest_csv`, column `aligned_candidate_sdf` |
| Output | `merged_aligned_candidates` | molecule collection | `merged_aligned_candidates_sdf` |

Outputs to inspect: `results/results.json`, `results/scores.csv`,
`results/aligned/reference.sdf`, `results/aligned/candidates/`,
`results/aligned/manifest.csv`, optional `results/aligned/aligned_candidates.sdf`,
`results/result_record.json`.


### PheSA workbench and progress

Install `caddforge-descriptors[gui]==0.16.0` with core 0.27.0 and GUI 0.12.0;
update allocated worker environments as well. The
workbench exposes reference SMILES/SDF/encoded descriptors and candidate inline
SMILES, SMILES files or SDF files through the standard setup and compute controls.
Existing running jobs do not gain instrumentation retrospectively.

For a candidate file, use:

```yaml
reference_smiles: "CCO"
candidate_smiles_file: candidates.smi
candidate_smiles_column: smiles
max_confs: 200
pp_weight: 0.5
```

Run with `caddforge run descriptors phesa --config phesa.yaml`. Choose exactly one
candidate source. `.smi`, `.smiles` and `.txt` accept one SMILES per line plus an
optional whitespace-separated name; blank lines and comments beginning with `#`
are ignored. CSV/TSV require a header, the configured SMILES column and optionally
`name`. Duplicate names receive deterministic unique candidate IDs. Standard core
gzip handling applies to declared file inputs.

Both GUI monitoring and `caddforge logs <job_id> --follow` show stages, activity
heartbeats and completed candidate attempts. The measured scoring-stage ETA starts
after the first completed attempt, includes failed attempts, varies with molecular
complexity and excludes scheduler waiting and later stages. Native reference and
conformer operations have no internal work counter; activity is separate from
scientific advancement. Reporting intervals use inherited configuration settings.

The results table supports numeric similarity sorting and paginated selection.
Each overlay loads the exact recorded candidate/reference pair with separate SDF
record indices, retained chemistry and original alignment coordinates. SDF-reference
mode restores the input reference frame; other modes retain the native PheSA frame.
The representative shared reference SDF remains available, while pair-specific
references live under `aligned/references/`. `alignment_manifest_csv` identifies
these pairs and candidate failures. Partial success retains the existing FAILED job
status and is displayed as incomplete diagnostics. Legacy results retain scores and
downloads without guessing missing pair provenance.

The `results_json` result path now points to `results/phesa_results.json`, avoiding
collision with core's canonical `results/results.json`; `result_record.json` remains
the canonical result record. Existing score CSV, aligned candidate and merged SDF
artifacts remain available.


### Distributed PhESa execution

Enable automatic candidate partitioning through the ordinary CLI, Python
`submit_workflow` API, or shared workbench Compute settings:

```yaml
distribution:
  enabled: true
  chunk_size: 1000
  submission: auto
  max_concurrent: 20
  array_task_limit: 1000
```

Choose exactly one of `chunk_size` (molecules per task) and `chunks`.
All candidate sources and reference modes are supported. SDF collections are
partitioned by valid molecule record, retaining original candidate IDs and record
indices. The same reference and scientific settings apply to every chunk.
Local execution remains serial; Slurm uses arrays with `auto` or `array`, or
separate jobs with `individual`. Set `array_task_limit` to your site's permitted
array size. Array groups run in order to keep the concurrency limit global.

One parent job owns coordination, registered tasks and collection. Parent score
and alignment tables reference the exact paired files in task directories;
retain the entire run directory together. `aligned_candidates_dir` is unavailable
for distributed results: use the `aligned_candidates` path-collection manifest.
Optional merged SDF output is still explicit. Candidate failures make the parent
unsuccessful and block downstream stages. Direct `Workflow.run` stays inline;
use `submit_workflow` to request distribution.

Pipeline stages can enable the same tool configuration, or select explicit
contract-based scatter:

```yaml
scatter:
  by: candidate_sdf_files
  chunk_size: 1000
  submission: array
  max_concurrent: 20
```

Do not combine stage scatter and enabled tool distribution. Legacy scatter
without `submission` retains its existing behavior. Recovery uses the shared
reviewed resume flow; completed chunks are retained, and uncertain execution must
be reconciled before retrying. No status request performs scientific collection.

## `ani-conformers`

Generates RDKit conformers, re-ranks representatives with ANI, and writes selected conformers to
SDF.

CLI:

```bash
caddforge run descriptors ani-conformers --config ani_conformers.yaml
```

YAML:

```yaml
smiles: "CCO"
num_confs: 100
top_n: 10
rmsd_cluster_thresh: 0.5
max_mmff_iters: 200
model_name: ANI2x
device: cpu
output_sdf_name: ranked_conformers.sdf
```

Python:

```python
from caddforge.core.execution import load_result_for_job, submit_workflow
from caddforge.plugins import get_tool

spec = get_tool("descriptors", "ani-conformers")
cfg = spec.config_cls(smiles="CCO", top_n=10, num_confs=50, backend="local")
workflow = spec.workflow_cls(cfg)
job = submit_workflow(
    workflow, cfg, backend_name=cfg.backend,
    input_ports=tuple(getattr(spec.plugin, "input_ports", ())),
)
result = load_result_for_job(job)
if result is not None:
    print(result.paths["ranked_conformers_sdf"])
```

Outputs to inspect: `results/results.json`, `results/ranked_conformers.sdf`,
`results/result_record.json`.

## `cluster-molecules`

Clusters molecules from SMILES/SDF/CSV/TSV input using fingerprint or scaffold algorithms.

CLI:

```bash
caddforge run descriptors cluster-molecules --config cluster_molecules.yaml
```

YAML:

```yaml
input_path: data/molecules.csv
smiles_column: smiles
id_column: compound_id
algorithm: kmedoids
fingerprint_radius: 2
fingerprint_bits: 2048
kmedoids_n_clusters: 100
kmedoids_mode: auto
kmedoids_max_exact_n: 5000
kmedoids_max_exact_pairs: 25000000
```

Python:

```python
from caddforge.core.execution import load_result_for_job, submit_workflow
from caddforge.plugins import get_tool

spec = get_tool("descriptors", "cluster-molecules")
cfg = spec.config_cls(
    input_path="data/molecules.csv",
    smiles_column="smiles",
    algorithm="kmedoids",
    kmedoids_n_clusters=100,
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

Outputs to inspect: `results/assignments.csv`, `results/centroids.csv`,
`results/summary.json`, `results/result_record.json`.

## `dimorphite`

Enumerates small-molecule ionization states for a pH window with
[Dimorphite-DL](https://github.com/durrantlab/dimorphite_dl) (Ropp et al.,
*J Cheminform* 2019, 11:14; Apache-2.0). Descriptors 0.14.0 introduces this tool. See the [version matrix](version-matrix.md#component-versions).

!!! warning "Predicted, not measured"
    Output states are predictions from substructure pKa statistics. They are not
    measurements and not pKa calculations, they ignore the wider molecular
    environment, and they do not enumerate tautomers. Protonation changes
    hydrogen counts, so no 3D coordinates are produced or carried over.

The default window (pH 6.4-8.4, `precision: 1.0`, i.e. one pKa standard deviation
on each side) deliberately returns **several microstates per molecule**. For one
predicted state per molecule, pin the window:

```yaml
ph_min: 7.4
ph_max: 7.4
precision: 0.0
```

CLI:

```bash
caddforge run descriptors dimorphite --config dimorphite.yaml
```

YAML:

```yaml
smiles_file: data/library.smi
smiles_column: smiles
ph_min: 7.4
ph_max: 7.4
precision: 0.0
max_variants: 128
validate_output: true
canonicalize_output: true
ignore_failed_inputs: false
```

Omitting `ph_min`, `ph_max` and `precision` keeps the engine defaults (6.4, 8.4
and 1.0) and enumerates every microstate the widened window covers.

Choose exactly one of `smiles`, `smiles_list`, `smiles_file`, and `structure_file`.
A `structure_file` SDF contributes each record's SMILES and record name.

Python:

```python
from caddforge.core.execution import load_result_for_job, submit_workflow
from caddforge.plugins import get_tool

spec = get_tool("descriptors", "dimorphite")
cfg = spec.config_cls.at_ph(7.4, smiles_file="data/library.smi", backend="local")
workflow = spec.workflow_cls(cfg)
job = submit_workflow(
    workflow, cfg, backend_name=cfg.backend,
    input_ports=tuple(getattr(spec.plugin, "input_ports", ())),
)
result = load_result_for_job(job)
if result is not None:
    print(result.metrics)
```

Pipeline stage, scattered over a large library and filtered downstream:

```yaml
stages:
  - id: protonate
    tool: descriptors/dimorphite
    config:
      smiles_file: data/library.smi
      ph_min: 7.4
      ph_max: 7.4
      precision: 0.0
    scatter:
      by: smiles_file
      submission: individual
      chunk_size: 5000
    outputs:
      states: protonation_csv
      protonated: protonated_smi

  - id: anions
    type: filter.tabular
    inputs:
      table: protonate.states
    config:
      where: "formal_charge < 0"
```

Pipeline ports:

| Direction | Name | Kind | Config/result key |
| --- | --- | --- | --- |
| Input | `smiles_file` | file | `smiles_file` |
| Input | `structure_file` | molecule collection | `structure_file` |
| Output | `protonated_smiles` | molecule collection | `protonated_smi` |
| Output | `protonation_table` | tabular scores | `protonation_csv` |
| Output | `summary` | file | `summary_json` |

File inputs support the workflow's `distribution` settings and pipeline scatter
with explicit `submission`. The coordinator collects one table and one SMILES
file in original input order.

Inspect `results/protonated.smi`, `results/protonation_states.csv`,
`results/summary.json`, and the canonical `results/result_record.json`.
Follow worker activity through `caddforge logs <job-id> --follow`.

The table keeps one row per predicted state and an audit row for every failed
record. `input_index` is the original one-based record position and determines
`input_id`. The original name is kept in `input_name`. Malformed inputs and
engine fallbacks are excluded from the successful SMILES file. Labels such as
`BOTH` describe a site across the selected pH window. Each state's actual
structure and formal charge are shown separately.

By default any failed input fails the job, so a partially protonated library is
not mistaken for a complete one. Set `ignore_failed_inputs: true` to accept
recorded failures; a run where every input fails always fails.

## Compressed inputs

File-based SMILES, SDF, CSV, and TSV inputs may use a trailing `.gz`. This includes nested
cluster-molecule inputs. CADDForge expands wrappers in runtime scratch; plain inputs and native tool
formats remain unchanged.


Standalone distributed Slurm PhESa submissions now retain the PhESa parent identity
and schedule collection directly on Slurm. The CLI returns after all arrays and
the collector are acknowledged; no local completion monitor is needed. Retain the
shared run directory and its owned tasks for pooled alignment references.
