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
| Full bundle | Check each pinned component | Public-index installation and smoke checks are release gates on Linux with Python 3.10 and 3.12. External engines are validated separately. |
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

# Install CADDForge components after the conda environment is complete.
python -m pip install caddforge-core==0.28.1 caddforge-fep==0.13.0
```

Installing conda packages after pip packages have already populated the environment can replace or
downgrade shared dependencies and leave the environment inconsistent. When in doubt, create a fresh
environment and install the conda-managed stack first.

For Slurm jobs, the compute node also needs access to this environment. See the
[Slurm backend guide](../core/slurm.md) for packed-environment and wheelhouse options.

## Install CADDForge packages

Bundle **0.32.0** installs the complete toolbox with GUI integrations, MD minimization
and GaMD, ANNalog, the ML UI, and docs 0.11.0:

```bash
python -m pip install caddforge==0.32.0
python -m pip check
caddforge list-tools
caddforge docs
```

The metadata-only bundle owns no modules or commands. It pins core 0.28.1,
GUI 0.12.0, descriptors 0.15.0, docking 0.9.0, MD 0.17.0, FEP 0.13.0,
docs 0.11.0, data science 0.6.0, ML 0.6.0 and QM 0.4.0.
Documentation authoring and test extras remain outside runtime installations.

For core alone or selected plugins:

```bash
python -m pip install caddforge-core==0.28.1
python -m pip install caddforge-qm==0.4.0
```

Plugins depend directly on `caddforge-core`; Python imports remain `caddforge`.
The [version matrix](../plugins/version-matrix.md) lists compatible components.
The bundle and components use independent `0.x` version sequences; `1.0.0` is
reserved for a stable public API commitment. Release CI targets Linux/Python
3.10 and 3.12; external scientific runtimes require their own validation.

Core includes `conda-pack` for `caddforge pack-env`, which creates managed Slurm
environment archives and checksum sidecars. Update controller and compute-node
environments together and rebuild packs after upgrades. Running processes retain
their original code.

For editable installs, select the release tags before installing the sources:

```bash
git -C ../caddforge-core switch --detach v0.28.1
python -m pip install -e ../caddforge-core
git -C ../caddforge-docking switch --detach v0.9.0
python -m pip install -e '../caddforge-docking[gui]'
```

### Verified selective installations

For managed installations on Ubuntu 24.04 x86_64 with CPython 3.12, bundle
0.32.0 introduces a versioned index on the
[GitHub release](https://github.com/idorsia/caddforge-bundle/releases).
Choose one tested selection. Each includes Core, GUI and the plugin dependencies.
Use `docking-md-fep` for all three together. Combining separate locks may
produce an untested environment. The `md-openmm` profile requests the
`minimize` and `gamd` extras even when a dependency already installs OpenMM.

1. Check the release version, tag commit and GitHub asset SHA-256 against the
   [index contract](https://github.com/idorsia/caddforge-bundle/tree/v0.32.0#selective-release-index-v1).
   Check the exact Core version, Host protocol range and installation target.
2. For offline use, transfer the verified index, independently trusted digest
   and all listed archives. Verify each archive before installation. Provision
   a fresh interpreter, pip, compiler and Python headers for local source builds.
3. Run `python -m pip check` and check Host discovery before switching environments.
   Keep the previous environment and its verified inputs for running jobs and
   rollback. Check external engines and drivers on the execution target separately.

### GaMD

Install GaMD with its supported OpenMM range after provisioning AmberTools:

```bash
python -m pip install 'caddforge-md[gui,gamd]==0.17.0'
```

MD also installs compatible descriptors and docking packages. GUI 0.12.0 provides
GaMD setup, monitoring, checkpoint recovery and independent analysis. See the
[GaMD guide](../plugins/md.md#gamd) for scientific inputs and qualification limits.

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

Bundle `0.32.0` includes docs `0.11.0` automatically. Core-only and selective plugin installations can
install it separately:

```bash
python -m pip install caddforge-docs==0.11.0
caddforge docs
```

After installing a bundle that includes docs, run `caddforge docs` directly.

Installing this package enables the optional `docs` command on Core 0.21.0 or later. It opens
the documentation shipped with the installed docs release and serves until Ctrl+C. The built site
works without internet access or documentation build tools. Use `--host` and `--port` to choose
the listening address, or `--no-browser` to open the printed URL manually. See the
[CLI reference](../core/cli.md#open-documentation).

## GUI extras

The complete bundle includes GUI extras. For selective installations,
install the plugin's GUI extra:

```bash
python -m pip install "caddforge-descriptors[gui]==0.15.0"
python -m pip install "caddforge-docking[gui]==0.9.0"
python -m pip install "caddforge-md[gui]==0.17.0"
python -m pip install "caddforge-fep[gui]==0.13.0"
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
