# Installation

CADDForge packages require Python 3.10 or newer.

## Choose the smallest environment for your task

For the introductory table tutorial, core plus `caddforge-datascience` is sufficient;
no molecular simulation environment is needed. For the generic pipeline tutorial,
core alone is sufficient. Scientific plugin extras do not install every external
engine, GPU driver, or prepared input dataset.

| Component | Declared Python support | Validation / runtime scope |
| --- | --- | --- |
| Core and docs | Python 3.10+ | Package CI targets Linux/Python 3.10 and 3.12; local documentation checks also use 3.13 |
| Full bundle | Check each pinned component | Clean public-PyPI installation and smoke checks passed on Linux/Python 3.10 and 3.12; external engines are separate |
| Scientific tools | Check plugin and engine requirements | External binaries, platform/GPU support, and conda stacks vary; this is not a claim of universal support |

## Install conda-managed scientific stacks first

If a plugin recommends installing scientific dependencies with conda, install those conda packages
before installing any pip packages, including `caddforge`.

Recommended order:

```bash
conda create -n caddforge python=3.10
conda activate caddforge

# Install heavy scientific/runtime packages first.
conda install -c conda-forge openfe openff-toolkit rdkit pdbfixer openmm

# Install published CADDForge components after the conda environment is complete.
python -m pip install caddforge-core==0.22.0 caddforge-fep==0.7.0
```

Installing conda packages after pip packages have already populated the environment can replace or
downgrade shared dependencies and leave the environment inconsistent. When in doubt, create a fresh
environment and install the conda-managed stack first.

For Slurm jobs, the compute node also needs access to this environment. See the
[Slurm backend guide](../core/slurm.md) for packed-environment and wheelhouse options.

## Install CADDForge packages

