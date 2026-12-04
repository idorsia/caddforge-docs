# CADDForge Version Matrix

Candidate bundle **0.26.0** selects the component versions below. The bundle is a metadata-only
installer; `caddforge-core` owns the Python package and CLI. Component versions evolve
independently. The `0.x` series permits API changes; `1.0.0` is reserved for a stable
public API commitment.

## Component versions

| Distribution | Release version | Source tag | Bundle extras |
| --- | --- | --- | --- |
| `caddforge-core` | **`0.25.0`** | `v0.25.0` | None |
| `caddforge-gui` | **`0.8.0`** | `v0.8.0` | None |
| `caddforge-descriptors` | **`0.13.0`** | `v0.13.0` | `gui` |
| `caddforge-docking` | **`0.8.0`** | `v0.8.0` | `gui` |
| `caddforge-md` | **`0.15.0`** | `v0.15.0` | `gui,minimize,gamd` |
| `caddforge-fep` | **`0.8.0`** | `v0.8.0` | `gui` |
| `caddforge-docs` | **`0.5.0`** | `v0.5.0` | None |
| `caddforge-datascience` | **`0.5.0`** | `v0.5.0` | None |
| `caddforge-ml` | **`0.4.0`** | `v0.4.0` | `ui` |
| `caddforge-qm` | **`0.3.0`** | `v0.3.0` | None |
| `caddforge` / `caddforge-bundle` | **`0.26.0`** | `v0.26.0` | Component extras above |

The exact installation contract is `project.dependencies` in
[`caddforge-bundle/pyproject.toml`](https://github.com/idorsia/caddforge-bundle/blob/main/pyproject.toml).
Install the complete set with `python -m pip install caddforge==0.26.0`.
The bundle enables descriptors, docking, FEP and MD GUI integrations, MD minimization
and GaMD, ML UI support, and the offline documentation viewer. It excludes authoring
and test extras and the separately installed private plugin.

## Compatibility

GUI 0.8.0 and descriptors 0.13.0 require **core >=0.25.0**.
Descriptors' GUI extra requires **GUI >=0.8.0**. Unchanged docking 0.8.0,
MD 0.15.0 and FEP 0.8.0 retain their declared core >=0.24.0 and GUI >=0.7.0
minimums. MD retains descriptors >=0.12.0 and docking >=0.8.0.
Docs retains core >=0.21.0 for CLI extension registration. Bundle 0.26.0
selects core 0.25.0 and the exact component versions above.

The five new versions and their source tags in this table are **prepared candidates**;
they are not yet tagged or published. Existing component tags remain published.
Publication requires approval of the validated release plan and successful CI.

Update controller and allocated worker environments together and rebuild Slurm
environment packs. Existing processes keep their original code and reporting.
Scientific engines, AmberTools, Java, model weights and GPU drivers remain separate
runtime prerequisites; package installation does not establish scientific validity.

## Changes in this component set

- Core 0.25.0 adds declared distribution, Slurm array submission and collection,
  execution-family reconciliation, reviewed recovery and cluster pipeline coordinators.
- GUI 0.8.0 exposes distribution and coordinator compute settings with durable
  submission preparation and acknowledgement.
- Descriptors 0.13.0 partitions PhESa candidates while preserving exact candidate,
  reference and source-record identities and verified reusable inputs.
- Docs 0.5.0 covers this set and updates the generated public API reference.
- Docking, MD, FEP, data science, ML and QM retain their published versions.

## Release order and validation

Release core → GUI → descriptors → docs → bundle. Unchanged components are reused from PyPI.
For each repository, push `main` first and wait for branch CI. Create an annotated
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

## Unreleased Dimorphite-DL development

The descriptors source adds `descriptors/dimorphite` for predicted protonation
states over a pH window. It requires `dimorphite-dl>=2.1.0,<3` (Apache-2.0)
and uses the existing core 0.25.0 distribution APIs. The published descriptor
and bundle versions in the table above remain current.
See the [Dimorphite guide](descriptors.md#dimorphite-unreleased).

## Unreleased ANNalog development

The ML source adds `ml/annalog` and uses the distribution APIs in
`caddforge-core>=0.25.0`. Install the model runtime through
`caddforge-ml[annalog]`. Published component and bundle versions are listed
above. See the [ANNalog guide](ml.md#annalog).
