# CADDForge Version Matrix

Published bundle **0.29.0** selects the component versions below. The bundle is a metadata-only
installer; `caddforge-core` owns the Python package and CLI. Component versions evolve
independently. The `0.x` series permits API changes; `1.0.0` is reserved for a stable
public API commitment.

## Cofoldia release candidates

| Distribution | Candidate version | Planned tag | Role |
| --- | --- | --- | --- |
| `caddforge-core` | `0.27.0` | `v0.27.0` | Verified environment packs and task-graph support |
| `caddforge-md` | `0.16.0` | `v0.16.0` | Complex clustering and reusable ligand parameters |
| `caddforge-structure` | `0.1.0` | `v0.1.0` | First standalone Structure distribution |
| `caddforge-docs` | `0.9.0` | `v0.9.0` | Documentation for this release set |

These versions are pending publication. Structure requires Core >=0.27.0,
MD >=0.16.0 and the already published Docking >=0.8.0. Release Core and MD
before Structure, then Docs. The published bundle's component pins are listed below.
Install Structure separately in a fresh environment after its first release. See the
[Structure guide](structure.md) for engine and worker requirements.

## Component versions

| Distribution | Release version | Source tag | Bundle extras |
| --- | --- | --- | --- |
| `caddforge-core` | **`0.26.1`** | `v0.26.1` | None |
| `caddforge-gui` | **`0.11.0`** | `v0.11.0` | None |
| `caddforge-descriptors` | **`0.14.0`** | `v0.14.0` | `gui` |
| `caddforge-docking` | **`0.8.0`** | `v0.8.0` | `gui` |
| `caddforge-md` | **`0.15.0`** | `v0.15.0` | `gui,minimize,gamd` |
| `caddforge-fep` | **`0.11.0`** | `v0.11.0` | `gui` |
| `caddforge-docs` | **`0.8.0`** | `v0.8.0` | None |
| `caddforge-datascience` | **`0.5.0`** | `v0.5.0` | None |
| `caddforge-ml` | **`0.5.0`** | `v0.5.0` | `annalog,ui` |
| `caddforge-qm` | **`0.3.0`** | `v0.3.0` | None |
| `caddforge` / `caddforge-bundle` | **`0.29.0`** | `v0.29.0` | Component extras above |

