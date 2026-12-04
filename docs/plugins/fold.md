# Fold Plugin

Package: `caddforge-fold` (import `cadd_fold`), **unreleased development pilot**.

Protein–ligand cofolding (Cofoldia). The pilot provides `fold/databases` (database
and parameter provisioning), `fold/colabfold-search` (cached local MSAs) and
`fold/predict` with one engine: OpenFold3 0.5.1 with OpenBind-0 parameters. Joint
receptor–ligand clustering, GNINA docking and minimization stages are planned; see
the [version matrix](version-matrix.md#unreleased-cofoldia-development) for status.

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
    seeds: [42]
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
usable pose. Microstates whose poses are all `fatal` are reported scientific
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
