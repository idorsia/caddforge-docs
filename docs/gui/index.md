# GUI

Package: `caddforge-gui`

!!! info "Public source tag"
    This page describes `caddforge-gui` `0.6.0`, tagged as `v0.6.0`.
    Published on PyPI; see the [version matrix](../plugins/version-matrix.md).

The GUI package provides a FastAPI server, REST/SSE API, static frontend assets, and a plugin GUI
extension runtime.

!!! note "Unreleased scientific workbench"
    Current source adds a redesigned shared job builder and results workspace across
    core, GUI, docking, MD and FEP. These coordinated changes are not part of the
    published version named above. The workbench uses complete model schemas, shared
    local/Slurm settings, retained drafts and explicit pose/receptor manifests. See
    the [walkthrough](walkthrough.md) and [authoring contract](plugin-authoring.md).

## Launch the GUI

CLI:

```bash
caddforge gui --host 0.0.0.0 --port 8000
```

Python package install:

```bash
python -m pip install caddforge-gui
```

Open the server URL in a browser, for example:

```text
http://localhost:8000
```

## Jobs dashboard

The jobs dashboard uses server-side pagination and filtering for large registries. Search matches
job ID, job name, tool name, section, and backend; page-size and navigation controls request only
the visible result window. The underlying `/api/v1/jobs` endpoint accepts `limit` and `offset` and
returns total-count metadata.

## Install plugin GUI extensions

Some plugins expose optional GUI extras:

```bash
python -m pip install "caddforge-docking[gui]"
python -m pip install "caddforge-md[gui]"
python -m pip install "caddforge-fep[gui]"
```

Install the GUI package, core package, and plugin extras in the same environment so extension entry
points can be discovered. Check the [version matrix](../plugins/version-matrix.md) first;
MD `0.13.0` is tagged and published on PyPI. The locally tagged MD `0.14.0` /
core `0.23.0` changes require matching source installs until they are published;
see [installation](../getting-started/installation.md#unreleased-gamd-sources).

GUI submissions forward each plugin's declared runtime input contracts to core. This allows the
same transparent gzip staging and nested input behavior as CLI and pipeline submission.

## Frontend development

```bash
cd caddforge-gui/frontend
npm install
npm run build
```

The build writes static assets into `caddforge-gui/src/caddforge_gui/static`.

## Plugin UI kit

Plugin GUIs can reuse shared frontend helpers from:

```text
caddforge_gui/static/assets/plugin_uikit.js
```

The runtime URL for extensions is:

```text
/static/assets/plugin_uikit.js
```

Shared backend helpers live in:

```text
caddforge_gui.plugin_runtime
```

## Bundled molecular viewer licences

The new workbench embeds Mol* 5.11.0 locally, including its MIT licence and bundled
notices. The legacy viewer helper now uses the same local assets. React's MIT licence
also ships with the frontend. Preserve `caddforge_gui/static/THIRD_PARTY_LICENSES`
when redistributing a wheel or source archive; frontend builds do not require a CDN.

## Standard worker reporting (unreleased source)

All six workbench tools now use common worker activity and canonical stage snapshots.
GaMD is aligned with the same contract without adding it to the GUI catalog.
Measured work gets a current-stage percentage and ETA; opaque engine work shows its
stage, live output, heartbeat and an explicit unavailable ETA. Replica/edge/job counts
remain separate from scientific stage percentages. Heartbeats do not claim advancement.

Use the same registry as the GUI when inspecting work from the CLI:

```bash
caddforge logs JOB_ID
caddforge logs JOB_ID --follow
caddforge logs JOB_ID --registry-path /path/to/job_registry.sqlite --follow
```

The common source list includes `worker.log`, stdout/stderr, declared engine logs and
child jobs. Following a submitted campaign continues while children run and does not
execute scientific aggregation. Progress refresh is independent of backend status
changes. Stale snapshots lose their ETA, and cancellation does not leave replica/edge
units presented as live workers.

Runtime settings are `progress_update_interval_seconds: 5`,
`heartbeat_interval_seconds: 30` and `log_sync_interval_seconds: 30`; explicit existing
tool settings remain effective. Scratch data is synchronized resiliently and old
progress/activity/declared engine logs are retained with execution attempts. OpenFE
edges use the ordinary callable worker lifecycle and live log copy-back. Detailed
OpenFE iteration estimates are intentionally unavailable without validated counters.
