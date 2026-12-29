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

## `admet-ai`

Use **Molecular descriptors → ADMET-AI** in Workbench or run the
[single molecule example](../examples/tools/descriptors-admet-ai.yaml).
The full toolbox includes inference on Python 3.11+. For standalone use run
`python -m pip install 'caddforge-descriptors[admet]'`.
Python 3.10 supports discovery only.

```bash
caddforge run descriptors admet-ai --config descriptors-admet-ai.yaml
```

The example predicts properties for ethanol.

```yaml
smiles: "CCO"
device: auto
batch_size: 64
include_physchem: true
ignore_failed_inputs: true
```

For a library, replace the single SMILES with a CSV input and its column names.

```yaml
smiles_file: compounds.csv
smiles_column: smiles
id_column: compound_id
include_physchem: true
batch_size: 64
device: auto
ignore_failed_inputs: true
```

Choose one of `smiles`, `smiles_list`, `smiles_file` (CSV, TSV, SMI, SMILES,
TXT) or `structure_file` (SDF, SD). Files may be gzip compressed. Headerless
SMILES lines can include a whitespace-separated identifier. SDF titles
supply identifiers. No protonation, desalting or tautomer selection is applied.
Inference runs on a single device. Auto selects CUDA when available and CPU
otherwise. Set `device` to `cpu` or `cuda` to require that device.

```python
from cadd_descriptors import AdmetPredictor

predictor = AdmetPredictor(device="cpu")
table = predictor.predict(["CCO", "CC(=O)O"])
print(table[["smiles", "status", "logP", "hERG"]])
```

The workflow writes `predictions.csv` and `summary.json` under results.
The CSV retains input order and duplicates, with one-based source positions,
IDs, SMILES, status and errors. Failed molecules have blank scores.
All-invalid runs fail. Set `ignore_failed_inputs: false` to fail mixed runs too.
The summary records model hashes, settings, counts, versions and endpoint units.
Each model output averages five predictions. The 31 classification values are
probabilities and the ten regression outputs retain their original scales.
Set `include_physchem: false` to omit the 11 calculated RDKit properties.

The `predictions` port exposes `predictions_csv` as tabular scores. The
`summary` port exposes `summary_json` as a file. In pipelines, bind a SMILES collection to `smiles_file` or an SDF collection
to `structure_file`. Pass the `predictions` output to `filter.tabular`
and filter for `status == ok` before numerical ranking. See the
[example pipeline](../examples/pipelines/admet-filter.yaml).

