# Documentation Release Notes

## 0.3.1 — tagged locally, publication pending

Annotated documentation source tag: `v0.3.1`. The associated source tags are
core `v0.23.0` at `7b8fa521d0a3` and MD `v0.14.0` at `aa876ef0f1b1`.
All three tags are local; they have not been pushed or published by this work.
Bundle `v0.24.0` remains planned, not created. See the
[version matrix](../plugins/version-matrix.md#next-release-targets).

- Document `md/gamd` for solvated proteins and protein–ligand complexes, including
  the shared conventional NPT volume pilot, independent replicas, protocol
  phases, scientific checks and fixed-bias reweighting limits.
- Explain verified pilot parameter reuse, scratch staging, resilient log/artifact
  synchronization, checkpoint resume and the terminal analysis job.
- Document combined parent logs with UTC timestamps, progress, heartbeats and
  measured stage-local ETAs. Refresh the generated core API reference for the
  shared lifecycle, task-graph and observability helpers.
- Document `trajectory_format: xtc` as the default, optional DCD, topology and
  complete production exports, replica boundaries and analysis-only conversion.
  Explain the existing downstream DCD timing limitations; those fixes remain
  follow-up work.
- Explain sparse RMSD free-energy profiles and the separate raw CV time traces
  and distributions. Preserve sampling thresholds and scientific qualifications.
- Add the GaMD example and integrator licence/attribution within the existing MD
  package page. Distinguish the annotated local source tags from published
  packages and the still-planned next bundle.
- Recheck release pages on 2026-10-19: bundle `0.23.1` and its ten pinned
  components are published. Correct the stale pending-publication guidance in
  installation instructions and release pages. The published `0.3.0` docs retain
  the older snapshot embedded in their wheel.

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
  results do not validate the planned `0.24.0` bundle or external engines.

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
