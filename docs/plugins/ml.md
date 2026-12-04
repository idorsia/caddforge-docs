# ML Plugin

Package: `caddforge-ml`

!!! info "Public source tag"
    This page describes `caddforge-ml==0.5.0` in the candidate component set.
    Published on PyPI; see the [version matrix](version-matrix.md).

The ML plugin exposes model training, prediction, dimensionality reduction, model sweeps, and
classifier threshold exploration workflows.

## Requirements and example status

The [example library](../examples/index.md) provides downloadable configuration
templates for every workflow on this page, plus a shared Python runner. File paths
refer to inputs you must prepare; these are not bundled research datasets. Schema
validation does not establish scientific validity or engine availability. See the
[version matrix](version-matrix.md) for release tags and publication status.

## `simple-gp`

Trains and predicts with a simple Gaussian process regression workflow.

CLI:

```bash
caddforge run ml simple-gp --config simple_gp.yaml
```

YAML:

```yaml
train_path: data/train.csv
target_column: y
feature_columns: [f1, f2, f3]
smiles_column: smiles
ignore_columns: [id, comment]
fingerprint_types: [morgan, atompair, featmorgan]
kernel: tanimoto
noise: 0.05
test_path: data/test.csv
save_report: true
log_targets: false
generate_scatter_plot: true
scatter_filename: gp_scatter.html
mode: train
model_path: simple_gp_model.joblib
id_column: id
```

Python:

```python
from caddforge.core.execution import load_result_for_job, submit_workflow
from caddforge.plugins import get_tool

spec = get_tool("ml", "simple-gp")
cfg = spec.config_cls(train_path="data/train.csv", target_column="y", test_path="data/test.csv")
workflow = spec.workflow_cls(cfg)
job = submit_workflow(
    workflow, cfg, backend_name=cfg.backend,
    input_ports=tuple(getattr(spec.plugin, "input_ports", ())),
)
result = load_result_for_job(job)
if result is not None:
    print(result.metrics)
```

Outputs to inspect: `results/predictions.csv`, `results/results.json`,
`results/result_record.json`.

## `pca`

Runs principal component analysis over configured feature columns.

CLI:

```bash
caddforge run ml pca --config pca.yaml
```

YAML:

```yaml
data_path: data/features.csv
feature_columns: [f1, f2, f3]
ignore_columns: [id]
n_components: 5
standardize: true
drop_missing_rows: true
scores_filename: pca_scores.csv
components_filename: pca_components.csv
results_filename: results.json
```

Python:

```python
from caddforge.core.execution import load_result_for_job, submit_workflow
from caddforge.plugins import get_tool

spec = get_tool("ml", "pca")
cfg = spec.config_cls(data_path="data/features.csv", n_components=5, backend="local")
workflow = spec.workflow_cls(cfg)
job = submit_workflow(
    workflow, cfg, backend_name=cfg.backend,
    input_ports=tuple(getattr(spec.plugin, "input_ports", ())),
)
result = load_result_for_job(job)
if result is not None:
    print(result.metrics)
```

Outputs to inspect: `results/pca_scores.csv`, `results/pca_components.csv`,
`results/results.json`.

## `model-zoo`

Runs a scikit-learn model from the model registry for regression or classification.

CLI:

```bash
caddforge run ml model-zoo --config model_zoo.yaml
```

YAML:

```yaml
train_path: data/train.csv
target_column: y
feature_columns: [f1, f2]
model_name: random_forest
task: regression
test_size: 0.2
random_state: 123
standardize_targets: false
target_transform: none
positive_class: 1
predictions_filename: predictions.csv
results_filename: results.json
metrics_filename: metrics.json
mode: train
model_path: artifacts/model.joblib
```

Python:

