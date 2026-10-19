# GUI

Package: `caddforge-gui`

!!! info "Public source tag"
    This page describes `caddforge-gui` `0.6.0`, tagged as `v0.6.0`.
    Published on PyPI; see the [version matrix](../plugins/version-matrix.md).

The GUI package provides a FastAPI server, REST/SSE API, static frontend assets, and a plugin GUI
extension runtime.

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
MD `0.13.0` is tagged and published on PyPI. The upcoming MD `0.14.0` / core
`0.23.0` source changes require matching development installs until their planned
tags are created; see [installation](../getting-started/installation.md#unreleased-gamd-sources).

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
