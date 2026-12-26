# Structure Plugin

`caddforge-structure` (import `cadd_structure`) is preparing its first release, **0.1.0**.
After publication, install it in a fresh environment with
`python -m pip install caddforge-structure==0.1.0`. This installs the CADDForge Python
dependencies. Engine packs, model weights and reference databases are provisioned
separately as described below.

The renamed package uses the `structure` CLI section. Rebuild worker packs
and update imports and commands before using it. The pilot reported below
predates this integration. A separate held-out three-engine evaluation has
not been run for this revision.

Protein–ligand cofolding (Cofoldia). The pilot provides `structure/databases` (database
and parameter provisioning), `structure/colabfold-search` (cached local MSAs),
`structure/predict` with three engines (OpenFold3 0.5.1 with OpenBind-0 parameters,
Boltz-2 from boltz-community 2.15.2 and RoseTTAFold3 from rc-foundry 1.0.0) and the
campaign workflow `structure/cofoldia` (MSA → prediction with every engine → clustering
→ GNINA → clustering → `md/minimize` of the final hypotheses → clustering); see the
[version matrix](version-matrix.md#unreleased-cofoldia-development) for status.

Cofolding outputs are structural hypotheses. Native confidences are engine-specific
and are not binding affinities; they are never averaged across engines.

## Engine environment cache

All four Structure tools accept the optional `engine_env_cache_dir` setting. It
specifies where Structure unpacks engine or ColabFold environment packs on the
execution host. If unset, Structure uses the default compute-node scratch cache on
Slurm or the user's cache for local runs.

`slurm_env_cache_dir` separately controls where Slurm unpacks the CADDForge
worker environment. Existing Structure configurations may use
`environment_cache_dir` as an input alias. Use one spelling per configuration.
`show-config` and saved configs use `engine_env_cache_dir`.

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
| `boltz2_weights` | `hf-6fdef46d` (off) | `boltz2_conf.ckpt` 2.3 GB, `boltz2_aff.ckpt` 2.1 GB, `mols.tar` 1.9 GB | Pinned Hugging Face revision; published LFS SHA-256 verified |
| `rf3_weights` | `rf3-foundry-01-24-latest` (off) | 3.0 GB | Size checked; upstream publishes no digest, SHA-256 recorded on download |
| `rf3_weights` | `rf3-foundry-09-21-preprint` | 3.0 GB | Training cutoff 2021-09, for benchmarks only |
| `uniref30` / `colabfold_envdb` | `2302` / `202108` | | Previous defaults, kept for regression comparisons |

ColabFold publishes no checksums. Sizes are checked against the catalogue, and
SHA-256 is computed once after download and recorded in a `<archive>.sha256`
sidecar and `<archive>.download.json`. Licence fields are recorded for review and
are not legal advice; the environmental database aggregates resources with their
own terms.

### Configuration

```bash
caddforge show-config structure databases > databases.yaml
caddforge run structure databases --config databases.yaml
```

```yaml
archive_dir: /path/to/colabfold/archives          # archives, kept permanently
databases_dir: /path/to/colabfold/databases       # installed versions + active.json
work_dirs:                                        # MMseqs2 temporary files, tried in order
  - /path/to/local_scratch/cadd_structure_work
  - /path/to/shared_tmp/cadd_structure_work
colabfold_env_pack_path: /path/to/envs/cadd-structure-colabfold-1.6.3.tar.gz
databases:
  - {name: uniref30, version: "2601"}
  - {name: colabfold_envdb, version: "2023"}
  - {name: pdb100, version: "230517", enabled: false}
  - {name: openfold3_weights, version: of3-ob-2025-06-30-174k, enabled: false}
  - {name: boltz2_weights, version: hf-6fdef46d, enabled: false}
  - {name: rf3_weights, version: rf3-foundry-01-24-latest, enabled: false}
activate: true
keep_archives: true
dry_run: false
download: {connections: 8, segment_mib: 1024}
```

- `keep_archives` keeps downloaded archives in `archive_dir`. It applies to the
  MMseqs2 recipes, whose installation is a derived product (extracted, converted,
  optionally indexed) that would otherwise require downloading hundreds of
  gigabytes again. Model parameters (`file` recipe) are downloaded straight into
  their installation directory and published by the same atomic rename, so they
  never occupy `archive_dir` and are written once. A parameter file already
  present in `archive_dir` — provisioned by hand, or left by an earlier release —
  is verified and taken over instead of downloaded again.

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
from cadd_structure.databases import DatabasesConfig, DatabasesWorkflow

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
caddforge show-config structure colabfold-search > search.yaml
caddforge run structure colabfold-search --config search.yaml
```

```yaml
queries:
  - name: receptor
    chains:
      - {chain_ids: [A], sequence: MKTAYIAKQRQISFVKSHFSRQLEERLGLIEVQAPILSRVGDGTQDNLSGAEKAVQ}
fasta_paths: [sequences/targets.fasta]   # optional; records become additional queries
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
colabfold_env_pack_path: /path/to/envs/cadd-structure-colabfold-1.6.3.tar.gz
msa_cache_dir: /path/to/colabfold/msa_cache
```

- Defaults are those of `colabfold_search` 1.6.3, which this tool calls through a
  small driver in the environment pack. Unlike the CLI, it writes one A3M per
  sequence (NUL separators removed) and validates that its first record is the
  query sequence.
- Each sequence is searched once, even if it appears in several queries. Chains
  with identical sequences are one entry with several `chain_ids`.
- `fasta_paths` adds queries from FASTA files (optionally gzipped), after the
  inline `queries`. The FASTA format follows ColabFold's batch input:

    ```text
    >receptor T4 lysozyme L99A
    MNIFEMLRIDEGLRLKIYKDTEGYYTIGIGHLLTKSPSLNAAKSELDKAIGRNTNGVITKDEAEKLFNQDVDAAV
    RGILRNAKLKPVYDSLDAVRRCALINMVFQMGETGVAGFTNSLRMLQQKRWDEAAVNLAKSRWYNQTPNRAKRVITTFRTGTWDAYKNL
    >heterodimer
    MKTAYIAKQRQISFVKSHFSRQLEERLGLIEVQ:GSHMLEDPVDAFQPGDLVRVKSGPFKG
    ```

    - Each record is one query.
    - The first word of the header is the query name. Characters other than
      letters, digits, `_`, `.` and `-` become `_`, so the UniProt header
      `sp|P00720|ENLYS_BPT4` becomes `sp_P00720_ENLYS_BPT4`.
    - `:` separates the chains of a complex. Chains get ids `A`, `B`, ... in
      order, and identical chains become copies of one entity.
    - Line breaks, lower case, one terminal `*` per chain and `;` comment lines
      are accepted.
    - These are errors: empty chains, invalid residue letters, names repeated
      within or across files and inline `queries`, and sequence data before the
      first header. Each error names the file and line.
    - The files are read and digested at submission. Execution re-reads them and
      fails if a file or the resulting query list changed.

    Chain ids do not need to match `structure/predict`. Predict matches cached MSAs by
    sequence and, for paired MSAs, by the exact set of entity sequences.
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
from cadd_structure.colabfold import ColabFoldSearchConfig, ColabFoldSearchWorkflow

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
  Bind it to `structure/predict`'s `msa_manifest` input.
- `msas/<query>/<chain ids>.unpaired.a3m` and `.paired.a3m` (port `msas_dir`).
- `logs/colabfold_*.log`: driver and MMseqs2 output (`caddforge logs --follow`).
  MMseqs2 reports no measurable progress, so the stage has no ETA.

## `predict`

Cofold one receptor with every microstate of a prepared ligand library, with one
or more engines. Each engine predicts all microstates of the job in one process
per model load: OpenFold3 loads once for all seeds, Boltz-2 and RF3 once per seed.

### Engines

| | `openfold3` | `boltz` | `rf3` |
| --- | --- | --- | --- |
| Model | OpenFold3 0.5.1, OpenBind-0 parameters | Boltz-2 (boltz-community 2.15.2) | RoseTTAFold3 (rc-foundry 1.0.0) |
| Environment pack | `envs/openfold3-0.5.1/` (Python 3.12, torch 2.8.0, CUDA 12.8) | `envs/boltz-community-2.15.2/` (Python 3.12, torch 2.11.0, CUDA 13.0) | `envs/rf3-foundry-1.0.0/` (Python 3.12, torch 2.11.0, CUDA 12.8) |
| Parameters | `checkpoint_path` | `checkpoint_path`, `mols_archive_path`, `affinity_checkpoint_path` | `checkpoint_path` |
| Training cutoff | 2025-06-30 | Not restated here; see the Boltz-2 publication | 2024-01 (`latest`), 2021-09 (`09-21-preprint`) |
| Pocket constraint | Yes (`use_pocket_constraint`) | Yes (`use_pocket_constraint`, optional `pocket_force`) | No: the inference API accepts none; recorded in `unsupported_inputs` |
| Unpaired MSA | Cached A3M as is | Cached A3M as is | Cached A3M as is |
| Paired MSA (heteromers) | Cached paired A3M as is | CSV built from the cached paired and unpaired A3Ms | A3M with ColabFold's paired rows tagged by a shared `TaxID` |
| Seeds | All seeds in one process | One process per seed | One process per seed |
| `sample` column | Generation index within the seed | Confidence rank within the seed (`confidence_score`) | Generation index within the seed |
| Native ranking metric | `openfold3_sample_ranking_score` | `boltz_confidence_score` | `rf3_ranking_score` |
| User templates | CIF-direct templates (`template_cif_paths`), every template of a chain | `templates:` entries, every template; optional `force` | One template per chain as known coordinates (`template_selection`) |

All three engines reuse the same `structure/colabfold-search` alignments, so one search
serves the whole ensemble; no engine contacts an MSA server. Boltz-2 and RF3 receive
the exact rows ColabFold paired: Boltz through its CSV `key` column, RF3 through a
`TaxID` per paired row that is identical across the entities (RF3 pairs by header
taxonomy, which ColabFold alignments do not carry). Derived files are
content-addressed and listed with their source digests under `derived_msas` in
`provenance.json`. Supply paired alignments from the same search in the original
row order. When Boltz-2 or RF3 falls back to unpaired alignments or single
sequences, its provenance records the reason under `unsupported_inputs`.

Engine-specific behaviour:

- **Boltz-2** checks a cache for its CCD molecule library and both checkpoints and
  downloads missing files. The adapter assembles a private cache from the verified
  assets, so nothing is downloaded. `mols.tar` is unpacked once per node into the
  environment cache and checked against its recorded file sizes on every use. The
  affinity checkpoint must exist for that check but is not loaded, because no
  affinity is predicted; it is size-checked instead of staged.
  `use_potentials: true` is the default: upstream reports that Boltz enforces ligand
  stereocentres only with potentials, and without them most samples of chiral
  ligands have wrong stereochemistry (fatal in structure QC). Potentials make sampling
  about 2.4–3× slower.
- **RF3** early stopping is off by default (`early_stopping_plddt_threshold: null`).
  When set, RF3 writes no structure for examples below the threshold, and they
  count as missing members. RF3 runs with `num_steps: 50` (its inference default;
  200 is the training standard). With MSAs for every chain, RF3 is told to fail if
  any protein chain loads without one. RF3 reads the Chemical Component Dictionary
  snapshot bundled with biotite in its pack; `CCD_MIRROR_PATH` is cleared for the
  subprocess, so the pack digest identifies the dictionary used.
- Advanced options: `runner_overrides` (OpenFold3), `extra_args` (Boltz `boltz
  predict` options) and `extra_overrides` (RF3 Hydra `key=value`). Options the
  adapter controls (seeds, samples, outputs, checkpoints, MSA server) are rejected.
- Adding an engine: one adapter module (a settings model with an `engine` literal
  and an engine class), a registry entry in `engines/registry.py`, a pinned
  environment spec under `envs/` and a fake engine for the tests. Every registered
  adapter must pass the shared checks in `cadd_structure.engines.conformance`, which
  `tests/test_engine_conformance.py` runs for each engine:
  - settings contract;
  - alignments and templates read only as staged copies;
  - unsupported pocket constraints and templates reported rather than dropped;
  - one process per seed or for all seeds, as the capabilities declare;
  - no MSA server or remote URL;
  - parsed members a subset of the expected ensemble, with one-based samples and
    numeric native scores;
  - required provenance fields.

### Requirements

- A verified environment pack per enabled engine (`env_pack_path`): a conda-pack
  archive with its `.sha256` sidecar, built with the engine's `envs/<engine>/build.sh`
  (`--from-lock` reproduces the validated lock) and `caddforge pack-env`. Packs are
  unpacked into a node-local cache shared with the Slurm worker-environment cache.
- Model parameters provisioned with [`databases`](#databases)
  (`openfold3_weights`, `boltz2_weights`, `rf3_weights`).
- A precomputed unpaired A3M per protein chain whose first record is the declared
  chain sequence, given per chain in `protein_chains[].unpaired_msa_path` or
  supplied by an `msa_manifest_path` from [`colabfold-search`](#colabfold-search)
  (pipeline input port `msa_manifest`). Without MSAs, set
  `msa.on_missing: single_sequence` explicitly; accuracy is usually much lower.
- A GPU allocation for prediction, set through `sbatch_options`. The Boltz pack is a
  CUDA 13 build, which needs sm_75 or newer GPUs.
- For Slurm: a worker environment pack containing `caddforge-structure`
  (`slurm_env_pack_path`), inputs readable from the compute nodes and a
  `run_directory` on shared storage. Engine packs and parameters are staged into
  the node-local cache on first use and reused afterwards.

### Configuration

```bash
caddforge show-config structure predict > predict.yaml
caddforge run structure predict --config predict.yaml --backend slurm
```

```yaml
protein_chains:
  - chain_ids: [A]
    sequence: MKTAYIAKQRQISFVKSHFSRQLEERLGLIEVQAPILSRVGDGTQDNLSGAEKAVQ
    unpaired_msa_path: msas/receptor_A.a3m
    templates:                 # optional; see "Templates" below
      - path: templates/receptor_xtal.cif
        chain_id: A
ligands_path: ligands.sdf
pocket_residues: ["A:12", "A:15"]
engines:                     # list one entry to run a single engine
  - engine: openfold3
    env_pack_path: /path/to/cadd-structure-openfold3-0.5.1.tar.gz
    checkpoint_path: /path/to/of3-ob-2025-06-30-174k.pt
    seeds: [42, 43]
    diffusion_samples: 5
    use_pocket_constraint: true
  - engine: boltz
    env_pack_path: /path/to/cadd-structure-boltz-community-2.15.2.tar.gz
    checkpoint_path: /path/to/boltz2/boltz2_conf.ckpt
    mols_archive_path: /path/to/boltz2/mols.tar
    affinity_checkpoint_path: /path/to/boltz2/boltz2_aff.ckpt
    seeds: [42, 43]
    diffusion_samples: 5
    use_potentials: true
  - engine: rf3
    env_pack_path: /path/to/cadd-structure-rf3-foundry-1.0.0.tar.gz
    checkpoint_path: /path/to/rf3/rf3_foundry_01_24_latest_remapped.ckpt
    seeds: [42, 43]
    diffusion_samples: 5
backend: slurm
slurm_partition: gpu
sbatch_options: ["--gres=gpu:1"]
```

- `engines` selects the engines of this job, by `engine` (`openfold3`, `boltz`,
  `rf3`). An entry with `enabled: false` is skipped and needs no paths. Engines run
  one after another on the job's GPU; [`cofoldia`](#cofoldia) runs each engine as
  separate GPU jobs instead.
- `ligands_path` is authoritative for chemistry. Each record is one microstate;
  identifiers come from the record title or `ligand_id_property`. Engines receive
  an isomeric SMILES derived from the record.
- `pocket_residues` uses one-based positions in the declared sequence and becomes
  a pocket constraint for engines that support one (OpenFold3, Boltz-2).
  RF3 records it as an unsupported input.
- `msa_manifest_path` fills MSA paths of chains that declare none. Unpaired MSAs
  are matched by sequence; paired MSAs only from a manifest query with exactly the
  same entity sequences, because pairing depends on the partners, and all paired
  MSAs of a heteromer must come from one source (all explicit or all from the
  manifest). Files are checked against the manifest digests; the manifest digest
  and the assignments are recorded with the reviewed inputs.
- The MSA server and template search are always disabled for every engine; the
  only templates are those listed in `protein_chains[].templates`. Engine
  subprocesses run with offline environment variables and an unroutable proxy;
  this is a best-effort measure, not enforced network isolation.

```python
from cadd_structure.predict import PredictConfig, PredictWorkflow

workflow = PredictWorkflow(PredictConfig.from_yaml("predict.yaml"))
job = workflow.prepare_job()
result = workflow.run(job)
print(result.status, result.metrics["microstates_with_usable_pose"])
```

### Templates

A template is a protein structure you supply, for example a crystal structure of
the receptor, an apo structure or a homology model. The engines use its
coordinates as a structural prior for one declared protein chain. Templates are
optional, never searched for and never downloaded.

```yaml
protein_chains:
  - chain_ids: [A]
    sequence: MNIFEMLRIDEGLRLKIYKDTEGYYTIGIG...   # authoritative, as predicted
    templates:
      - path: templates/181L.cif     # PDB or mmCIF, optionally gzipped
        chain_id: A                  # author chain; required if several protein chains
        min_identity: 0.3            # of the aligned residues
        min_coverage: 0.2            # fraction of the declared sequence
        force: false                 # Boltz-2 only, with force_threshold_angstrom
        force_threshold_angstrom: null
```

**The sequence comes from `protein_chains[].sequence`, never from the template.**
The declared sequence defines what is predicted, the residue numbering
(`pocket_residues`, QC, receptor export) and the MSA matching. A template only
contributes coordinates for the residues it aligns to. The same file can serve
as a template and as the source of the sequence you write into the configuration,
but the tool does not take the sequence from it.

If you take the sequence from a structure file, mind what the file records. An
mmCIF `_entity_poly_seq` or a PDB `SEQRES` record gives the full deposited
construct, including unresolved loops, tags and engineered mutations. The atom
records give only the modelled residues, so unresolved loops and termini would be
missing from the prediction. Prefer the UniProt sequence of the construct you
want to model, or the entity sequence. Check engineered mutations: the entity
sequence of 181L (T4 lysozyme L99A) has Ala97, whereas the sequence used in the
T4L pilot has Cys97; both have Thr54 and Ala99. With 181L as a template that
residue is a mismatch: OpenFold3 and Boltz-2 receive Ala97, and RF3 receives no
coordinates for residue 97.

How a template is prepared (once per job, in the prediction job):

1. At submission the observed residues of the template chain are aligned to the
   declared sequence. The alignment is semi-global with affine gaps, so
   truncations and unresolved loops are gaps, not shifts. The job is rejected
   below `min_identity` or `min_coverage`. Unrelated sequences score at most
   about 0.15 identity with this aligner. Identity, coverage and the file's
   SHA-256 are recorded with the reviewed inputs.
2. The worker copies the file, verifies the digest and writes two normalized
   single-chain mmCIF files. Both are renamed to the declared chain and numbered
   by declared position, use the first model and the first alternate location,
   and drop hydrogens, waters, ligands and other chains:
    - `aligned`: every aligned residue, with the template's own residue names.
      Used by OpenFold3 (CIF-direct `template_cif_paths`; the PDB fetch is
      disabled) and Boltz-2 (`templates:`, bound to every copy of the entity).
    - `identical`: only residues identical to the declared sequence. Used by RF3,
      which treats `template_selection` coordinates as known coordinates of the
      query residues. Unresolved residues are added without coordinates, so RF3
      predicts the declared sequence.
3. Each engine receives a verified copy in its input tree. Provenance lists, per
   engine, the variant used, the alignment statistics and the file digests.

Engine notes:

- OpenFold3 skips unusable CIF templates with only a log message. The adapter
  reads OpenFold3's template-preprocessing log and records `template_usage`.
  Templates OpenFold3 did not select are listed under `unsupported_inputs`.
- Boltz-2 can steer samples towards the template (`force: true` with
  `force_threshold_angstrom`). OpenFold3 and RF3 have no such option and record
  `force` as unsupported.
- RF3 uses one template per chain, the first one listed; further templates are
  recorded as unsupported.
- A template biases the protein conformation; it is not evidence for a binding
  mode. If the template is a holo structure of a related ligand, judge the
  predicted ligand poses with that in mind.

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
| `plausible` | Identity and geometry checks pass. |
| `identity_only` | Identity checks pass with PoseBusters disabled. These poses remain usable and are counted separately. |
| `not_assessed` | Execution error (copy, unreadable engine output, export or QC invocation); the reason is in `execution_error`, and the member counts as missing. |

Mapping and QC run on the prediction node, right after inference, in parallel
processes (`qc.workers`, default: the CPUs allocated to the job; `1` runs serially).
The poses are already on node-local scratch, so no data moves; manifest rows keep
the engine and prediction order. Request CPUs for the prediction job accordingly
(for example `slurm_cpus_per_task: 8`).

### Reviewed inputs

At submission the tool validates and records the digests of the ligand library,
every MSA, every template, each engine pack (from its sidecar) and each engine asset (pinned
`*_sha256`, else its `.sha256` sidecar, else computed). Workers enforce them: the
library is copied and parsed from the retained copy, MSAs are staged from the bytes
that were hashed, the pack must still match the reviewed digest, and consumed
assets are copied into a node-local, digest-keyed cache that the engine reads. Any
change after review fails the job.

Chain ids are single characters because receptors are exported as PDB. Protein
entries with identical sequences must be declared as one entry with several
`chain_ids`: OpenFold3 and Boltz-2 share one MSA among identical sequences.

### Completion

The tool compares the produced members with every requested
(microstate, engine, seed, sample). A failed Boltz-2 or RF3 seed process does not
stop the other seeds; its members are reported as missing. Missing members and
execution errors are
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
- `engine/<engine>/`: native inputs (OpenFold3 `query.json` and `runner.yml`, one
  Boltz YAML per microstate, the RF3 input JSON), MSAs staged per role and content
  digest plus derived engine-format MSAs, outputs (Boltz and RF3 per `seed-<seed>/`)
  and logs (one pair per seed process for Boltz and RF3). Live engine logs are
  available through `caddforge logs <job-id> --follow`.
- `provenance.json`: reviewed input digests, engine version, environment pack
  digest, verified asset digests, staged and derived MSA digests, seeds, samples,
  the meaning of `sample`, capabilities, unsupported inputs and per-seed
  invocation return codes.
- `results/result_record.json`: canonical result with coverage and QC counts.

## `cofoldia`

A cofolding campaign for one receptor and a prepared ligand library:

```text
MSA (cache first) → structure/predict (every engine) → md/cluster-complexes #1 → docking/gnina → md/cluster-complexes #2 → md/minimize → md/cluster-complexes #3 → hypotheses
```

The coordinator always runs locally and in the background as a registered job
(`orchestration.backend: local`); scientific work runs as registered child jobs
on the configured worker backend. Each phase is one core execution graph: the
independent child jobs (a Slurm array when there are several) plus a collector
that runs on a worker. Clustering and docking run per chunk of
`prediction.chunk_size` microstates.

| Phase | Tool | Jobs |
| --- | --- | --- |
| MSA | `structure/colabfold-search` | Only for chains without explicit MSAs. A full cache hit runs locally and submits no search job. One search serves every engine |
| Prediction | `structure/predict` | One phase per enabled engine (`phases/predict-<engine>`) with `prediction.gpus_per_engine` GPU jobs each (see [Scaling the prediction](#scaling-the-prediction)) |
| Cluster #1 | `md/cluster-complexes` | One per chunk on the usable cofolded poses of all engines; `cluster_id_prefix: c1` |
| Docking | `docking/gnina` | One per cluster-#1 representative: receptor of the prediction, authoritative microstate as ligand, autobox around the cofolded pose; CPU by default |
| Cluster #2 | `md/cluster-complexes` | One per chunk on all usable cofolded poses plus the docked poses; `cluster_id_prefix: c2` |
| Ligand parameters | `md/ligand-parameters` | One per microstate with hypotheses (default `minimization.ligand_parameters: per_microstate`); CPU, minimization compute |
| Minimization | `md/minimize` | One per cluster-#2 representative in its own receptor, reusing its microstate's parameters; CPU array, 8 CPUs by default |
| Cluster #3 | `md/cluster-complexes` | One per chunk on the hypotheses after minimization; `cluster_id_prefix: c3`. Its representatives are the final hypotheses (see [Clustering after minimization](#clustering-after-minimization)) |

The docking collector maps every GNINA pose onto the authoritative microstate
exactly like cofolded poses (bond orders, charges and hydrogens restored,
stereochemistry checked) and runs the same QC, so docked and cofolded poses share
one ligand graph in cluster #2. A cluster that contains both sources keeps a
cofolded representative. GNINA-only clusters keep a GNINA representative. The
remaining representative preferences apply within the selected source. Cluster
membership and support still record both sources. Identity failures are fatal QC
results. A GNINA crash is an execution error of that representative.

The author reported that the 2026-12-07 T4L L99A pilot completed 140 predictions per engine across 14
microstates and reached 100% execution coverage. It published 222 hypotheses,
including 206 with minimized structures. The other 16 retained their original
poses after minimization failed. The pilot ran before the cluster #2 cofolded
representative preference described above was applied.

### Configuration

```bash
caddforge show-config structure cofoldia > cofoldia.yaml
caddforge run structure cofoldia --config cofoldia.yaml      # returns; the coordinator runs in the background
caddforge logs <job-id> --follow
```

```yaml
backend: slurm                        # default for scientific workers
slurm_partition: cpu
slurm_env_pack_path: /path/to/envs/cadd-structure-worker.tar.gz
preset: standard                      # phase defaults; see Presets
protein_chains:
  - {chain_ids: [A], sequence: MKTAYIAKQRQISFVKSHFSRQLEERLGLIEVQAPILSRVGDGTQDNLSGAEKAVQ,
     templates: [{path: templates/receptor_xtal.cif}]}   # optional, see predict
ligands_path: ligands.sdf
pocket_residues: ["A:12", "A:15"]
engines:                              # all registered engines run by default
  openfold3: {env_pack_path: /path/to/envs/cadd-structure-openfold3-0.5.1.tar.gz,
              checkpoint_path: /path/to/weights/of3-ob-2025-06-30-174k.pt}
  boltz: {env_pack_path: /path/to/envs/cadd-structure-boltz-community-2.15.2.tar.gz,
          checkpoint_path: /path/to/weights/boltz2/boltz2_conf.ckpt,
          mols_archive_path: /path/to/weights/boltz2/mols.tar,
          affinity_checkpoint_path: /path/to/weights/boltz2/boltz2_aff.ckpt}
  rf3: {env_pack_path: /path/to/envs/cadd-structure-rf3-foundry-1.0.0.tar.gz,
        checkpoint_path: /path/to/weights/rf3/rf3_foundry_01_24_latest_remapped.ckpt}
msa:
  on_missing: search                  # search | single_sequence | fail
  databases_dir: /path/to/colabfold/databases
  colabfold_env_pack_path: /path/to/envs/cadd-structure-colabfold-1.6.3.tar.gz
  msa_cache_dir: /path/to/colabfold/msa_cache
  compute: {slurm_cpus_per_task: 32, sbatch_options: []}
prediction:
  gpus_per_engine: 1                  # parallel GPU jobs per engine (default 1)
  chunk_size: 50                      # microstates per clustering/docking chunk
  compute: {slurm_partition: gpu, slurm_cpus_per_task: 8, sbatch_options: ["--gres=gpu:1"]}
clustering_pre_docking:
  enabled: true
  settings: {representative: {prefer: [{column: qc_class, values: [plausible, repairable, identity_only]}]}}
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
clustering_post_minimization:         # cluster #3 on the minimized hypotheses
  enabled: true
  compute: {slurm_cpus_per_task: 4, sbatch_options: []}
campaign: {min_coverage: 1.0, allow_partial_ensemble: false}
orchestration: {backend: local, poll_interval_seconds: 30}
```

### Presets

`preset` names a bundle of defaults for the optional phases. A phase whose
`enabled` is unset or `null` takes the preset's value; an explicit `enabled`
always wins. `show-config` emits `enabled: null` for these phases, so changing
`preset` in a generated configuration takes effect.

| `preset` | Cluster #1 | GNINA | Cluster #2 | Minimization | Cluster #3 |
| --- | --- | --- | --- | --- | --- |
| `standard` (default) | on | on | on | on | on |
| `fast` | on | off | off | on | off |
| `prediction_only` | off | off | off | off | off |
| `custom` | decides nothing: unset phases keep their model default (all on) |

A preset is resolved **before** validation, so the validated configuration and the
campaign's persisted `config.json` hold concrete values. A resumed campaign
therefore re-validates a fully resolved configuration and is unaffected by a later
change to a preset definition.

A preset decides nothing else. It does not select engines (every registered engine
runs unless opted out, and each needs site-specific paths), and it never supplies
sampling, environment packs, parameter files, the GNINA executable, protein states
or compute profiles. `fast` is "no docking", not "one model": with the default
ensemble it still runs every installed engine.

- **Compute:** top-level `BaseConfig` fields are the worker defaults. Each phase's
  `compute` block overrides them; `sbatch_options` never inherit. On Slurm the
  prediction phase must request a GPU; CPU phases (clustering, `docking.gnina.no_gpu:
  true`, minimization on the `CPU` platform) reject GPU requests.
- **Generated settings:** `clustering_*.settings`, `docking.gnina` and
  `minimization.settings` are generated from `ClusterComplexesConfig`,
  `GninaConfig` and `MinimizeConfig`. Only the inputs Cofoldia binds are left out
  (manifests, grouping and id prefix; receptor, ligand and box; for minimization
  the receptor, ligand, components, prepared Amber files, `terminal_oxt` and
  `cpu_threads`), so new tool options appear automatically.
- **Disabling phases:** clustering, docking and minimization can be disabled
  independently, with `enabled` or through a [preset](#presets). The hypotheses then
  come from the last enabled phase; without
  minimization their `minimization_status` is `not_run` and cluster #3 does not run.
- **Templates:** `protein_chains[].templates` is passed unchanged to every
  prediction job (see [Templates](#templates)). Templates are aligned when the
  campaign is submitted, so a missing or non-matching template is rejected before
  any MSA search or GPU job starts.
- **Engines:** `engines` has one block per registered engine (`openfold3`,
  `boltz`, `rf3`), and every engine runs unless it is opted out. An engine that is
  omitted still runs with its defaults, so its pack and parameter paths are
  required; `engines.rf3: {enabled: false}` removes RF3 from the ensemble. At least
  one engine must stay enabled. Each engine uses seeds `[42, 43]` × 5 samples by
  default, so 10 cofolded poses per microstate and engine (30 for the default
  ensemble). Every engine runs as its own prediction phase, so engines never share
  a job, environment or GPU profile; `prediction.engine_compute` overrides
  `prediction.compute` per engine (set fields replace, non-empty `sbatch_options`
  replace). A microstate counts as executed only when every enabled engine
  executed it; cluster #1 and #2 group the poses of all engines per microstate.
  Configurations written before several engines existed list `engines` as a list;
  that form still runs exactly the listed engines.
- **Sampling defaults:** diffusion samples share one trunk pass per seed;
  additional seeds add trunk-level diversity at roughly proportional GPU cost.
  Cluster #1 groups poses per microstate, and every representative is docked with
  `docking.gnina.num_modes: 5` (a maximum; GNINA can return fewer).
- **GNINA placement:** each cluster-#1 representative is one GNINA child job (one
  Slurm array task), docked into the receptor of its own prediction. Tasks are
  scheduled independently on the docking phase's partition, so they spread over
  nodes; `docking.max_concurrent` caps them. Tasks get 8 CPUs by default
  (`docking.compute.slurm_cpus_per_task`, matching GNINA's default exhaustiveness
  of 8), and GNINA's `--cpu` is set to the allocation when `docking.gnina.cpu` is
  unset. For throughput on GPUs, set `docking.gnina.no_gpu: false` and request a
  GPU in `docking.compute`.

### Scaling the prediction

`prediction.gpus_per_engine` sets how many GPU jobs each engine runs in parallel.
The library is split into that many groups of similar size, in library order;
microstates of one ligand always stay in the same group. There are never more
groups than ligands. With three engines, the ensemble uses up to
`3 × gpus_per_engine` GPUs at once.

Every prediction job pays a fixed start-up before the first structure: Slurm start
and worker environment activation, parameter staging and verification, and the
model load (once per job for OpenFold3, once per seed for Boltz-2 and RF3). The
first job on a node also unpacks the engine pack (3–4.4 GB) into the node cache.
More GPUs per engine therefore shorten a campaign only when each job still has
enough microstates to amortize that start-up.

Measured reference (2026-12-07, T4L L99A, 164 residues, 14 crystal ligands, seeds
`[42, 43]` × 5 samples per engine, RTX 5080, `gpus_per_engine: 3`, so 4–5
microstates per job; full run statistics are in the
[version matrix](version-matrix.md#unreleased-cofoldia-development)):

| Engine | Inference per microstate (fast nodes) | Start-up per job | Notes |
| --- | --- | --- | --- |
| OpenFold3 | 29–39 s, including one model load per job | 2.3–5.1 min | A single 14-microstate job earlier took 25.6 s per microstate, so the model load is roughly 30 s |
| Boltz-2 | 88 s, including two model loads per job | 3.5–5.4 min | `use_potentials: true` (default); the slowest engine |
| RF3 | 31–33 s, including two model loads per job | 2.4–3.7 min | |

Start-up is everything outside inference and QC: Slurm start and worker
environment activation, parameter staging and verification, and unpacking the
engine pack on the first use on a node. On the 2013-era hosts
(Xeon E5-2690 v2) the same jobs ran 2–2.5× slower (Boltz-2 225 s, RF3 60 s per
microstate) and the first unpack of the RF3 pack took 8.7 min. Times grow with
receptor and ligand size; measure your target before sizing a large campaign.

Estimate the start-up fraction as start-up time divided by total job time.
For example, 5.1 minutes of start-up and ten microstates at 29 seconds each
give about 51% start-up overhead. Increase the batch size to amortize that
cost, then raise `gpus_per_engine` until the jobs fit the GPUs you can
use at once. The slowest engine (Boltz-2) sets the prediction time of the campaign.

#### Example: focused set on one GPU per engine

Eight prepared microstates, for example a congeneric series around a crystal
ligand. The default `gpus_per_engine: 1` gives one prediction job per engine, so
three GPUs run in parallel (OpenFold3, Boltz-2, RF3) and each engine pays its
start-up once.

```yaml
ligands_path: series_8_microstates.sdf
prediction:
  gpus_per_engine: 1                  # default: 3 GPU jobs in total
  chunk_size: 50                      # all 8 microstates in one clustering/docking chunk
  compute: {slurm_partition: gpu, slurm_cpus_per_task: 8, sbatch_options: ["--gres=gpu:1"]}
docking:
  max_concurrent: 50
```

With the measured rates, the three jobs take about 6 min (OpenFold3: 2.5 min of
start-up plus 8 × 30 s), 7 min (RF3: 3 min plus 8 × 31 s) and 16 min (Boltz-2:
4 min plus 8 × 88 s). Splitting this set over two GPUs per engine would save about
6 min on Boltz-2 and 2 min on the others, while each extra job spends 2.5–5 min on
its own start-up. Clustering and GNINA run as one chunk with one GNINA task per
cluster-#1 representative, and minimization as one task per final hypothesis.

#### Example: screening 500 ligands

500 prepared microstates against one receptor, with about 12 GPUs available. With
`gpus_per_engine: 4`, each engine runs four jobs of about 125 microstates, so
12 GPUs run in parallel.

```yaml
ligands_path: screen_500_microstates.sdf
prediction:
  gpus_per_engine: 4                  # 4 jobs x 3 engines = 12 GPUs at once
  chunk_size: 50                      # 10 clustering/docking chunks after all predictions commit
  max_concurrent: 4                   # array tasks per engine (at most gpus_per_engine anyway)
  compute: {slurm_partition: gpu, slurm_cpus_per_task: 8, slurm_time: "08:00:00",
            sbatch_options: ["--gres=gpu:1"]}
docking:
  max_concurrent: 200                 # shared across the 10 docking graphs
  compute: {slurm_cpus_per_task: 8, slurm_time: "02:00:00", sbatch_options: []}
```

With the measured rates, each job of about 125 microstates needs roughly 55 min
(OpenFold3, 125 × 25 s), 65 min (RF3, 125 × 31 s) and 3 h (Boltz-2, 125 × 88 s;
an upper estimate, because larger jobs share the per-seed model loads over more
microstates), each plus 2.5–5 min of start-up, roughly 1–9% overhead. One GPU per
engine would need about 12 h for Boltz-2 alone. Because Boltz-2 sets the
prediction time, check the measured stage times of a pilot
(`caddforge logs <job-id>`) and set `slurm_time` with margin for it;
`prediction.engine_compute` can give an engine its own time limit, and excluding
the slower hosts avoids 2–2.5× slower jobs. Downstream, the
T4L run produced 6 cluster-#1 representatives, 30 docked poses and 16 final
hypotheses per microstate on average; 500 microstates would therefore give about
3,000 GNINA tasks and 8,000 minimization tasks. `docking.max_concurrent` and
`minimization.max_concurrent` limit how many run at once.

If fewer GPUs are free, lower `gpus_per_engine` or disable an engine for the
screen and reserve the full ensemble for the selected hits:

```yaml
engines:
  openfold3: {...}
  boltz: {...}
  rf3: {enabled: false}               # opt out; settings stay in the file
```

A failed prediction job marks only its own microstates as failed; resuming the
campaign resubmits that job only.

```python
from caddforge.core.execution import submit_workflow
from cadd_structure.cofoldia import CofoldiaConfig, CofoldiaWorkflow

config = CofoldiaConfig.from_yaml("cofoldia.yaml")
job = submit_workflow(CofoldiaWorkflow(config), config, backend_name=config.backend)
print(job.id, job.run_directory)
```

### Coverage, failures and resume

Every microstate proceeds independently. A failed prediction job, clustering
job or GNINA job marks only its own microstates as failed (execution failure).
Microstates whose poses are all fatal QC are reported as `no_valid_pose`; they
count as executed. If coverage falls below `campaign.min_coverage` (default 1.0),
the job finishes `FAILED`. The completed microstates are still committed, and
`failed_microstates` lists the causes.

Recovery uses core resume (`ToolResumeSpec`, coordinator only). It is available
through the GUI and the core resume API; `caddforge restart` creates a new
campaign instead. The coordinator reloads `cofoldia_state.json`, where every
phase's child configs and job identities were persisted before submission. It
reuses completed children and resubmits only failed or missing ones. Transient
child preparation failures can be retried using the recorded plan and each attempt
is retained. If an older pilot marked a phase complete with unprepared children,
restart the campaign. Prediction fingerprints include the alignment files and
any MSA manifest. Downstream
fingerprints include the pose manifests and the ligand and receptor files they
reference. When those inputs change, the affected phases get a new generation
(`phases/<phase>-g2`, listed under `superseded` in the state file); unaffected
chunks are reused. A prediction job that covers several chunks hands each chunk a
view of its manifest restricted to that chunk's microstates (`views/` in the run
directory, absolute paths to the committed prediction files).

Submission validates `docking.gnina`, the clustering settings and
`minimization.settings` with the tools' own validators, so invalid combinations
fail immediately. Prediction arrays keep their per-engine worker profile. Their Slurm collectors use
a CPU allocation and inherit the worker environment. Set
`prediction.collector_compute.slurm_partition` for sites that need a separate CPU
partition. Resumed phases retain the recorded allocation profiles. `docking.max_concurrent` and `minimization.max_concurrent` cap the total
array slots across the active chunk graphs (`phases/gnina-NNNN`,
`phases/minimize-NNNN`). As a chunk finishes, its slots become available to the
next chunk.
Minimization failures never mark microstates as failed.

### Outputs to inspect

Incomplete prediction ensembles are eligible for downstream stages only when
`campaign.allow_partial_ensemble` permits them. Prediction and docking QC JSON
records include `geometry_qc` alongside the existing classification. Use
`proteins` for receptor structures and `complex_structures` or
`minimized_complex_structures` for the corresponding complexes when available.
`complexes` and `minimized_complexes` expose those same full complexes. GNINA ranks must be positive and unique per representative.
Only rows with an actual complex file appear in a complex collection. Use the
hypothesis manifest to preserve pose record and receptor identity across stages.

Under `results/cofoldia/`:

- `hypotheses.csv` (port `hypotheses`): the final hypotheses: cluster #3
  representatives, or cluster #2 representatives when cluster #3 is disabled or
  minimization is off. Each row has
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
  Cluster #3 adds `cluster_post_minimization_id`, `cluster_post_minimization_size`,
  `cluster_post_minimization_support` and `cluster_post_minimization_coordinates`
  (`minimized` or `unminimized`: the coordinates the clustering used).
- `minimized_hypotheses.csv` (port `minimized_hypotheses`, only with cluster #3):
  every cluster #2 representative with its minimization outcome and cluster #3
  assignment, the same columns as `hypotheses.csv`.
- `microstates.csv`: per microstate `completed`, `no_valid_pose` or `failed`, with
  the failure cause and the number of hypotheses.
- `cofoldia_state.json` (run directory): retained inputs, prediction groups,
  chunks and phase ledger.
- `phases/<phase>/`: each phase graph with its children and the collector's
  `results/phase_record.json`. The docking collector also writes
  `docking_pose_manifest.csv` and the normalized poses.
- `results/result_record.json`: `coverage`, `microstates_failed`,
  `microstates_without_valid_pose`, `hypotheses`, `hypotheses_cofolded`,
  `hypotheses_docked`, `hypotheses_minimized`, `hypotheses_minimization_failed` and
  `hypotheses_minimization_flagged` (minimization counts refer to every minimized
  hypothesis), and with cluster #3 `hypotheses_before_post_minimization_clustering`.

### Minimization

Each final hypothesis is minimized with `md/minimize` in its own receptor: OpenMM
L-BFGS with ff14SB, GAFF2/AM1-BCC and OBC2 implicit solvent, `mode:
pocket_restrained` by default. This is local pose cleanup. The energy change
belongs to the physical model and is **not a binding affinity**; do not rank
different ligands by it.

- **Inputs Cofoldia binds:** the hypothesis receptor (`protein_pdb_path`) and its
  ligand pose with the authoritative chemistry (`ligand_path`). Predicted receptors
  can omit the chain-terminal `OXT`, so `terminal_oxt: reconstruct` places it
  geometrically. The repair record also lists terminal oxygen aliases and any
  removed terminal acid protons. OpenMM CPU threads follow
  `minimization.compute.slurm_cpus_per_task` (8 by default). Cofactors, metals,
  ions and prepared Amber files are not part of predicted receptors and are not
  configurable here.
- **Ligand parameters once per microstate:** with the default
  `minimization.ligand_parameters: per_microstate`, `md/ligand-parameters` (see the
  [MD guide](md.md#reusing-ligand-parameters)) generates GAFF2/AM1-BCC parameters
  once per microstate (`phases/ligparams-NNNN`). The input is the authoritative
  microstate rebuilt with the atom order of its hypothesis poses: authoritative
  heavy atoms with RDKit-added hydrogens. Every hypothesis of that microstate
  reuses the same parameters, so all its hypotheses share identical charges,
  computed from the authoritative conformer. In the T4L pilot this would have
  replaced 222 AM1-BCC calculations with 14.
  - If a microstate's parameterization fails, its hypotheses are not minimized.
    They keep their unminimized poses, and `minimization_error` starts with
    `ligand parameterization:`.
  - `per_hypothesis` restores one parameterization per hypothesis from its own
    pose.
- **Histidines:** predicted receptors carry no hydrogens, and histidine tautomers
  and charges are never inferred. Every histidine of `protein_chains` needs a
  `minimization.settings.residue_states` entry (`chain:position`, one-based in the
  declared sequence; `HID`, `HIE` or `HIP`). Submission fails with the missing keys
  otherwise; set `minimization.enabled: false` to skip the phase. Before minimizing
  a hypothesis, Cofoldia checks that its exported PDB numbering matches the
  configured histidine positions.
- **Failures keep hypotheses:** a hypothesis whose minimization fails keeps its
  unminimized pose (`minimization_status: failed`, with the reason). Quality flags
  (for example `large_ligand_rmsd`, `residual_nonbonded_clashes`) are reported, not
  used to discard hypotheses. A `strict_quality` rejection keeps its structures
  (`quality_rejected`) when all artifacts were saved to persistent storage.
  Missing or unreadable artifacts mark that minimization as failed. Minimization
  never changes coverage.
- **Environment:** the phase's worker pack needs AmberTools (`pdb4amber`,
  `antechamber`, `sqm`, `parmchk2`, `tleap`), ParmEd and OpenMM, besides
  `caddforge-structure` for the collector. A phase's children and collector share one
  pack.

### Clustering after minimization

Minimization moves near-duplicate hypotheses into the same local minimum.
`clustering_post_minimization` (cluster #3, enabled by default; runs only when
minimization is enabled) clusters the minimized hypotheses again per microstate
with `md/cluster-complexes`, and its representatives become the final hypotheses.

- **Coordinates:** each hypothesis enters with the coordinates it is reported
  with. Minimized structures are used when minimization produced them; otherwise
  the unminimized ones are used (`cluster_post_minimization_coordinates`). A
  microstate whose minimizations all failed therefore keeps hypotheses. One
  cluster can mix both coordinate types.
- **Representatives:** by default they prefer `minimization_status: minimized`,
  then cofolded over docked poses, then QC class (`plausible`, `repairable`, `identity_only`), then
  the medoid. No confidence or docking score is used. Rules can use the columns
  `minimization_status`, `source`, `engine`, `qc_class` and `seed`.
- **Settings:** `clustering_post_minimization.settings` has the same fields and
  defaults as the other clustering steps (ligand RMSD 1.5 Å, pocket Cα 1.0 Å,
  side chain 1.5 Å, interaction similarity 0.8). These thresholds are not yet
  benchmarked for minimized poses.
- **Outputs:** the representatives' rows keep their original and minimized paths,
  not cluster copies. `minimized_hypotheses.csv` lists every hypothesis that
  entered the step.
- **Failures:** a failed cluster #3 job marks its chunk's microstates as failed,
  like the other clustering steps, and keeps all of that chunk's hypotheses in
  `hypotheses.csv`. A resumed campaign reruns only that chunk.

Clustering the 206 minimized hypotheses of the T4L pilot offline with these
settings merged them into 133 clusters (5–23 per microstate, 83 singletons). The
best representative stayed below 2 Å for 12 of 13 microstates: n-pentylbenzene
kept a 1.26 Å pose that was not selected as representative. The largest-cluster
representative was below 2 Å for 9 of 13, so cluster size is not a reliable
ranking criterion here. That offline run left out the 16 unminimized hypotheses,
including all of o-xylene; the integrated step clusters them too.

Presets (`preset: standard | fast | prediction_only | custom`) bundle the optional
phase switches; see [Presets](#presets).
