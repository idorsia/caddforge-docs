# CADDForge Version Matrix

Bundle **0.25.0** installs the component versions below. The bundle is a metadata-only
installer; `caddforge-core` owns the Python package and CLI. Component versions evolve
independently. The `0.x` series permits API changes; `1.0.0` is reserved for a stable
public API commitment.

## Component versions

| Distribution | Release version | Source tag | Bundle extras |
| --- | --- | --- | --- |
| `caddforge-core` | **`0.24.0`** | `v0.24.0` | None |
| `caddforge-gui` | **`0.7.0`** | `v0.7.0` | None |
| `caddforge-descriptors` | **`0.12.0`** | `v0.12.0` | `gui` |
| `caddforge-docking` | **`0.8.0`** | `v0.8.0` | `gui` |
| `caddforge-md` | **`0.15.0`** | `v0.15.0` | `gui,minimize,gamd` |
| `caddforge-fep` | **`0.8.0`** | `v0.8.0` | `gui` |
| `caddforge-docs` | **`0.4.0`** | `v0.4.0` | None |
| `caddforge-datascience` | **`0.5.0`** | `v0.5.0` | None |
| `caddforge-ml` | **`0.4.0`** | `v0.4.0` | `ui` |
| `caddforge-qm` | **`0.3.0`** | `v0.3.0` | None |
| `caddforge` / `caddforge-bundle` | **`0.25.0`** | `v0.25.0` | Component extras above |

The exact installation contract is `project.dependencies` in
[`caddforge-bundle/pyproject.toml`](https://github.com/idorsia/caddforge-bundle/blob/main/pyproject.toml).
Install the complete set with `python -m pip install caddforge==0.25.0`.
The bundle enables descriptors, docking, FEP and MD GUI integrations, MD minimization
and GaMD, ML UI support, and the offline documentation viewer. It excludes authoring
and test extras and the separately installed private plugin.

## Compatibility

GUI 0.7.0, descriptors 0.12.0, docking 0.8.0, MD 0.15.0 and FEP 0.8.0 require
**core >=0.24.0**. Their GUI integrations require **GUI >=0.7.0**.
MD also requires **descriptors >=0.12.0** and **docking >=0.8.0**.
Docs retains its lightweight runtime minimum of core >=0.21.0 for CLI extension
registration; bundle 0.25.0 selects core 0.24.0. Data science, ML and QM retain their
existing release versions.

Update controller and allocated worker environments together and rebuild Slurm
environment packs. Existing processes keep their original code and reporting.
Scientific engines, AmberTools, Java, model weights and GPU drivers remain separate
runtime prerequisites; package installation does not establish scientific validity.

## Changes in this component set

- Core 0.24.0 adds the shared scientific workbench contracts, reporting, durable
  recovery, optional preparation pipelines, verified publication and artifact retirement.
- GUI 0.7.0 provides schema-driven setup, Local/Slurm compute profiles, durable
  drafts, job operations, exact molecular scenes, trajectory and matrix diagnostics,
  native settings controls and candidate/reference alignment views.
- Descriptors 0.12.0 adds PheSA workbench setup, candidate SMILES files, measured
  candidate progress and exact per-candidate reference pairs.
- Docking 0.8.0 exposes GNINA, UniDock and iDockYa through the shared workbench,
  with exact pose manifests and optional rigid-PDB receptor preparation.
- MD 0.15.0 integrates GaMD setup, calibration, analysis and checkpoint recovery;
  plain MD and reusable trajectory analysis; verified structure-preparation handoffs;
  and continuous-coordinate OpenBPMD scoring with checksummed CV validation.
- FEP 0.8.0 adds shared ABFE/RBFE workbench execution, reviewed native protocol
  settings, recorded diagnostics and capability-qualified OpenFE progress observation.
- Docs 0.4.0 covers this complete set, including APIs, installation, examples,
  attribution and the common tool-authoring contract.

## Release order and validation

Release core → GUI → descriptors → docking → MD → FEP → docs → bundle.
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