The exact installation contract is `project.dependencies` in
[`caddforge-bundle/pyproject.toml`](https://github.com/idorsia/caddforge-bundle/blob/main/pyproject.toml).
Install the complete set with `python -m pip install caddforge==0.29.0`.
The bundle enables descriptors, docking, FEP and MD GUI integrations, MD minimization
and GaMD, ANNalog and ML UI support, and the offline documentation viewer. It excludes authoring
and test extras and the separately installed private plugin.

## Compatibility

GUI 0.11.0 and FEP 0.11.0 require **core >=0.26.1**. FEP's GUI extra
requires **GUI >=0.11.0**. Descriptors and ML require **core >=0.25.0**.
Descriptors' GUI extra requires **GUI >=0.8.0**. Docking 0.8.0 and MD 0.15.0
retain their declared core >=0.24.0 and GUI >=0.7.0 minimums. MD retains
descriptors >=0.12.0 and docking >=0.8.0. Docs retains core >=0.21.0
for CLI extension registration.

These component releases are published. The [Host API preview](../core/host.md)
requires newer source builds and has no published compatibility set yet.

Update controller and allocated worker environments together and rebuild Slurm
environment packs. Existing processes keep their original code and reporting.
Scientific engines, AmberTools, Java, model weights and GPU drivers remain separate
runtime prerequisites; package installation does not establish scientific validity.

## Changes in this component set

- GUI 0.11.0 adds schema-based checkboxes, contextual help and collapsible advanced fields.
- FEP 0.11.0 adds optional reference-analogue prioritization to affinity-guided
  Hybrid RBFE and shows the mapping evidence behind each comparison.
- Docs 0.8.0 explains reference comparisons and the updated setup controls.
- Bundle 0.29.0 pins these releases and reuses the other published components.

## Release order and validation

For a coordinated release, push each reviewed release branch first and wait for
branch CI on its exact commit. Create an annotated
version tag on that reviewed commit only after CI passes, then push that individual
tag. Wait for its publication before testing the next package, whose dependencies
resolve from public PyPI. Prepare all versions, dependency floors, docs and bundle
pins before the first branch push. Tag creation requires no source edits.

CI tests installed wheels on Python 3.10 and 3.12. Bundle publication also requires
ownership-migration and complete public-index installation checks. These packaging
checks do not substitute for external-engine or target-system scientific validation.
See [CI and publishing](../development/ci-publishing.md) and the
[release checklist](../development/release-readiness.md).

## PyOCL runtime dependency

QM, descriptors and docking use the public `pyocl-idor>=0.8.3` distribution;
the Python import remains `pyocl`. Install Java 21 or newer before using its
OpenChemLib runtime. QM and docking also use the maintained public dependencies
below rather than direct Git requirements.

## Maintained third-party distributions

The `third-party/` source workspace maintains these independent redistributions
of the exact upstream revisions currently required by QM and docking. Both
initial releases are tagged and published on PyPI. Their repositories include
GitHub release workflows.

| Distribution | Released version | Upstream source | Maintained release / commit |
| --- | --- | --- | --- |
| [`caddforge-opencosmors`](https://pypi.org/project/caddforge-opencosmors/0.0.1/) | `0.0.1` | openCOSMO-RS_py commit `64e42bbfa1d9eda93714d7a346d5cbfdeb8dc5d1` (upstream metadata `0.0.1`) | [v0.0.1](https://github.com/idorsia/caddforge-opencosmors/tree/v0.0.1), `d582e7b0a1cf` |
| [`caddforge-unidock-tools`](https://pypi.org/project/caddforge-unidock-tools/1.1.3/) | `1.1.3` | Uni-Dock tag `1.1.3`, commit `caf3161b28f7ceb5aa3b13bc98a505cb76a39db3`, subdirectory `unidock_tools` (upstream Python metadata `0.0.1`) | [v1.1.3](https://github.com/idorsia/caddforge-unidock-tools/tree/v1.1.3), `449555ac267d` |

These distributions retain the upstream Python code, parameter data, import
names, and `unidocktools` CLI. Uni-Dock Tools includes a rebuilt
`4.2.9+caddforge.1` AutoGrid executable with complete GPL-licensed source, a
legacy compatibility patch, and an offline build helper in both artifacts. Its
wheel targets `manylinux_2_28_x86_64` (Linux x86-64, glibc 2.28 or newer).
The matching GCC OpenMP runtime is linked statically with its Runtime Library
Exception and complete notices, so no separate `libgomp` installation is needed.
The original executable with unverified corresponding source is excluded. See [Third-party Notices](../explanation/third-party-notices.md#scientific-runtime-dependencies)
for the licence split and source-distribution requirements.

Both distributions were installed together from public PyPI in a fresh Python
3.12 Linux x86-64 environment. Dependency consistency, imports, command help,
the bundled AutoGrid executable and source hashes, and a water/ethanol COSMO-RS
numerical regression passed. This validates these dependency releases, not a
complete public CADDForge bundle installation.

The edited QM and docking sources now require `caddforge-opencosmors==0.0.1`
and `caddforge-unidock-tools==1.1.3`, respectively. These named requirements
replace the previous pinned Git dependencies. The tagged public components and
updated bundle include these requirements; the inherited baselines
do not.

## Maintenance rule

Update explicit package versions, dependency floors, bundle pins, this matrix,
installation examples and release notes together. Keep source tags immutable.
Release metadata checks require the annotated tag version to match the version
already declared in the reviewed source. No version or documentation edits are
needed between a successful branch build and tagging that commit.

## Unreleased Cofoldia development

The standalone `caddforge-structure` package (import `cadd_structure`) adds the
`structure/databases` provisioning tool, the `structure/colabfold-search` MSA tool, the
`structure/cofoldia` campaign workflow (prediction, clustering, GNINA docking,
clustering, `md/minimize` minimization and a third clustering of the minimized
hypotheses as registered
child jobs) and the
`structure/predict` cofolding tool with three engine adapters: OpenFold3 0.5.1 /
OpenBind-0, Boltz-2 (boltz-community 2.15.2) and RoseTTAFold3 (rc-foundry 1.0.0).
Cofoldia runs all three by default (`engines.<engine>.enabled: false` opts out),
with `prediction.gpus_per_engine` parallel GPU jobs per engine (default 1).
User-supplied structural templates (`protein_chains[].templates`, PDB/mmCIF; never
downloaded) are passed to all three engines, and `structure/colabfold-search` reads
queries from FASTA files (`fasta_paths`). Both are covered by the fake-engine tests
and have been checked against the engines' own input parsers. **No GPU prediction
with templates has been run yet.** The public source is in `idorsia/caddforge-structure`.
The planned first version is 0.1.0. Its dependencies are `caddforge-core>=0.27.0`,
`caddforge-docking>=0.8.0`, `caddforge-md>=0.16.0` (for `md/cluster-complexes`,
terminal oxygen repair and ligand-parameter reuse in `md/minimize`),
`gemmi==0.7.5` (MPL-2.0), `posebusters==0.6.5`
(BSD-3-Clause), `numpy`, `pyyaml` and `rdkit`.
Cofolding engines are not Python dependencies; each runs from a verified
conda-pack environment built from a pinned lock under `envs/`:
`openfold3-0.5.1` (Apache-2.0 code and parameters), `boltz-community-2.15.2`
(torch 2.11.0, CUDA 13.0; `MIT AND Apache-2.0 AND BSD-3-Clause`, Boltz-2 parameters
MIT per the boltz-community model card) and `rf3-foundry-1.0.0` (torch 2.11.0,
CUDA 12.8, atomworks 3.0.4; BSD-3-Clause covering code and parameters). Engine
packs and parameters are not redistributed with the package; licence statements
are recorded for review and are not legal advice. Packs built on 2026-12-07 for
the T4L pilot: `cadd-fold-boltz-community-2.15.2_2026-12-07.tar.gz`
(SHA-256 `54359f53b1e93ab1f8ae4db7f70729a6505ae3998b1ed60e33e7b11b5b1024e0`) and
`cadd-fold-rf3-foundry-1.0.0_2026-12-07.tar.gz` (SHA-256
`a504a9d8cd26c0014173f2beaac2604c13bef80df175bd73aade1fa0594593c4`). The
`boltz2_weights` (`hf-6fdef46d`, published LFS digests verified) and `rf3_weights`
(`rf3-foundry-01-24-latest`, SHA-256
`364ef592fd8042a9cf4176d045015190f8322f961ccca38d891b20ca578d3bb0` recorded on
download) catalogue entries were installed and activated with `structure/databases` on
2026-12-07. The T4L L99A pilot completed all 420 GPU predictions across the
three engines on 2026-12-07. It reached 100% execution coverage across 14
microstates. The `colabfold` search environment (ColabFold 1.6.3, MIT, with
MMseqs2 release `20-ae60e`, MIT) is also installed as an environment pack.

### Three-engine T4L pilot (2026-12-07)

Full `structure/cofoldia` pipeline with all three engines, GNINA and `md/minimize`
on T4 lysozyme L99A with the 14 crystal ligands of the sampling benchmark
(181L–188L, 4W53–4W59). Sources: `caddforge-structure` `feature/cofoldia` equivalent
to `7a2daa6` (engine adapters on top of the minimization commit `59389a4`; the
packed sources differ from that commit only by import formatting in two files);
it predates `0bbbe9a` (execution hardening and preference for cofolded
representatives), so hypothesis composition may differ on current sources. Worker
pack `cadd-fold-worker-dev-ens_2026-12-07.tar.gz`
(SHA-256 `1e77a621cc3cab61e6983ca08213f0e956950e2a8c2f9930294c385e14bd036b`).
Settings: seeds `[42, 43]` × 5 samples per engine, `gpus_per_engine: 3` (nine
RTX 5080 jobs), `chunk_size: 7`, cached MSAs, GNINA on CPU with 5 modes,
pocket-restrained minimization with His31 as HIP. The ligands are pre-2021 PDB
complexes and are expected to be in every engine's training data, so the results
measure pipeline behaviour and sampling, not generalisation. Ligand RMSDs are
symmetry-corrected heavy-atom values after pocket C-alpha superposition on the
crystal structure; success is RMSD < 2 Å.

| | OpenFold3 | Boltz-2 | RF3 | Pooled |
| --- | --- | --- | --- | --- |
| Cofolded poses (fatal QC) | 140 (4) | 140 (0) | 140 (1) | 420 (5) |
| Top-1 by the engine's own ranking score | 12/14 | 12/14 | 11/14 | no cross-engine ranking |
| Best usable pose (oracle) | 13/14 | 13/14 | 13/14 | 14/14 |
| Median top-1 / best RMSD (Å) | 0.61 / 0.39 | 0.75 / 0.36 | 0.52 / 0.36 | – / 0.28 |

The pooled oracle reaches 14/14 because n-pentylbenzene (4W58, opened cavity) is
below 2 Å only in a Boltz-2 pose (1.26 Å; OpenFold3 2.94 Å, RF3 2.62 Å).
Downstream: 84 GNINA tasks gave 420 docked poses (top-1 by CNNscore 12/14, oracle
13/14), and cluster #2 kept 222 hypotheses (140 docked, 82 cofolded; by originating
engine Boltz-2 88, RF3 84, OpenFold3 50). Hypotheses: oracle 14/14, largest
cluster 12/14. Minimization finished for 206 hypotheses. The median change of the
crystal RMSD was −0.01 Å, and the largest ligand RMSD reported by `md/minimize`
was 1.0 Å. After minimization the oracle was 13/13 and the largest cluster 10/12.
The pilot predates the post-minimization clustering step (cluster #3); clustering
its 206 minimized hypotheses offline with the cluster #2 settings left 133
clusters (best representative 12/13, largest cluster 9/13).

The campaign took 56.6 min wall time and 1.7 GPU-hours. The phases took:
prediction 26.4 min, cluster #1 3.4 min, docking 9.2 min, cluster #2 1.3 min,
minimization 14.9 min and finalization 1.1 min. Prediction time was set by one
RF3 job on an older host, which took 25.6 min including an 8.7 min first-use pack
unpack. The other eight prediction jobs finished within 21.3 min. Per-engine rates
are listed in the [Structure guide](structure.md#scaling-the-prediction).

Open findings:

- 16 minimizations failed: every hypothesis of o-xylene (11), and 3 for
  isobutylbenzene and 1 each for (R)-sec-butylbenzene and n-hexylbenzene. In each
  case the `md/minimize` charge check rejected the AM1-BCC charges, with a total
  residual of 0.002–0.003 e against a per-atom bound of 0.0001 e. The unminimized
  hypotheses were kept as designed. Coverage was not affected.
- `residual_one_four_overlaps` is set on every minimized hypothesis, so it does
  not discriminate in this setting; its threshold needs review.
- Planning GNINA and minimization children on the CIFS run directory took about
  4 and 10 min, during which no Slurm job was queued.

The Core 0.27.0 candidate adds `caddforge.core.env_cache`
(node-local acquisition of verified environment packs with optional enforcement
of a reviewed digest, sharing the Slurm worker
environment cache layout) and changes `caddforge pack-env` to build archives in a
private directory under `TMPDIR` and publish them with a verified, content-only
copy, so CIFS/SMB destinations that reject `chmod`/`utime` are supported. When a
Slurm job activates an environment pack, inherited variables that point into the
submitting environment prefix (for example `RDBASE`) are now dropped and
`CONDA_PREFIX` names the unpacked environment.
The published Core 0.26.1 lacks these APIs. Structure requires Core 0.27.0 or later.
Core 0.27.0 and MD 0.16.0 are candidate versions. Until both distributions are
published, validate Structure with the matching candidate wheels.

Branch `feature/cofoldia` of `caddforge-md` adds `md/cluster-complexes`, generic joint
receptor–ligand clustering of pose manifests from any producer (Cofoldia
predictions, GNINA poses, crystal structures), and an opt-in `terminal_oxt:
reconstruct` option for `md/minimize` (missing chain-terminal OXT of predicted
structures; the default is unchanged). The last published `caddforge-md`
release remains 0.15.0. Candidate 0.16.0 is unpublished and the bundle pins above remain unchanged. The tool adds `gemmi==0.7.5` (MPL-2.0) and an explicit `scipy>=1.11`
(already present through `scikit-learn`) to the `caddforge-md` runtime
dependencies, and works with the declared core floor (`>=0.24.0`). See the
[MD guide](md.md#cluster-complexes) for criteria, outputs and limitations.

See the [Structure guide](structure.md) for configuration, QC classes and outputs.
