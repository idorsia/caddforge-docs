# Fold Plugin

Package: `caddforge-fold` (import `cadd_fold`), **unreleased development pilot**.

Protein–ligand cofolding (Cofoldia). The pilot provides `fold/databases` (database
and parameter provisioning), `fold/colabfold-search` (cached local MSAs),
`fold/predict` with one engine (OpenFold3 0.5.1 with OpenBind-0 parameters) and the
campaign workflow `fold/cofoldia` (MSA → prediction → clustering → GNINA →
clustering). Minimization of the final hypotheses is planned; see the
[version matrix](version-matrix.md#unreleased-cofoldia-development) for status.

Cofolding outputs are structural hypotheses. Native confidences are engine-specific
and are not binding affinities; they are never averaged across engines.

## `databases`

Download, verify, install and activate the ColabFold MMseqs2 search databases and
model parameters. This is an online provisioning action for public reference data;
it never receives sequences, ligands or experiment inputs.

### Catalogue

The package ships a catalogue; `show-config` lists its newest versions, and
"latest" never means an online lookup at runtime.

| Name | Version | Archive | Installation |
| --- | --- | --- | --- |
| `uniref30` | `2601` (default) | `uniref30_2601.db.tar.gz`, 143 GB | Prebuilt, padded (CPU and GPU search); taxonomy mapping converted to binary |
| `colabfold_envdb` | `2023` (default) | `colabfold_envdb_2023.tar.gz`, 186 GB | Prebuilt MMseqs2 database `colabfold_envdb_2023` (no `_db` suffix); extraction only |
| `pdb100` | `230517` (off) | FASTA (28 MB) and Foldseek A3M archive (19 GB) | `createdb` + `makepaddedseqdb`; template database |
| `openfold3_weights` | `of3-ob-2025-06-30-174k` (off) | 2.3 GB | Pinned SHA-256 verified |
| `uniref30` / `colabfold_envdb` | `2302` / `202108` | | Previous defaults, kept for regression comparisons |

ColabFold publishes no checksums. Sizes are checked against the catalogue, and
SHA-256 is computed once after download and recorded in a `<archive>.sha256`
sidecar and `<archive>.download.json`. Licence fields are recorded for review and
are not legal advice; the environmental database aggregates resources with their
own terms.

### Configuration

```bash
caddforge show-config fold databases > databases.yaml
caddforge run fold databases --config databases.yaml
```

```yaml
archive_dir: /path/to/colabfold/archives          # archives, kept permanently
databases_dir: /path/to/colabfold/databases       # installed versions + active.json
work_dirs:                                        # MMseqs2 temporary files, tried in order
  - /path/to/local_scratch/cadd_fold_work
  - /path/to/shared_tmp/cadd_fold_work
colabfold_env_pack_path: /path/to/envs/cadd-fold-colabfold-1.6.3.tar.gz
databases:
  - {name: uniref30, version: "2601"}
  - {name: colabfold_envdb, version: "2023"}
  - {name: pdb100, version: "230517", enabled: false}
  - {name: openfold3_weights, version: of3-ob-2025-06-30-174k, enabled: false}
activate: true
keep_archives: true
dry_run: false
download: {connections: 8, segment_mib: 1024}
```

- `gpu_compatible: true` (default) requires the padded layout used by MMseqs2-GPU,
  read from the database's `.dbtype` flag; prebuilt databases without it fail
  unless set to `false`. FASTA databases are padded when true.
- `index`: `none` (default; search without precomputed index), `cpu` (k-mer index,
  large) or `gpu` (`--split 1 --index-subset 10`).
- Custom entries outside the catalogue set `url`, `recipe`
  (`mmseqs_prebuilt`, `mmseqs_fasta`, `file`), `role`, `db_name` and optionally
  `size_bytes` and `sha256`.
- `${VAR}` and `~` are expanded in paths. `dry_run: true` reports local archives,
  upstream availability and size, free space and the active versions without
  downloading.
- The `colabfold` environment pack (`envs/colabfold-1.6.3/build.sh`) contains
  `colabfold==1.6.3` without AlphaFold/JAX extras, `pigz` and the official MMseqs2
  `20-ae60e` GPU build (CUDA 12, verified release digest). It also runs CPU
  searches. MMseqs2-GPU requires Turing or newer GPUs; Pascal (for example the
  Quadro P5000) and Volta are not supported.

```python
from cadd_fold.databases import DatabasesConfig, DatabasesWorkflow

workflow = DatabasesWorkflow(DatabasesConfig.from_yaml("databases.yaml"))
job = workflow.prepare_job()
print(workflow.run(job).metrics)
```

### Installation and activation

Each entry is installed independently; a failure is reported and the next entry
continues. Downloads use parallel ranged connections and resume at segment
granularity from `<archive>.part`/`.part.json`. Archives are extracted with
streamed byte progress directly into `databases_dir/.staging/<name>_<version>/`,
restoring no ownership, permissions or timestamps (safe on CIFS/SMB). Extraction
stops before a volume drops below `free_space_reserve_gib`. Temporary MMseqs2 files
use the first usable `work_dirs` entry; when a step runs out of space, the next is
tried.

After verification (database components, `.dbtype` and GPU flag), the tool writes
`install_manifest.json` and a `READY` marker holding its SHA-256, then renames the
staging directory to `databases_dir/<name>_<version>/`. Readers therefore never
see a partial installation. `active.json` is replaced atomically and names, per
database alias, the active version, MMseqs2 database name, GPU compatibility and
manifest digest; this digest identifies the database in MSA cache keys and
provenance. A failed installation leaves the active version unchanged and retains
the staging area, so a rerun resumes; completed extraction, FASTA build and index
steps are marked and not repeated. An archive that fails decompression or tar
integrity checks is moved aside as `<archive>.corrupt-<timestamp>` together with its
checksum records and downloaded again on the next run. Locks are exclusive lock
files (CIFS mounts with `nobrl` do not propagate `flock`) with a lease: holders
refresh a heartbeat every minute, and a lock whose heartbeat is older than 15
minutes (for example after a Slurm time limit or `scancel`) is reclaimed by any
host; a lock of a dead process on the same host is reclaimed immediately.

### Outputs to inspect

- `results/databases/install_report.json` (port `install_report`): per entry
  `installed`, `present` or `failed`, archive digests and the resulting
  `active.json`.
- `databases_dir/active.json` (port `active_databases`).
- `databases_dir/<name>_<version>/install_manifest.json`: catalogue entry, archive
  digests, MMseqs2 version, file sizes and installed bytes.
- `logs/databases/`: tar and MMseqs2 logs; progress with measured ETAs through
  `caddforge logs <job-id> --follow`.

## `colabfold-search`

Compute per-chain MSAs with ColabFold's MMseqs2 search: an unpaired MSA for every
distinct chain sequence and, for queries with several distinct entities, paired
MSAs. Ligand information is never part of a query.

### Configuration

```bash
caddforge show-config fold colabfold-search > search.yaml
caddforge run fold colabfold-search --config search.yaml
```

```yaml
queries:
  - name: receptor
    chains:
      - {chain_ids: [A], sequence: MKTAYIAKQRQISFVKSHFSRQLEERLGLIEVQAPILSRVGDGTQDNLSGAEKAVQ}
msa:
  mode: local            # local | server
  server_url: null       # server mode only
databases_dir: /path/to/colabfold/databases
databases:
  uniref: {name: uniref30, version: null}              # null: active version
  environmental: {name: colabfold_envdb, version: null}
search:
  use_env: true
  filter: true
  filter_paired: false
  pairing_strategy: greedy      # greedy | complete
  prefilter_mode: 0             # CPU search only
  sensitivity: 8.0              # CPU search only
  gpu: false                    # MMseqs2-GPU; Turing or newer, padded databases
  db_load_mode: 0
colabfold_env_pack_path: /path/to/envs/cadd-fold-colabfold-1.6.3.tar.gz
msa_cache_dir: /path/to/colabfold/msa_cache
```

- Defaults are those of `colabfold_search` 1.6.3, which this tool calls through a
  small driver in the environment pack. Unlike the CLI, it writes one A3M per
  sequence (NUL separators removed) and validates that its first record is the
  query sequence.
- Each sequence is searched once, even if it appears in several queries. Chains
  with identical sequences are one entry with several `chain_ids`.
- Databases are resolved from `active.json` (or a pinned `version`) at submission;
  workers search exactly the reviewed installations and require the same
  installation manifest digests, even if another version is activated meanwhile.
  The UniRef and environmental databases must both have a precomputed index or
  both have none (ColabFold selects index suffixes for all databases at once).
- `msa.mode: server` sends the protein sequences to `msa.server_url` (https; plain
  http only with `msa.allow_insecure_http: true`); there is no default endpoint
  and `show-config` never fills it in. Paired requests use UniRef only, as in
  local mode. The job log warns, and the manifest records the destination and the
  SHA-256 of every disclosed sequence. The user is responsible for what is sent.
- With `search.gpu: true` both databases must be GPU-compatible (see
  [`databases`](#databases)); ColabFold then uses the ungapped prefilter at maximum
  sensitivity, so `prefilter_mode` and `sensitivity` do not apply.
- Put the databases on fast local storage of the search node with plenty of RAM.
  The expansion and realignment steps read the 183 GB UniRef `_seq` and the
  environmental database randomly; from a CIFS share on a 156 GB workstation, one
  monomer, one two-chain complex (3 sequences) took 8 h 21 min on 32 CPU threads
  (2026-12-03). The GPU only accelerates the prefilter.

```python
from cadd_fold.colabfold import ColabFoldSearchConfig, ColabFoldSearchWorkflow

workflow = ColabFoldSearchWorkflow(ColabFoldSearchConfig.from_yaml("search.yaml"))
job = workflow.prepare_job()
print(workflow.run(job).paths["msa_manifest"])
```

### MSA cache

Entries are immutable and content-addressed. Unpaired keys hash the sequence, the
pipeline and ColabFold/MMseqs2 versions, the database entry ids and manifest
digests, and every setting that changes alignments (threads and load mode do not).
Paired keys hash the entity sequences in canonical (digest) order with the UniRef
identity and pairing settings; materialization maps the canonical slots back to the
query's chains. Server-mode keys include the server URL and are never mixed with
local results.

Publication copies verified files into a temporary directory, writes `entry.json`
with file digests and a `READY` marker, and renames the directory into place; a
corrupt committed entry is an error, never a silent miss. A job holds leased lock
files (see [`databases`](#installation-and-activation)) for the keys it computes;
other jobs wait up to `lock_wait_minutes`, counted from when they start waiting,
for those keys. A fully cached request runs no search. With
`msa_cache_dir: null`, every run searches.

### Outputs to inspect

Under `results/colabfold_search/`:

- `msa_manifest.json` (port `msa_manifest`): per query and chain the sequence and
  its SHA-256, `unpaired_msa`, `paired_msa` (heteromers), their digests, cache keys
  and paired slot, plus the database identities, producer versions and settings.
  Bind it to `fold/predict`'s `msa_manifest` input.
- `msas/<query>/<chain ids>.unpaired.a3m` and `.paired.a3m` (port `msas_dir`).
- `logs/colabfold_*.log`: driver and MMseqs2 output (`caddforge logs --follow`).
  MMseqs2 reports no measurable progress, so the stage has no ETA.

## `predict`

Cofold one receptor with every microstate of a prepared ligand library. All
microstates are predicted in one engine invocation, so the model is loaded once.

### Requirements

- A verified engine environment pack per engine: a conda-pack archive with its
  `.sha256` sidecar, created by `caddforge pack-env`. The package ships the pinned
  spec and build script under `envs/openfold3-0.5.1/`. Packs are unpacked into a
  node-local cache shared with the Slurm worker-environment cache.
- Model parameters (`checkpoint_path`), for example
  `of3-ob-2025-06-30-174k.pt` (OpenBind-0, Apache-2.0).
- A precomputed unpaired A3M per protein chain whose first record is the declared
  chain sequence, given per chain in `protein_chains[].unpaired_msa_path` or
  supplied by an `msa_manifest_path` from [`colabfold-search`](#colabfold-search)
  (pipeline input port `msa_manifest`). Without MSAs, set
  `msa.on_missing: single_sequence` explicitly; accuracy is usually much lower.
- A GPU allocation for prediction, set through `sbatch_options`.
- For Slurm: a worker environment pack containing `caddforge-fold`
  (`slurm_env_pack_path`), inputs readable from the compute nodes and a
  `run_directory` on shared storage. Engine packs and checkpoints are staged into
  the node-local cache on first use and reused afterwards.

### Configuration

```bash
caddforge show-config fold predict > predict.yaml
caddforge run fold predict --config predict.yaml --backend slurm
```

```yaml
protein_chains:
  - chain_ids: [A]
    sequence: MKTAYIAKQRQISFVKSHFSRQLEERLGLIEVQAPILSRVGDGTQDNLSGAEKAVQ
    unpaired_msa_path: msas/receptor_A.a3m
ligands_path: ligands.sdf
pocket_residues: ["A:12", "A:15"]
engines:
  - engine: openfold3
    env_pack_path: /path/to/cadd-fold-openfold3-0.5.1.tar.gz
    checkpoint_path: /path/to/of3-ob-2025-06-30-174k.pt
    seeds: [42, 43]
    diffusion_samples: 5
    use_pocket_constraint: true
backend: slurm
slurm_partition: gpu
sbatch_options: ["--gres=gpu:1"]
```

- `ligands_path` is authoritative for chemistry. Each record is one microstate;
  identifiers come from the record title or `ligand_id_property`. Engines receive
  an isomeric SMILES derived from the record.
- `pocket_residues` uses one-based positions in the declared sequence and becomes
  an OpenFold3 pocket constraint when `use_pocket_constraint` is true.
- `msa_manifest_path` fills MSA paths of chains that declare none. Unpaired MSAs
  are matched by sequence; paired MSAs only from a manifest query with exactly the
  same entity sequences, because pairing depends on the partners, and all paired
  MSAs of a heteromer must come from one source (all explicit or all from the
  manifest). Files are checked against the manifest digests; the manifest digest
  and the assignments are recorded with the reviewed inputs.
- The MSA server and template search are always disabled. Engine subprocesses
  run with offline environment variables and an unroutable proxy; this is a
  best-effort measure, not enforced network isolation.

```python
from cadd_fold.predict import PredictConfig, PredictWorkflow

workflow = PredictWorkflow(PredictConfig.from_yaml("predict.yaml"))
job = workflow.prepare_job()
result = workflow.run(job)
print(result.status, result.metrics["microstates_with_usable_pose"])
```

### Chemistry mapping and QC

Predicted ligand heavy atoms are matched to the authoritative heavy-atom graph by
element and connectivity; symmetry-equivalent mappings are resolved
deterministically and recorded. Bond orders, formal charges and hydrogens are
restored from the authoritative record; stereochemistry is checked against the
predicted coordinates. Coordinates alone do not establish charge or tautomer
state, so those are recorded as restored from the template.

| QC class | Meaning |
| --- | --- |
| `fatal` | Scientific rejection: heavy-atom inventory, connectivity, stereochemistry or receptor-sequence mismatch. Kept for audit only. |
| `repairable` | Identity intact; PoseBusters `dock` geometry checks fail. |
| `plausible` | All executed checks pass (`posebusters_not_run` is flagged when PoseBusters is disabled). |
| `not_assessed` | Execution error (copy, unreadable engine output, export or QC invocation); the reason is in `execution_error`, and the member counts as missing. |

Mapping and QC run on the prediction node, right after inference, in parallel
processes (`qc.workers`, default: the CPUs allocated to the job; `1` runs serially).
The poses are already on node-local scratch, so no data moves; manifest rows keep
the engine and prediction order. Request CPUs for the prediction job accordingly
(for example `slurm_cpus_per_task: 8`).

### Reviewed inputs

At submission the tool validates and records the digests of the ligand library,
every MSA, each engine pack (from its sidecar) and each checkpoint (pinned
`checkpoint_sha256`, else its `.sha256` sidecar, else computed). Workers enforce
them: the library is copied and parsed from the retained copy, MSAs are staged
from the bytes that were hashed, the pack must still match the reviewed digest,
and the checkpoint is copied into a node-local, digest-keyed cache and the engine
reads that verified copy. Any change after review fails the job.

Chain ids are single characters because receptors are exported as PDB. Protein
entries with identical sequences must be declared as one entry with several
`chain_ids`: OpenFold3 shares one MSA among identical sequences.

### Completion

The tool compares the produced members with every requested
(microstate, engine, seed, sample). Missing members and execution errors are
listed in `result_record.json` (`missing_members`) and `microstates.csv`
(`expected_members`, `produced_members`, `missing_members`, `execution_errors`,
`execution_complete`). A microstate with missing members is incomplete: its
poses stay in the audit manifest but are excluded from the usable manifest, and
the job finishes `FAILED` while completed microstates remain committed. Set
`allow_partial_ensemble: true` to accept incomplete microstates explicitly;
missing members are still reported. The job also fails when no microstate has a
usable pose, unless `fail_without_usable_pose: false` (campaign coordinators set
this, because fatal-QC-only outcomes are scientific results). Microstates whose
poses are all `fatal` are reported scientific
outcomes and do not make the job fail on their own.

Manifests are the commit point. All referenced files are published first and
verified against `manifest_checksums.json`; only then are the manifests
published, so a manifest never references a missing or unverified file. If
verification fails after a retry, no manifest is published, the job fails and
scratch is retained for recovery.

### Outputs to inspect

Under `results/predict/`:

- `usable_pose_manifest.csv` (port `pose_manifest`): assessed, non-fatal poses of
  complete ensembles. Each row
  binds `pose_file` with one-based `source_record_index`, `receptor_file`,
  `complex_file` (mmCIF), `atom_map_file`, `qc_file`, `native_confidence_file`
  and the authoritative record (`authoritative_ligand_file`,
  `authoritative_record_index`). Paths are relative to the manifest. Bind the
  manifest for paired structures; do not join the `complexes`/`proteins`/`ligands`
  path collections by position.
- `pose_manifest.csv` (port `pose_audit`): all poses; `pose_manifest.schema.json`
  records schema version 1 and `manifest_checksums.json` the SHA-256 of every
  referenced file.
- `microstates.csv`: per microstate and engine, `usable`, `no_valid_pose` or
  `no_output`, with expected, produced and missing member counts.
- `engine/openfold3/`: native inputs (`query.json`, `runner.yml`, MSAs staged per
  role and content digest), outputs and logs. Live engine logs are available
  through `caddforge logs <job-id> --follow`.
- `provenance.json`: reviewed input digests, engine version, environment pack
  digest, staged checkpoint and digest, staged MSA digests, seeds and samples.
- `results/result_record.json`: canonical result with coverage and QC counts.

## `cofoldia`

A cofolding campaign for one receptor and a prepared ligand library:

```text
MSA (cache first) → fold/predict chunks → md/cluster-complexes #1 → docking/gnina → md/cluster-complexes #2 → hypotheses
```

The coordinator always runs locally and in the background as a registered job
(`orchestration.backend: local`); scientific work runs as registered child jobs
on the configured worker backend. Each phase is one core execution graph: the
independent child jobs (a Slurm array when there are several) plus a collector
that runs on a worker. Downstream phases run per prediction chunk.

| Phase | Tool | Jobs |
| --- | --- | --- |
| MSA | `fold/colabfold-search` | Only for chains without explicit MSAs. A full cache hit runs locally and submits no search job |
| Prediction | `fold/predict` | One phase per engine (`phases/predict-<engine>`), with one job per chunk of `prediction.chunk_size` microstates (microstates of one ligand stay together); GPU |
| Cluster #1 | `md/cluster-complexes` | One per chunk on the usable cofolded poses; `cluster_id_prefix: c1` |
| Docking | `docking/gnina` | One per cluster-#1 representative: receptor of the prediction, authoritative microstate as ligand, autobox around the cofolded pose; CPU by default |
| Cluster #2 | `md/cluster-complexes` | One per chunk on all usable cofolded poses plus the docked poses; `cluster_id_prefix: c2` |
| Minimization | `md/minimize` | One per final hypothesis (cluster-#2 representative) in its own receptor; CPU array, 8 CPUs by default |

The docking collector maps every GNINA pose onto the authoritative microstate
exactly like cofolded poses (bond orders, charges and hydrogens restored,
stereochemistry checked) and runs the same QC, so docked and cofolded poses share
one ligand graph in cluster #2. Identity failures are fatal QC results; GNINA
crashes are execution errors of that representative.

### Configuration

```bash
caddforge show-config fold cofoldia > cofoldia.yaml
caddforge run fold cofoldia --config cofoldia.yaml      # returns; the coordinator runs in the background
caddforge logs <job-id> --follow
```

```yaml
backend: slurm                        # default for scientific workers
slurm_partition: cpu
slurm_env_pack_path: /path/to/envs/cadd-fold-worker.tar.gz
protein_chains:
  - {chain_ids: [A], sequence: MKTAYIAKQRQISFVKSHFSRQLEERLGLIEVQAPILSRVGDGTQDNLSGAEKAVQ}
ligands_path: ligands.sdf
pocket_residues: ["A:12", "A:15"]
engines:
  - {engine: openfold3, env_pack_path: /path/to/envs/cadd-fold-openfold3-0.5.1.tar.gz,
     checkpoint_path: /path/to/weights/of3-ob-2025-06-30-174k.pt, seeds: [42, 43], diffusion_samples: 5}
msa:
  on_missing: search                  # search | single_sequence | fail
  databases_dir: /path/to/colabfold/databases
  colabfold_env_pack_path: /path/to/envs/cadd-fold-colabfold-1.6.3.tar.gz
  msa_cache_dir: /path/to/colabfold/msa_cache
  compute: {slurm_cpus_per_task: 32, sbatch_options: []}
prediction:
  chunk_size: 50
  compute: {slurm_partition: gpu, slurm_cpus_per_task: 8, sbatch_options: ["--gres=gpu:1"]}
clustering_pre_docking:
  enabled: true
  settings: {representative: {prefer: [{column: qc_class, values: [plausible, repairable]}]}}
  compute: {slurm_cpus_per_task: 4, sbatch_options: []}
docking:
  enabled: true
  gnina: {gnina_executable: /path/to/gnina, no_gpu: true, num_modes: 5, autobox_add: 4.0}
  run_posebusters: true
  compute: {slurm_cpus_per_task: 8, sbatch_options: []}
clustering_post_docking:
  enabled: true
minimization:
  enabled: true
  settings:
    mode: pocket_restrained           # free pocket side chains, restrained backbone and shell
    residue_states: {"A:18": HIE}     # every histidine needs an explicit state
  compute: {slurm_cpus_per_task: 8, sbatch_options: []}
campaign: {min_coverage: 1.0, allow_partial_ensemble: false}
orchestration: {backend: local, poll_interval_seconds: 30}
```

- **Compute:** top-level `BaseConfig` fields are the worker defaults. Each phase's
  `compute` block overrides them; `sbatch_options` never inherit. On Slurm the
  prediction phase must request a GPU; CPU phases (clustering, `docking.gnina.no_gpu:
  true`) reject GPU requests.
- **Generated settings:** `clustering_*.settings` and `docking.gnina` are generated
  from `ClusterComplexesConfig` and `GninaConfig`. Only the inputs Cofoldia binds
  are left out (manifests, grouping and id prefix; receptor, ligand and box), so new
  tool options appear automatically.
- **Disabling phases:** clustering and docking can be disabled independently. The
  hypotheses then come from the last enabled phase.
- **Sampling defaults:** each OpenFold3 engine runs seeds `[42, 43]` × 5 diffusion
  samples, so 10 cofolded poses per microstate and engine. Diffusion samples share
  one trunk pass per seed; additional seeds add trunk-level diversity at roughly
  proportional GPU cost. Cluster #1 groups poses per microstate, and every
  representative is docked with `docking.gnina.num_modes: 5` (a maximum; GNINA can
  return fewer). Up to 50 docked poses per microstate and engine are possible.
- **GNINA placement:** each cluster-#1 representative is one GNINA child job (one
  Slurm array task), docked into the receptor of its own prediction. Tasks are
  scheduled independently on the docking phase's partition, so they spread over
  nodes; `docking.max_concurrent` caps them. Tasks get 8 CPUs by default
  (`docking.compute.slurm_cpus_per_task`, matching GNINA's default exhaustiveness
  of 8), and GNINA's `--cpu` is set to the allocation when `docking.gnina.cpu` is
  unset. For throughput on GPUs, set `docking.gnina.no_gpu: false` and request a
  GPU in `docking.compute`.
- **Prediction jobs:** every engine runs as its own prediction phase, so engines
  never share a job, environment or GPU profile. `prediction.engine_compute`
  overrides `prediction.compute` per engine (set fields replace, non-empty
  `sbatch_options` replace). A microstate counts as executed only when every engine
  executed it; cluster #1 and #2 group the poses of all engines per microstate.
  `prediction.chunk_size` sets the microstates per job: each job pays the engine's
  fixed start-up (environment, checkpoint staging and model load; several minutes
  when the node caches are cold), so size chunks to the GPUs available rather than
  one microstate per job.

```python
from caddforge.core.execution import submit_workflow
from cadd_fold.cofoldia import CofoldiaConfig, CofoldiaWorkflow

config = CofoldiaConfig.from_yaml("cofoldia.yaml")
job = submit_workflow(CofoldiaWorkflow(config), config, backend_name=config.backend)
print(job.id, job.run_directory)
```

### Coverage, failures and resume

Every microstate proceeds independently. A failed prediction chunk, clustering
job or GNINA job marks only its own microstates as failed (execution failure).
Microstates whose poses are all fatal QC are reported as `no_valid_pose`; they
count as executed. If coverage falls below `campaign.min_coverage` (default 1.0),
the job finishes `FAILED`. The completed microstates are still committed, and
`failed_microstates` lists the causes.

Recovery uses core resume (`ToolResumeSpec`, coordinator only). It is available
through the GUI and the core resume API; `caddforge restart` creates a new
campaign instead. The coordinator reloads `cofoldia_state.json`, where every
phase's child configs and job identities were persisted before submission. It
reuses completed children and resubmits only failed or missing ones. Downstream
phases record a fingerprint of their input manifests. When a resumed prediction
chunk changes them, the affected phases are superseded by a new generation
(`phases/<phase>-g2`, listed under `superseded` in the state file); unaffected
chunks are reused.

Submission validates `docking.gnina` and the clustering settings with the tools'
own validators, so invalid combinations fail immediately. Each phase's array and
collector use the phase's compute profile. `docking.max_concurrent` is shared
across the per-chunk docking graphs.

### Outputs to inspect

Under `results/cofoldia/`:

- `hypotheses.csv` (port `hypotheses`): cluster #2 representatives. Each row has
  `pose_id`, `parent_id` (the cofolded pose a docked pose came from), `ligand_id`,
  `microstate_id`, `source` (`cofold` or `gnina`), `engine`, `seed`, `sample`,
  `qc_class`, `cluster_pre_docking_id`, `cluster_post_docking_id`, `cluster_size`,
  `cluster_support`, native ranking and GNINA scores, and `pose_file` with
  `source_record_index`, `receptor_file`, `complex_file`, `atom_map_file` and
  `qc_file`. Paths are relative to
  the manifest and checksummed in `manifest_checksums.json`. Minimization adds
  `minimization_status` (`minimized`, `quality_rejected`, `failed` or `not_run`),
  `minimization_convergence`, `minimization_flags` (md/minimize quality flags),
  ligand RMSD and maximum displacement, pocket backbone RMSD, the physical-model
  energy change, `minimization_error`, and `minimized_pose_file`,
  `minimized_receptor_file`, `minimized_complex_file` and
  `minimization_diagnostics_file`; the unminimized paths are kept. Ports
  `minimized_complexes` and `minimized_ligands` expose the minimized structures.
- `microstates.csv`: per microstate `completed`, `no_valid_pose` or `failed`, with
  the failure cause and the number of hypotheses.
- `cofoldia_state.json` (run directory): retained inputs, chunks and phase ledger.
- `phases/<phase>/`: each phase graph with its children and the collector's
  `results/phase_record.json`. The docking collector also writes
  `docking_pose_manifest.csv` and the normalized poses.
- `results/result_record.json`: `coverage`, `microstates_failed`,
  `microstates_without_valid_pose`, `hypotheses`, `hypotheses_cofolded`,
  `hypotheses_docked`, `hypotheses_minimized`, `hypotheses_minimization_failed` and
  `hypotheses_minimization_flagged`.

### Minimization

Each final hypothesis is minimized with `md/minimize` in its own receptor: OpenMM
L-BFGS with ff14SB, GAFF2/AM1-BCC and OBC2 implicit solvent, `mode:
pocket_restrained` by default. This is local pose cleanup. The energy change
belongs to the physical model and is **not a binding affinity**; do not rank
different ligands by it.

- **Inputs Cofoldia binds:** the hypothesis receptor (`protein_pdb_path`) and its
  ligand pose with the authoritative chemistry (`ligand_path`). Predicted receptors
  omit the chain-terminal `OXT`, so `terminal_oxt: reconstruct` places it
  geometrically and records it. OpenMM CPU threads follow
  `minimization.compute.slurm_cpus_per_task` (8 by default). Cofactors, metals,
  ions and prepared Amber files are not part of predicted receptors and are not
  configurable here.
- **Histidines:** predicted receptors carry no hydrogens, and histidine tautomers
  and charges are never inferred. Every histidine of `protein_chains` needs a
  `minimization.settings.residue_states` entry (`chain:position`, one-based in the
  declared sequence; `HID`, `HIE` or `HIP`). Submission fails with the missing keys
  otherwise; set `minimization.enabled: false` to skip the phase.
- **Failures keep hypotheses:** a hypothesis whose minimization fails keeps its
  unminimized pose (`minimization_status: failed`, with the reason). Quality flags
  (for example `large_ligand_rmsd`, `residual_nonbonded_clashes`) are reported, not
  used to discard hypotheses; `strict_quality` rejections keep their structures
  (`quality_rejected`). Minimization never changes coverage.
- **Environment:** the phase's worker pack needs AmberTools (`pdb4amber`,
  `antechamber`, `sqm`, `parmchk2`, `tleap`), ParmEd and OpenMM, besides
  `caddforge-fold` for the collector. A phase's children and collector share one
  pack.

Not yet implemented: presets.