```python
from caddforge.core.execution import load_result_for_job, submit_workflow
from caddforge.plugins import get_tool

spec = get_tool("ml", "model-zoo")
cfg = spec.config_cls(
    train_path="data/train.csv",
    target_column="y",
    model_name="random_forest",
    task="regression",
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

Outputs to inspect: `results/predictions.csv`, `results/metrics.json`,
`results/results.json`, `artifacts/model.joblib`.

## `model-factory`

Runs multiple model-zoo training jobs against the same data and aggregates metrics, uncertainty
diagnostics, confusion summaries, and model artifacts. Predict-only execution is provided by
`model-zoo`, not by the factory.

CLI:

```bash
caddforge run ml model-factory --config model_factory.yaml
```

YAML:

```yaml
train_path: data/train.csv
target_column: y
task: regression
feature_columns: [f1, f2]
ignore_columns: [compound_id, measured_at]
test_path: null
smiles_column: smiles
fingerprint_types: [morgan, atompair, featmorgan]
fp_bits: 2048
fp_radius: 2
fp_use_chirality: true
model_names: [ridge, random_forest, xgboost]
model_params:
  random_forest:
    n_estimators: 500
    random_state: 123
calibrate: false
calibrate_method: sigmoid
test_size: 0.2
random_state: 123
predictions_filename: predictions.csv
results_filename: results.json
metrics_filename: metrics.json
id_column: compound_id
classification_thresholds: null
time_column: measured_at
standardize_targets: false
positive_class: null
target_transform: none
drop_non_positive_targets: true
# log_targets: false  # deprecated alias for target_transform: log
```

Set `task` explicitly when possible. With an explicit task and no `model_names`, the factory runs
all compatible registry models. If both values are omitted, the factory attempts every registered
model and each subrun infers its own task, so incompatible model/task combinations can be included.

### Model-factory configuration

These are all options defined by `ModelFactoryConfig`. Shared options inherited from the core,
including `backend`, `run_directory`, `registry_path`, `job_name`, result export, and Slurm
settings, are described in [Configuration](../core/configuration.md).

| Option | Type and default | Description |
| --- | --- | --- |
| `train_path` | path, required | Training CSV containing the target and every configured training column. |
| `target_column` | string, required | Column to predict. Numeric values are required for regression and threshold-binned classification. |
| `task` | `regression`, `classification`, or `null`; default `null` | Task passed to every model-zoo subrun. If omitted, a subrun infers classification for thresholded or non-numeric targets and regression otherwise. An explicit value also filters automatic model selection. |
| `feature_columns` | list of strings or `null`; default `null` | Numeric features. When omitted, all columns except the target, SMILES column, and ignored columns are selected. They are concatenated with fingerprints when SMILES are also configured. |
| `ignore_columns` | list of strings; default `[]` | Excludes columns from automatic feature selection only. It does not alter explicit `feature_columns`. |
| `test_path` | path or `null`; default `null` | External evaluation CSV. When present, all training rows are fitted; otherwise the training CSV is split into fit and holdout sets. |
| `smiles_column` | string or `null`; default `null` | SMILES column from which RDKit fingerprints are generated. Fingerprints can supplement or replace tabular features. |
| `fingerprint_types` | list of strings; default `[morgan, atompair, featmorgan]` | Fingerprints concatenated per molecule. Supported values: `morgan`, `atompair`, and `featmorgan`. Used only when `smiles_column` is set. |
| `fp_bits` | integer; default `2048` | Number of bits per fingerprint type. Total fingerprint width is `fp_bits` multiplied by the number of types. |
| `fp_radius` | integer; default `2` | Radius for Morgan and feature-Morgan fingerprints. |
| `fp_use_chirality` | boolean; default `true` | Include chirality in fingerprint generation. |
| `model_names` | list of strings or `null`; default `null` | Registry models to run. Valid values are `ridge`, `lasso`, `elasticnet`, `bayesian_ridge`, `logistic_regression`, `random_forest`, `extra_trees`, `svm`, `knn`, `gaussian_process`, and `xgboost`. With an explicit task, `null` selects every compatible model. |
| `model_params` | mapping; default `{}` | Estimator keyword arguments keyed by model name. Each nested mapping is passed directly to the corresponding scikit-learn or XGBoost constructor. |
| `calibrate` | boolean; default `false` | For classification, calibrate probabilities with three-fold `CalibratedClassifierCV`. Ignored for regression. |
| `calibrate_method` | `sigmoid` or `isotonic`; default `sigmoid` | Probability calibration method used when calibration is enabled. |
| `test_size` | float from `0.0` to `0.9`; default `0.2` | Holdout fraction when `test_path` is absent; use a positive value when a holdout is required. Splitting is chronological with `time_column`; otherwise it is random and classification is stratified when possible. |
| `random_state` | integer; default `123` | Seed for the random holdout split. Estimator seeds must be set separately in `model_params`. |
| `predictions_filename` | string; default `predictions.csv` | Predictions filename in each model subrun's `results/` directory. |
| `results_filename` | string; default `results.json` | Model-zoo summary filename in each model subrun's `results/` directory. |
| `metrics_filename` | string; default `metrics.json` | Metrics filename in each model subrun's `results/` directory. |
| `id_column` | string or `null`; default `null` | Column copied to per-model predictions as `id`; row indices are used when omitted. |
| `classification_thresholds` | list of floats or `null`; default `null` | Sorted boundaries used with classification to bin a continuous target using `numpy.digitize`. N thresholds produce N+1 integer classes. Factory confusion summaries require a binary outcome. |
| `time_column` | string or `null`; default `null` | Datetime-like column for chronological splitting when no external test CSV is supplied. The newest holdout fraction is evaluated. |
| `standardize_targets` | boolean; default `false` | Regression only. Standardizes the target after any transform, then reverses standardization and transformation for predictions and metrics. |
| `positive_class` | integer or `null`; default `null` | Positive label for binary probability and confusion diagnostics. Subruns prefer class `1`, then the highest class, when omitted; factory confusion summaries default to `1`. |
| `log_targets` | boolean; default `false` | Deprecated alias for `target_transform: log`. It cannot be combined with a non-`none` target transform. |
| `target_transform` | `none`, `log`, or `log1p`; default `none` | Regression-only transform applied before optional standardization and inverted for outputs. `log` requires targets greater than zero; `log1p` requires targets greater than -1. |
| `drop_non_positive_targets` | boolean; default `true` | Drops targets invalid for the selected log transform. If false, invalid targets cause the run to fail. |

Model compatibility:

| Task | Models |
| --- | --- |
| Regression only | `ridge`, `lasso`, `elasticnet`, `bayesian_ridge`, `gaussian_process` |
| Classification only | `logistic_regression` |
| Regression and classification | `random_forest`, `extra_trees`, `svm`, `knn`, `xgboost` |

Python:

```python
from caddforge.core.execution import load_result_for_job, submit_workflow
from caddforge.plugins import get_tool

