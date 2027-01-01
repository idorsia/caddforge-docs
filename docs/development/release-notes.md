# Documentation Release Notes

## 0.11.0 — bundle 0.32.0

- Follow the [selective installation guide](../getting-started/installation.md#verified-selective-installations)
  to choose a tested plugin set, verify release metadata and prepare an offline installation.
- The [version matrix](../plugins/version-matrix.md) and installation examples
  now pair bundle 0.32.0 with Docs 0.11.0. Core, GUI and scientific packages
  retain their previous versions.

## 0.10.0 — bundle 0.31.0

- Explain how to negotiate [Host capabilities](../core/host.md), verify
  environment packs, submit Slurm jobs and recover failed pipeline stages
  with Core 0.28.1. Repeated resume requests can now recover the submission
  receipt while children register. Live cluster execution still needs site validation.
- Document [MD 0.17.0](../plugins/md.md) molecular handoffs and
  [FEP 0.13.0](../plugins/fep.md) ABFE settings, series and uncertainty
  matrices. Both plugins require Core 0.28.1 or newer.
- Update installation examples and the [version matrix](../plugins/version-matrix.md).
  Standalone Structure remains at 0.1.0.

## 0.9.0 — bundle 0.30.0 and standalone Structure 0.1.0

- Add [Host API v1](../core/host.md) examples for negotiation, review, job
  recovery, retained results and compatible upgrades.
- Explain the [ABFE extension workflow](../plugins/fep.md#extend-selected-abfe-states),
  its full checkpoint requirements and the limits of pooled estimates.
- Cover trajectory clock handling and GaMD preparation checks.

- Document Structure's database provisioning, cached MSA search, three-engine predictions
  and campaign workflow, including engine-specific confidence and pose provenance.
- Explain engine pack verification, `engine_env_cache_dir`, and how to recover an
  incomplete campaign without discarding completed jobs.
- Document MD's complex clustering, terminal oxygen repair and ligand-parameter
  reuse. The version matrix lists Structure's Core, Docking and MD requirements.

## 0.8.0 — bundle 0.29.0

This bundle pairs GUI and FEP 0.11.0 with docs 0.8.0. It retains the other
published component versions.

- Use the optional reference-analogue checkbox to reserve one ligand slot for a
  close analogue with a vetted direct mapping and the largest measured affinity
  difference among eligible pairs.
- Inspect the recorded evidence for selected and omitted reference comparisons
  in Network or in the CLI planning CSV.
- Find technical settings in collapsible groups and open contextual help with
  a keyboard or touch. The plugin authoring guide documents the schema controls.

## 0.7.0 — bundle 0.28.0

The published bundle updates GUI and FEP to 0.10.0 and docs to 0.7.0. It uses
the existing published versions for every other component.

- Generate affinity-guided Hybrid RBFE maps in Network, review weak connections
  in batches, and compare experimental and computed free energies in Results.
- Use the same network canvas for Hybrid RBFE and SepTop, with a themed edge
  inspector, wheel zoom, tile dragging, and full-screen inspection.
- Open saved Hybrid maps through Inputs. Review shows the embedded receptor's
  provenance and the selected ligand poses.
- Hybrid and SepTop exports share a versioned ZIP container with payload
  checksums. Each tool still reads its own legacy bundles.

## 0.6.0 — bundle 0.27.0

The published bundle selects core 0.26.1, GUI 0.9.0, FEP 0.9.0,
descriptors 0.14.0, ML 0.5.0, and docs 0.6.0. Docking, MD, data science,
and QM retain their published versions.

- Core waits for worker exit before a pipeline recovery can retry or reuse a
  terminal child. The earlier core `v0.26.0` tag failed its Python 3.12 tag
  validation and was not published.
- Dimorphite-DL predicts protonation states with record-level provenance,
  reproducible distributed collection, and a separate audit for failed inputs.
- ANNalog generates analogues with mapped structural classification, optional
  LOMAP scoring, verified distributed reports, and partial SMILES snapshots.
  Install its runtime with the ML `annalog` extra. The bundle enables it.
- Hybrid RBFE runs reviewed ligand networks with OpenFE 1.13.0, publishes
  per-repeat diagnostics, and supports deferred Slurm submission. The GUI adds
  setup warnings, ligand mapping, and network diagnostics.
- Documentation covers the three new workflows and their runtime requirements.

## 0.5.0 — bundle 0.26.0

Published component set: core 0.25.0, GUI 0.8.0, descriptors 0.13.0,
docs 0.5.0 and bundle 0.26.0. Docking 0.8.0, MD 0.15.0, FEP 0.8.0,
data science 0.5.0, ML 0.4.0 and QM 0.3.0 retain their published versions.

- Core adds opt-in tool-declared distribution, immutable chunk plans, Slurm arrays,
  verified collection and reviewed recovery. Pipeline coordinators can run on
  Slurm with file-only execution-family declarations; scientific workers do not
  access the central registry. Legacy scatter remains available.
- GUI adds distribution controls for declared tools, pipeline coordinator settings
  and a distinct submission-preparation phase before scheduler acknowledgement.
- Descriptors adds distributed PhESa for all candidate sources and reference modes,
  retaining exact candidate/reference pairs, source indices and verified inputs.
- GUI and descriptors require core >=0.25.0; descriptors' GUI extra requires
  GUI >=0.8.0. The bundle pins this component set.
- Documentation updates configuration, authoring, installation and public API
  references. Packaging tests and native scientific qualification are recorded
  separately in the release audit.

## 0.4.0 — bundle 0.25.0 component set

This release documents core 0.24.0, GUI 0.7.0, descriptors 0.12.0, docking 0.8.0,
MD 0.15.0 and FEP 0.8.0. Data science 0.5.0, ML 0.4.0 and QM 0.3.0 are unchanged.
See the [version matrix](../plugins/version-matrix.md#component-versions).

- Core: shared workbench metadata, reporting and measured progress, durable
  submission/recovery, preparation pipelines, verified publication, optional exports
  and artifact retirement.
- GUI: complete schema-based setup, compute profiles, durable drafts, job actions,
  exact molecular scenes, interactive trajectory/time-series/matrix views, native
  settings controls and paired PheSA alignment results.
- Descriptors: candidate SMILES-file inputs, standard lifecycle reporting and exact
  candidate/reference alignment provenance with separate SDF record indices.
- Docking: common GNINA, UniDock and iDockYa pose manifests, shared result handling
  and optional preparation for rigid PDB receptors.
- MD: GaMD GUI setup, checkpoint continuation, calibration diagnostics, verified
  XTC archives and independent analysis; plain MD and reusable trajectory analysis;
  strict structure-preparation chemistry records; and continuous-coordinate OpenBPMD
  dynamics/scoring with checksummed CV agreement and native score definitions.
- MD compatibility: periodic trajectory reconstruction uses shared explicit-bond
  traversal across supported MDTraj versions. Scientific output scans prune private
  snapshot/input directories before descent, preventing cleanup races on Python 3.10
  while preserving errors for inaccessible scientific outputs.
- FEP: ABFE/RBFE workbench setup and monitored execution, reviewed engine settings,
  recorded convergence/matrix diagnostics and capability-qualified OpenFE reporting.
- Packaging: explicit release versions are declared before branch CI and must match
  annotated release tags. Bundle 0.25.0 pins the complete set and enables descriptors'
  GUI extra alongside the existing user-facing extras.
- Documentation: refresh installation, API reference, plugin pages, examples and
  third-party attribution for the same component set.

## 0.3.1

Documented core 0.23.0 task graphs and MD 0.14.0 GaMD, including the shared NPT
pilot, independent replicas, resilient scratch publication, checkpoint recovery,
XTC/DCD exports and fixed-bias reweighting qualifications. Bundle 0.24.0 included
that component set. The current versions above include the subsequent workbench,
reporting, preparation and scientific correctness updates.

## Bundle 0.23.1 publication follow-up

Bundle `v0.23.1` identifies commit `67b85488ec11`; its wheel and source
distribution are published on [PyPI](https://pypi.org/project/caddforge/0.23.1/).
It retains the `0.23.0` component pins. The earlier `v0.23.0` full-install job
exhausted runner storage and prevented that bundle version's publication.

- Remove unused Android/.NET SDKs before full-install CI, pass explicit pip
  `--no-cache-dir` flags, and report disk usage on success or failure.
- Run ownership-migration tests with the exact pinned core wheel from public
  PyPI, without cross-repository checkout or source-version overrides.
- Previously recorded local validation passed 32 bundle packaging, metadata and
  migration tests on Python 3.10/3.12. The unchanged component set also passed
  public-index installation, 26-tool/three-GUI-extension discovery, configuration
  templates, assets and local workflow/result persistence. These historical
  results do not validate later bundle releases or external engines.

## 0.3.0

Documentation source tag: `v0.3.0`. Published on
[PyPI](https://pypi.org/project/caddforge-docs/0.3.0/).

### Public component source tags

- Core `v0.22.0`, QM `v0.3.0`, ML `v0.4.0`, GUI `v0.6.0`, data science
  `v0.5.0`, descriptors `v0.11.0`, FEP `v0.7.0`, docking `v0.7.0`, and
  MD `v0.13.0` identify the reviewed public source commits recorded in the
  [version matrix](../plugins/version-matrix.md).
  The latest publication check on 2026-10-19 confirms that all these component
  versions, including MD `0.13.0` and docs `0.3.0`, are available on PyPI.

- Core CI installs the `[test]` extra, including RDKit for hydrogenation
  coverage, and its help assertions handle plain and styled terminal output.
  QM uses the published `caddforge-opencosmors==0.0.1` dependency and
  `pyocl-idor>=0.8.3` with Java 21 or newer.

- MD tests support Python 3.10 through the conditional `tomli` backport.
  Its installed-wheel runner preserves declared pytest markers while excluding
  checkout runtime sources.

### Documentation and packaging

- Record verified package-index availability, update current installation and
  migration examples, and generate API provenance from the version matrix.
- Normalize ANSI formatting in CLI error assertions and cover plain and styled
  output. The wheel CI job installs the declared `[test]` extra.

- Standardize package CI on tested wheels, Python 3.10/3.12, release metadata
  checks, and tag-triggered PyPI Trusted Publishing. Add docs package releases
  alongside opt-in Pages, run bundle migration tests with core sources, and
  derive packaging expectations from current metadata instead of inherited pins.

- Install PyOCL using the public `pyocl-idor>=0.8.3` distribution; Python imports
  remain `pyocl`. Provision Java 21 in affected CI workflows and document the
  Java 21 or newer runtime requirement.

- Start new public repositories without earlier development history. New public
  component tags and verified publication status are recorded above. Documentation
  continued its version sequence at `0.3.0`; the first public bundle tag was
  subsequently assigned `v0.23.0`, followed by published patch `v0.23.1`.
- Declare MIT licensing and ship project and third-party licence texts.
- Remove ESOL and Glide / Glide WS integrations from the public component sources.
- Pin the documentation theme to the reviewed assets and reject unreviewed theme
  versions or non-English search assets.

The notes below describe inherited development milestones, not tags or releases
in the new public repositories. See the [version matrix](../plugins/version-matrix.md).

## 0.2.1

- Document bundle `0.22.0`, which includes `caddforge-docs==0.2.1` and the
  `caddforge docs` command by default.
- Keep documentation authoring and test extras outside the runtime bundle.
- Update installation examples, CLI guidance, the version matrix, and release ordering.
- Retain separate docs installation instructions for bundle `0.21.0`, core-only,
  and selective plugin environments.

This inherited milestone does not establish a new public release or publication.

## 0.2.0

This inherited milestone introduced the packaged documentation. New public
package releases and public site deployment remain separate actions.

### Installed documentation

- Added the optional `caddforge docs` command, registered only when this package is installed.
- Ship a complete static site with search, assets, and downloadable examples for offline viewing.
- Support `--host`, `--port`, and `--no-browser`, including IPv4, IPv6, and hostnames.
- Build the site into wheels and editable installations; source distributions contain everything
  needed to rebuild it. Reinstall after source edits to refresh the installed view.

### Guides and reference

- Added runnable CLI and Python tutorials using synthetic table data and a two-stage core pipeline.
- Added configurations for 26 documented scientific workflows and eight advanced pipeline templates.
- Added job, scatter, troubleshooting, GUI, reproducibility, contributor, and security guidance.
- Generate the public core API reference from an explicit source allowlist without importing plugins.
- Document core `0.21.0`, bundle `0.21.0`, and the latest tagged public plugins, including MD terminal
  policies and encoded PheSA references.
- Forward declared runtime inputs in Python submission examples so compressed inputs use core staging.

### Validation and publication

- Check local links and anchors, example syntax and schemas, and packaged artifacts.
- Validate GitHub branch/tag pushes; Pages deployment remains opt-in and
  limited to the default branch after validation.
- Keep scientific engine validation distinct from template schema checks and lightweight tutorials.
- Record outstanding licensing, public-index dependency, hosting, and reporting-route prerequisites
  in the [release checklist](release-readiness.md).
