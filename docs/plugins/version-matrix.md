# CADDForge Version Matrix

These docs describe published packages, locally tagged source releases and the
next bundle target. Annotated source tags identify reviewed revisions;
package-index publication and remote tag pushes are recorded separately. Inherited
baselines are the copied versions. The current published bundle is **0.23.1**,
tagged `v0.23.1`, and pins the released component versions below.

## Published bundle component set

| Distribution | Inherited baseline | Released version | Public commit / tag | Package-index publication |
| --- | --- | --- | --- | --- |
| `caddforge-core` | `0.21.0` | `0.22.0` | `d7c5f210fea8` / `v0.22.0` | [Published on PyPI](https://pypi.org/project/caddforge-core/0.22.0/) |
| `caddforge-datascience` | `0.4.0` | `0.5.0` | `403c1af1e466` / `v0.5.0` | [Published on PyPI](https://pypi.org/project/caddforge-datascience/0.5.0/) |
| `caddforge-descriptors` | `0.10.1` | `0.11.0` | `728f9e9fddd0` / `v0.11.0` | [Published on PyPI](https://pypi.org/project/caddforge-descriptors/0.11.0/) |
| `caddforge-docking` | `0.6.1` | `0.7.0` | `2410dbc387f5` / `v0.7.0` | [Published on PyPI](https://pypi.org/project/caddforge-docking/0.7.0/) |
| `caddforge-fep` | `0.6.0` | `0.7.0` | `d44dcf342b6f` / `v0.7.0` | [Published on PyPI](https://pypi.org/project/caddforge-fep/0.7.0/) |
| `caddforge-gui` | `0.5.0` | `0.6.0` | `c73c1155ef4a` / `v0.6.0` | [Published on PyPI](https://pypi.org/project/caddforge-gui/0.6.0/) |
| `caddforge-md` | `0.12.1` | `0.13.0` | `8668328affe3` / `v0.13.0` | [Published on PyPI](https://pypi.org/project/caddforge-md/0.13.0/) |
| `caddforge-ml` | `0.3.0` | `0.4.0` | `132459f04fdf` / `v0.4.0` | [Published on PyPI](https://pypi.org/project/caddforge-ml/0.4.0/) |
| `caddforge-qm` | `0.2.1` | `0.3.0` | `fb24d32fc966` / `v0.3.0` | [Published on PyPI](https://pypi.org/project/caddforge-qm/0.3.0/) |
| `caddforge` | `0.22.1` | `0.23.1` | `67b85488ec11` / `v0.23.1` | [Published on PyPI](https://pypi.org/project/caddforge/0.23.1/) |
| `caddforge-docs` | `0.2.1` | `0.3.0` | `f3a7910c57d3` / `v0.3.0` | [Published on PyPI](https://pypi.org/project/caddforge-docs/0.3.0/) |

The eleven CADDForge distribution release pages were checked on **2026-10-19**.
All ten pinned components and bundle `0.23.1` have published wheels and source
distributions on PyPI. The release tags were checked in the local repositories.
Bundle source tag `v0.23.0` remains unchanged; its
Python 3.10 full-install job exhausted runner storage and prevented publication.
Patch `0.23.1` retains the same component pins and reduces CI disk usage.

## Next release targets

Core `v0.23.0`, MD `v0.14.0` and docs `v0.3.1` are **annotated local source
tags**, created on 2026-10-19. They have not been pushed or published by this
work. Bundle `v0.24.0` remains planned and has not been created.

| Distribution / repository | Published version | New source version | Source commit / tag and status | Scope |
| --- | --- | --- | --- | --- |
| `caddforge-core` | `0.22.0` | **`0.23.0`** | `7b8fa521d0a3` / `v0.23.0` — annotated locally; publication pending | Shared dependent-task execution, durable attempts and submission reconciliation, repeat finalization, verified artifact publication, combined graph logs and stage progress helpers. |
| `caddforge-md` | `0.13.0` | **`0.14.0`** | `aa876ef0f1b1` / `v0.14.0` — annotated locally; publication pending | New GaMD tool, independent replicas, shared pilot preparation, resilient scratch execution, XTC-default/DCD-selectable exports, and analysis diagnostics; requires core `>=0.23.0`. |
| `caddforge-docs` | `0.3.0` | **`0.3.1`** | Release commit identified by annotated local `v0.3.1`; publication pending | Documentation and API-reference refresh for the new core/MD behavior, examples, attribution and corrected release status. |
| `caddforge` / `caddforge-bundle` | `0.23.1` | **`0.24.0`** | `v0.24.0` — planned; tag not created | Next component set with core `0.23.0`, MD `0.14.0` and docs `0.3.1`; all other component pins retained. |

Core and MD gain new functionality, so their source versions advance by a minor
release. Docs refreshes content without changing the viewer's API, so its source
version advances by a patch release. The bundle's new component set advances its minor
version. Unchanged components and maintained third-party distributions reuse
their existing tags and versions; they do not need new releases for this work.

Docs `project.version` is now `0.3.1`, matching its annotated tag. Its commit
is resolved by `git rev-parse 'v0.3.1^{commit}'`; this avoids a self-referential
commit hash inside the tagged documentation. Core and MD derive their versions
from their respective source tags without version overrides.

Before tagging the bundle, set its version to `0.24.0` and update its three
affected exact pins. The next MD pin
is `caddforge-md[gui,minimize,gamd]==0.14.0`, enabling the GaMD runtime bounds
alongside the existing user-facing extras. Other component extras stay unchanged.
The current bundle
metadata remains `0.23.1` with the released pins above. Build core and MD from
their actual tags, publish core before MD, publish docs, and validate the complete
new bundle before publishing it last. Record remote tag pushes and package-index
publication only when verified. Earlier local wheel overrides are validation
artifacts, not releases.

## Released component set and validation

The public snapshot removes ESOL from descriptors and Glide / Glide WS from
docking, including their Python exports and GUI integrations. Those interfaces
are not available in this source tree. The copied MD fixes and encoded PheSA
reference support remain present. The migrated plugin releases above require
`caddforge-core>=0.21.0`; the edited MD source requires `>=0.23.0`.

Bundle `0.23.1` pins the new public component versions above. Its
default installation includes docking/FEP/MD GUI integrations, MD minimization,
ML UI dependencies, and the built documentation viewer without documentation
authoring or test extras. All 32 `0.23.1` wheel tests passed on Python 3.10 and
3.12. The unchanged component set previously passed clean public-PyPI installation
checks locally as bundle `0.23.0` on both versions: `pip check`, all 26
tools and three GUI extensions, configuration templates, GUI assets, installed
docs, and local workflow/result persistence. External scientific engines and
model weights were not exercised. GitHub release checks still run before publishing.

Continue each package's existing version sequence and choose unused versions
after checking existing artifacts. The bundle's `0.x` series remains initial
development; `1.0.0` is reserved for a future stable public API commitment.
Bundle and component versions evolve independently.

## PyOCL runtime dependency

The edited QM, descriptors, and docking sources require the public
[`pyocl-idor`](https://pypi.org/project/pyocl-idor/) distribution, version `0.8.3`
or newer. The Python import package remains `pyocl`. Java 21 or newer is required.
The new public component releases and bundle pins include this
dependency change; the inherited baselines do not.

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

When the reviewed sources are committed and tagged, replace the pending entries
with the actual public versions, commits, and tags, and record publication status
separately. Update bundle pins, installation examples, plugin callouts, and release
notes in the same release work. Do not recreate historical tags on new initial
commits or label inherited baselines as releases of this snapshot.

Local validation may use temporary VCS version overrides at the inherited
baselines. Such overrides do not assign release versions; never publish those
validation artifacts.

## Unreleased GaMD development

Working-tree changes target `caddforge-core` **0.23.0** (generic dependent task
execution, durable worker attempts/handles, shared repeat finalization and verified artifact publication) and
`caddforge-md` **0.14.0** (`md/gamd`, including resilient scratch execution,
combined logs, verified shared chemical preparation, complete trajectories,
`trajectory_format: xtc` by default with optional DCD, and RMSD diagnostics).
Annotated local tags `v0.23.0` and `v0.14.0` identify the core and MD source
releases; they have not been pushed or published by this work. The MD source
requires `caddforge-core>=0.23.0`; install matching tagged source wheels together.
Docs **0.3.1** is tagged locally, and bundle **0.24.0** remains the associated
[next release target](#next-release-targets). The published bundle pins above
remain unchanged pending tested component releases. See the [GaMD guide](md.md#gamd-unreleased) for runtime dependencies,
scientific qualification limits and the pinned MIT integrator attribution.

## Unreleased GUI workbench compatibility

The approved GUI redesign is current source work after the tags listed above. No new
release tag, remote push or package-index publication was performed for this work.
The development dependency floors are `caddforge-core>=0.23.1.dev0` for the GUI and the modified docking, MD and FEP
source workflows, and
`caddforge-gui>=0.6.1.dev0` for the docking, MD and FEP GUI extras. These identify the
coordinated source builds; they are not claims of published releases. The earlier
core `v0.23.0` source tag does not include the version 2 GUI metadata contracts.

Install these current source checkouts together when testing the workbench. Published
bundle pins remain unchanged; choose and test released component pins before a future
bundle publication. Release core before GUI, followed by the plugins that expose the
new workbench contracts. The locally bundled molecular viewer is Mol* 5.11.0, with its
MIT licence and bundled upstream notices included in the GUI distribution.

The same coordinated unreleased sources now include standardized worker logging and
progress for all six exposed tools, plus GaMD reporting alignment. They add inherited
reporting settings, version 2 stage snapshots, shared CLI/GUI engine-log discovery
and callable RBFE edge workers. These additions require matching current core and
plugin source builds; no additional version/tag or package-index release is claimed.

The unreleased descriptors PheSA integration also requires coordinated core, GUI and
descriptors source builds with the same development dependency floors. It adds
candidate SMILES files, stage progress/ETA and exact molecular alignment views.
No new release tags or published artifacts are claimed; published bundle pins remain unchanged.