spec = get_tool("ml", "model-factory")
cfg = spec.config_cls(
    train_path="data/train.csv",
    target_column="y",
    task="regression",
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

Outputs to inspect:

- `results/summary.csv` and `results/summary.json`: one row per model with prefixed metrics,
  optional uncertainty-to-error correlation, and binary confusion values. Regression summaries
  also include OLS slope, intercept, R2, and RMSE diagnostics.
- `<model-name>/`: complete model-zoo subruns with predictions, metrics, results, logs, and model
  bundles.
- `artifacts/<model-name>_model.joblib`: pooled copies of generated model bundles.
- `results/result_record.json`: canonical result exposing `summary_csv`, `summary_json`, and `log`
  paths.

## `explore-classifier`

Launches an interactive Streamlit UI for classifier threshold exploration.

CLI:

```bash
caddforge run ml explore-classifier --config explore_classifier.yaml
```

YAML:

```yaml
job_id: existing_model_job_id
run_base: runs
model_name: random_forest
positive_class: 1
```

Python:

```python
from caddforge.core.execution import load_result_for_job, submit_workflow
from caddforge.plugins import get_tool

spec = get_tool("ml", "explore-classifier")
cfg = spec.config_cls(
    job_id="existing_model_job_id",
    run_base="runs",
    model_name="random_forest",
    backend="local",
)
workflow = spec.workflow_cls(cfg)
job = submit_workflow(
    workflow, cfg, backend_name=cfg.backend,
    input_ports=tuple(getattr(spec.plugin, "input_ports", ())),
)
result = load_result_for_job(job)
if result is not None:
    print(result.status.value)
```

Outputs to inspect: Streamlit UI session, saved threshold JSON under `artifacts/`, updated model
artifact when possible.

## `annalog`

Install the ANNalog runtime with `python -m pip install "caddforge-ml[annalog]==0.5.0"`.

Generates medicinal-chemistry analogues of one or more seed molecules with the
[ANNalog](https://github.com/DVNecromancer/ANNalog) SMILES-to-SMILES transformer,
then filters them into a reviewed report.

**Unreleased source.** CADDForge defines three target modes for this
workflow: `close`, `balanced`, and `exploratory`. Each uses a CADDForge
portfolio of generator settings and requires an exact match to the mapped
structural category.
Close covers small decorations, including positional walks and aromatic C/N
changes. Balanced covers larger peripheral edits and localized ring changes.
Exploratory permits core topology and drawn net-charge changes subject to
retention and edit limits. See the `closeness` block in
`caddforge show-config ml annalog` for the limits and score options.
Set `closeness.enforce: false` for a report-only sweep.

For FEP-focused design, set `closeness.strategy: lomap`. This uses standard
LOMAP score bands of 0.72 and 0.40 by default. A zero score is vetoed and the
chosen mode still needs an exact band match. CADDForge bypasses its mapped
retention, ring and edit limits for this strategy. The worker needs LOMAP and
GUFE.

| Mode | Starting profiles in order | Reserve profiles in order | Starting width |
| --- | --- | --- | ---: |
| Close | 90% BF-beam, 85% beam | 75% beam, 50% beam | 2× target |
| Balanced | 65% beam, 75% beam | 90% BF-beam, 55% beam | 4× target |
| Exploratory | Prefix-free sampling at temperature 1.5 with randomized SMILES, 30% sampling at temperature 1.2, 75% beam | 50% beam | 1.3× target |

Percentages are nominal frozen SMILES prefixes. Starting width is capped by
`targets.max_generation_number`. The workflow stops at the exact target in
strict mode or once it reaches the configured minimum fraction in non-strict
mode.

`generation.prefix_fraction` sets the fraction of each seed's SMILES to
freeze, subject to `prefix_min_free`. With randomized SMILES encodings,
different parts of the same seed can remain fixed in different decoding passes.
The seed-relative size window filters truncated and oversized candidates.

CLI:

```bash
caddforge show-config ml annalog              # full config example
caddforge run ml annalog --config annalog.yaml
```

YAML:

```yaml
input_smiles: "CC(C)Cc1ccc(cc1)C(C)C(=O)O"   # or input_path: seeds.smi
mode: balanced

targets:
  target_molecules: 100
  strict: false            # true = reach exactly target_molecules or fail the seed
  min_fraction: 0.8        # non-strict runs may stop at 80 of a 100 target
  max_rounds: 5
  seeds: [42]

exclude:
  path: null               # optional .smi/.csv/.tsv of structures to suppress

closeness:
  strategy: mapped

size:
  enforce: true
  min_absolute_delta: 3
  min_heavy_atoms: 6         # absolute artifact bounds; survive physchem.enabled: false
  max_heavy_atoms: 70

physchem:
  enabled: true              # false skips descriptors and physchem gating entirely

checks:
  enabled: true
  database: chembl         # chembl (literature) | surechembl (patent precedent)

output:
  table_format: tsv
  include_seed_column: false
  write_sdf: false
```

### Compute budget

`generation.num_workers` defaults to `0`, which uses the Slurm CPU
allocation or one CPU in an unallocated local run. Explicit worker counts
must fit within the Slurm allocation.

Beam search scales with cores (width 200: 120 s on one core, 53 s on four,
34 s on 36). Sampling does not, because ANNalog's sampling decoder is a
sequential Python loop, so throughput across many seeds comes from running jobs
side by side with a modest budget each.

Python:

```python
from caddforge.core.execution import load_result_for_job, submit_workflow
from caddforge.plugins import get_tool

spec = get_tool("ml", "annalog")
cfg = spec.config_cls(
    input_smiles="CC(C)Cc1ccc(cc1)C(C)C(=O)O",
    mode="balanced",
    targets={"target_molecules": 50},
    backend="local",
)
workflow = spec.workflow_cls(cfg)
job = submit_workflow(
    workflow, cfg, backend_name=cfg.backend,
    input_ports=tuple(getattr(spec.plugin, "input_ports", ())),
)
result = load_result_for_job(job)
if result is not None:
    print(result.metrics["accepted"])
```

Outputs to inspect under `results/`: `analogs.tsv` (one accepted molecule per row
with structural edit category, descriptors, check columns and `mpo_score`), `analogs.smi`, an
optional `analogs.sdf`, `rejected.tsv` with a `reason` column, plus
`annalog_summary.json`, `resolved_config.json` and `result_record.json`.

Accepted molecules are also saved in `partials/analogs-*.smi` under the job
directory during generation. After a timeout or cancellation, use this file to
recover the last saved set. A strict target shortfall after all rounds still
produces the regular output files.

### Filtering funnel

Stages run cheap to expensive and short-circuit on the first rejection, so the
costly scoring and database lookups only see molecules that already passed the
trivial filters:

```
parse → canonicalize → drop seed echo → deduplicate → exclude list
  → seed-relative size window → descriptors and hard limits
  → structural closeness category → severe alerts → ChEMBL precedent checks
  → MPO aggregate vs pass_threshold
```

Canonicalization is required for correctness rather than cosmetic: ANNalog emits
raw decoder output, its beam decoders do not deduplicate at all, and its sampling
decoder deduplicates only on token sequences, so the unique count and the
exclude-list match both depend on a canonical form.

### Small batches

A CPU is usually sufficient for batches of about 100 accepted molecules per
seed, and it can be practical for 500–1,000 depending on the seed and profile.
Use `targets.strict: true` when a small batch needs an exact count. For many
independent seeds, CPU jobs can run in parallel with a modest core allocation.

### Large campaigns

For several thousand accepted analogues per seed, use a CUDA-capable GPU if
available. On SLURM, request a GPU and set `generation.device: cuda`.
Structural matching and other filters still use CPU cores.

Plan on roughly **4,000–6,000 accepted molecules per seed** as a starting
estimate for Balanced mode. In the initial 10,000-target runs, later rounds
often added only a few hundred new molecules as duplicates and out-of-mode
structures accumulated. Expect diminishing returns around **6,000** on seeds
that reach it. The point where yield slows varies by seed and profile, and
10,000 is a stretch target.

Completed single-seed Balanced runs on drug-like compounds targeted 10,000
molecules on an RTX 2080 Ti. They took about **1¼–5 hours** and yielded about
**4,500–6,700** accepted molecules. More demanding seeds can take six hours
or longer. ANNalog requests unlimited SLURM wall time by default
(`slurm_time: "0"`). On a cluster that requires a limit, set `slurm_time`
to a value the partition permits. For a 10,000-target run, allow **10 hours
or more** if available. Set `slurm_time: null` to use the partition default.
Actual time depends on the seed, generation profiles, GPU and CPU allocation.
More wall time gives the configured rounds time to finish. The round budget
and acceptance yield still determine how many molecules the job returns.

Use `targets.strict: false` for large campaigns so the job can return a
smaller usable set. Set `targets.min_fraction` to the fraction you are
comfortable stopping at. See the accepted count
and stop reason in the results, and use the partial SMILES file after an
interruption.

### Convergence and escalation

`strict: false` lets a run stop once `min_fraction` of the target is reached.
`strict: true` keeps generating until the exact target is met and fails the seed
with an actionable message if it cannot be.

Rounds advance through the mode's generation profiles at the same width. Once
the portfolio cycles, the workflow increases the width by `escalation_growth`
up to `max_generation_number`. The stall guard stops a seed after
`max_stalled_rounds` consecutive rounds without new accepted molecules.

### Physicochemical scoring

The default profile is Lipinski's rule of five plus Veber's rules, with soft
desirability ramps (`linear`, `hump`, `step`) and deliberately looser hard limits
so the region just past a guideline is scored down rather than vetoed. A
hard-limit violation or a missing required property forces a score of 0 and a
fail; otherwise the weighted aggregate is compared to `pass_threshold`.

`heavy_atoms` carries hard limits but no desirability term: molecular weight
already represents size in the aggregate, so a second size term would
double-count it. Overriding a single `physchem` key in YAML keeps the rest of
the default profile.

### Check gating

`chembl-gen-check` reports whether a structure's scaffold, generic skeleton and
ring systems already appear in ChEMBL or SureChEMBL, counts ChEMBL structural
alerts, and runs LACAN to flag bonds with essentially no database precedent. Note
the polarity of precedent checks. `True` means the feature is already present.
Exploratory mode also reports the inverse as a novelty label.

| Mode | Scaffold | Skeleton | Ring systems | Severe alerts | Alert count | LACAN |
| --- | --- | --- | --- | --- | --- | --- |
| Close | report | report | soft_gate | soft_gate | report | soft_gate |
| Balanced | report | report | report | soft_gate | soft_gate | flag |
| Exploratory | novelty_label | novelty_label | report | report | report | report |

Mode defaults use report, flag, novelty label and soft scoring actions for
these checks. An explicit `gate` action makes the selected check a hard veto.

`check_structural_alerts` returns only a count and cannot say which alerts fired,
so the severe-alert check is a separate RDKit `FilterCatalog`
(`checks.severe_alert_catalogs` plus `checks.severe_alert_smarts`) while the count
remains a reported or softly scored column.

Severe alerts are assessed **relative to the seed**: three of five marketed drugs
tested carry PAINS/BRENK alerts themselves, and a close analogue inherits them.
`severe_alerts` reports only newly introduced alerts and is the value that scores
and gates; `severe_alerts_total` and `severe_alerts_inherited` are reported
alongside. A second copy of an inherited alert counts as new.

To design an inherited alert *out*, set `checks.severe_alerts_mode: absolute`,
which counts every alert on the molecule rather than only the new ones. Paired
with `severe_alerts: soft_gate` it ranks analogues that removed the alert above
those that kept it; with `gate` it requires removal.

Every gating decision becomes a term in the single MPO profile — `gate` as a hard
limit, `soft_gate` as a weighted desirability term — so one precedence rule
governs every veto. A check that cannot be evaluated while it is gating produces
the dedicated `check_unavailable` reason instead of silently passing.

For distributed seed files, use `distribution` with `by: input_path`, or
pipeline `scatter` with an explicit `submission: individual` and chunk size.
Slurm also supports `submission: array`. Distributed runs use per-seed
deduplication and the derived per-seed MCS budget. Seed identifiers and the
configured CSV or TSV format survive collection.

### Pipeline use

The table is TSV by default and `filter.tabular` does not infer the delimiter, so
a downstream stage must pass it. Group by `seed_id` before selecting, otherwise
the result is the globally best molecules across all seeds rather than the best
per seed:

```yaml
stages:
  - id: generate
    tool: ml/annalog
    config: annalog.yaml
    inputs:
      seeds: prepare.molecules

  - id: best_per_seed
    type: filter.tabular
    inputs:
      table: generate.analogs_table
    config:
      input_delimiter: "\t"
      sort_by: mpo_score
      ascending: false
      group_by: seed_id
      top_n_per_group: 5
```

## Compressed inputs

Training, test, and PCA CSV inputs may be supplied as `.csv.gz`. They are expanded only at runtime,
and saved configurations retain the compressed source paths.