Bundle `0.23.1`, tagged `v0.23.1`, is published on
[PyPI](https://pypi.org/project/caddforge/0.23.1/) and pins the public components,
including docs `0.3.0`. This command installs the complete released toolbox, including
GUI integrations, MD minimization, ML UI dependencies, and installed documentation:

```bash
python -m pip install caddforge
```

The metadata-only `caddforge` bundle installs no modules or commands itself.
Bundle `0.23.1` pins core `0.22.0`, data science `0.5.0`, descriptors `0.11.0`,
docking `0.7.0`, FEP `0.7.0`, GUI `0.6.0`, MD `0.13.0`, ML `0.4.0`, QM `0.3.0`,
and docs `0.3.0`. These component versions are tagged and published on PyPI.
Documentation authoring and test extras are excluded from the runtime bundle.

For core alone or selected plugins:

```bash
python -m pip install caddforge-core==0.22.0
python -m pip install caddforge-qm==0.3.0
```

Plugins depend directly on `caddforge-core` and install it automatically. Python imports
remain `caddforge` and CLI commands remain `caddforge ...`.

The bundle and all ten pinned component versions are published on PyPI, checked
on 2026-10-19.
Full-bundle release validation targets Linux on Python 3.10 and 3.12. Installing
Python plugins does not install external scientific engines.

The bundle's `0.x` series remains initial development: its public API and supported
component set may change. Version `1.0.0` is reserved for a future stable API commitment.
The [version matrix](../plugins/version-matrix.md) records tags and publication status.

The core package includes `conda-pack` as a dependency. This provides `caddforge pack-env`, which
creates managed Slurm environment archives and checksum sidecars without a separate `conda-pack`
installation step.

For editable installs from checkouts containing the public tags, select the
versions in the [version matrix](../plugins/version-matrix.md) and install
without version overrides:

```bash
git -C ../caddforge-core switch --detach v0.22.0
python -m pip install -e ../caddforge-core
git -C ../caddforge-docking switch --detach v0.7.0
python -m pip install -e "../caddforge-docking[gui]"
```

For the released MD behavior, use a checkout containing `v0.13.0`:

```bash
git -C ../caddforge-md switch --detach v0.13.0
python -m pip install -e ../caddforge-md
```

### Unreleased GaMD sources

GaMD and the new task-graph/progress behavior target core `0.23.0` and MD
`0.14.0`. These tags are planned, not yet available; the published `0.23.1`
bundle and MD `0.13.0` do not contain GaMD. Install the matching reviewed
development checkouts together after provisioning AmberTools and OpenMM:

```bash
SETUPTOOLS_SCM_PRETEND_VERSION=0.23.0+local \
python -m pip install -e ../caddforge-core
SETUPTOOLS_SCM_PRETEND_VERSION=0.14.0+local \
python -m pip install -e '../caddforge-md[gamd]'
```

Use a clean development environment. These command-scoped overrides mark the
untagged checkouts as local validation builds and satisfy MD's core `>=0.23.0`
requirement; they do not assign releases. Never publish these local builds.
For actual release artifacts, use the planned tags after they exist, without
version overrides. See the [next release targets](../plugins/version-matrix.md#next-release-targets)
for docs `0.3.1`, bundle `0.24.0` and release ordering. Reinstall the updated
packages and rebuild packed Slurm environments after source changes.

Published artifacts must use their actual public release versions. Temporary
VCS version overrides are only for local validation, never for publishing.

After installation, verify plugin discovery:

```bash
caddforge list-tools
```

## External software

Some plugins call external scientific software that is not installed by the Python package. Examples
include docking engines, QM programs, and MD engines. Check the plugin pages for
tool-specific runtime requirements.

## PyOCL and Java

QM, descriptors, and docking install the public `pyocl-idor>=0.8.3` distribution.
MD can use it through those plugins, and the complete bundle includes it
indirectly. The Python import package remains `pyocl`.

Install Java 21 or newer and point `JAVA_HOME` to that installation. The affected
GitHub workflows already provision Java 21. To check the Python package and JVM
in the same environment:

```bash
python -m pip show pyocl-idor
java -version
python -c "import pyocl; print(pyocl.__version__)"
```

A JVM lookup or class-version error indicates a missing, misconfigured, or older
Java runtime; see [troubleshooting](../how-to/troubleshooting.md#pyocl-or-java-fails).

## Documentation package

Bundle `0.23.1` includes docs automatically. Documentation `0.3.0` is
tagged and published on PyPI. Core-only and selective plugin installations can
install it separately:

```bash
python -m pip install caddforge-docs
caddforge docs
```

After installing a bundle that includes docs, run `caddforge docs` directly.

Installing this package enables the optional `docs` command on core 0.21.0 or later. It opens
the documentation shipped with the installed docs release and serves until Ctrl+C. The built site
works without internet access or documentation build tools. Use `--host` and `--port` to choose
the listening address, or `--no-browser` to open the printed URL manually. See the
[CLI reference](../core/cli.md#open-documentation).

## GUI extras

The complete bundle includes GUI extras. For selective installations,
install the published plugin's GUI extra:

```bash
python -m pip install "caddforge-docking[gui]"
python -m pip install "caddforge-md[gui]"
python -m pip install "caddforge-fep[gui]"
```

## Migrating an existing installation

Prefer a fresh environment. To migrate the former core distribution in place,
install the renamed core and upgrade every retained plugin to its public release.
The example below retains docking and QM; adapt that list to your environment:

```bash
python -m pip uninstall caddforge
python -m pip install --upgrade caddforge-core caddforge-docking caddforge-qm
python -m pip check
caddforge list-tools
```

For a minimal installation, install `caddforge-core` instead and upgrade every retained
plugin to its migrated release. Keep older plugin releases in their original
environments: they depend on the legacy
`caddforge` core distribution. Do not install both old and renamed core distributions,
because they own the same Python files. If both were installed, remove the old
`caddforge` distribution and force-reinstall `caddforge-core` afterwards.

`importlib.metadata.version("caddforge-core")` reports the runtime version;
`version("caddforge")` reports the optional bundle version. MD provenance distinguishes
both. Historical configuration, registry, result, and provenance records remain readable.
Uninstalling the new bundle does not uninstall its dependencies.