The [ADMET-AI 2.0.1 archive](https://doi.org/10.5281/zenodo.18728250)
is marked MIT and includes the ten checkpoints without a separate weights
license. The plugin ships the upstream notice and adapted inference code.
DrugBank data, ATC filtering and percentile comparisons are excluded.

### Endpoint reference

| ID | Property | Category | Output |
| --- | --- | --- | --- |
| `molecular_weight` | Molecular Weight | Physicochemical | Dalton |
| `logP` | LogP | Physicochemical | log-ratio |
| `hydrogen_bond_acceptors` | Hydrogen Bond Acceptors | Physicochemical | # |
| `hydrogen_bond_donors` | Hydrogen Bond Donors | Physicochemical | # |
| `Lipinski` | Lipinski Rule of 5 | Physicochemical | # of 4 |
| `QED` | Quantitative Estimate of Druglikeness (QED) | Physicochemical | - |
| `stereo_centers` | Stereo Centers | Physicochemical | # |
| `tpsa` | Topological Polar Surface Area (TPSA) | Physicochemical | Å^2 |
| `PAINS_alert` | PAINS Alert | Physicochemical | # |
| `BRENK_alert` | BRENK Alert | Physicochemical | # |
| `NIH_alert` | NIH Alert | Physicochemical | # |
| `HIA_Hou` | Human Intestinal Absorption | Absorption | Probability |
| `Bioavailability_Ma` | Oral Bioavailability | Absorption | Probability |
| `Solubility_AqSolDB` | Aqueous Solubility | Absorption | log(mol/L) |
| `Lipophilicity_AstraZeneca` | Lipophilicity | Absorption | log-ratio |
| `HydrationFreeEnergy_FreeSolv` | Hydration Free Energy | Absorption | kcal/mol |
| `Caco2_Wang` | Cell Effective Permeability | Absorption | log(10^-6 cm/s) |
| `PAMPA_NCATS` | PAMPA Permeability | Absorption | Probability |
| `Pgp_Broccatelli` | P-glycoprotein Inhibition | Absorption | Probability |
| `BBB_Martins` | Blood-Brain Barrier Penetration | Distribution | Probability |
| `PPBR_AZ` | Plasma Protein Binding Rate | Distribution | % |
| `VDss_Lombardo` | Volume of Distribution at Steady State | Distribution | L/kg |
| `Half_Life_Obach` | Half Life | Excretion | hr |
| `Clearance_Hepatocyte_AZ` | Drug Clearance (Hepatocyte) | Excretion | uL/min/10^6 cells |
| `Clearance_Microsome_AZ` | Drug Clearance (Microsome) | Excretion | uL/min/mg |
| `CYP1A2_Veith` | CYP1A2 Inhibition | Metabolism | Probability |
| `CYP2C19_Veith` | CYP2C19 Inhibition | Metabolism | Probability |
| `CYP2C9_Veith` | CYP2C9 Inhibition | Metabolism | Probability |
| `CYP2D6_Veith` | CYP2D6 Inhibition | Metabolism | Probability |
| `CYP3A4_Veith` | CYP3A4 Inhibition | Metabolism | Probability |
| `CYP2C9_Substrate_CarbonMangels` | CYP2C9 Substrate | Metabolism | Probability |
| `CYP2D6_Substrate_CarbonMangels` | CYP2D6 Substrate | Metabolism | Probability |
| `CYP3A4_Substrate_CarbonMangels` | CYP3A4 Substrate | Metabolism | Probability |
| `hERG` | hERG Blocking | Toxicity | Probability |
| `ClinTox` | Clinical Toxicity | Toxicity | Probability |
| `AMES` | Mutagenicity | Toxicity | Probability |
| `DILI` | Drug Induced Liver Injury | Toxicity | Probability |
| `Carcinogens_Lagunin` | Carcinogenicity | Toxicity | Probability |
| `LD50_Zhu` | Acute Toxicity LD50 | Toxicity | log(1/(mol/kg)) |
| `Skin_Reaction` | Skin Reaction | Toxicity | Probability |
| `NR-AR` | Androgen Receptor (Full Length) | Toxicity | Probability |
| `NR-AR-LBD` | Androgen Receptor (Ligand Binding Domain) | Toxicity | Probability |
| `NR-AhR` | Aryl Hydrocarbon Receptor | Toxicity | Probability |
| `NR-Aromatase` | Aromatase | Toxicity | Probability |
| `NR-ER` | Estrogen Receptor (Full Length) | Toxicity | Probability |
| `NR-ER-LBD` | Estrogen Receptor (Ligand Binding Domain) | Toxicity | Probability |
| `NR-PPAR-gamma` | Peroxisome Proliferator-Activated Receptor Gamma | Toxicity | Probability |
| `SR-ARE` | Nuclear Factor (Erythroid-Derived 2)-Like 2/Antioxidant Responsive Element | Toxicity | Probability |
| `SR-ATAD5` | ATPase Family AAA Domain-Containing Protein 5 (ATAD5) | Toxicity | Probability |
| `SR-HSE` | Heat Shock Factor Response Element | Toxicity | Probability |
| `SR-MMP` | Mitochondrial Membrane Potential | Toxicity | Probability |
| `SR-p53` | Tumor Protein p53 | Toxicity | Probability |

## `ani-psa`

Computes ANI-weighted 3D polar surface area values from one molecule or a batch.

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
