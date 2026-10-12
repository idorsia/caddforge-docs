# CADDForge Documentation

Central documentation site for the CADDForge toolbox.

These sources describe the untagged public snapshot in the
[version matrix](docs/plugins/version-matrix.md). The copied docs metadata
retains baseline `0.2.1`; new public release versions and tags are pending.
Release tags identify source revisions; package-index publication is separate.
See the [release notes](docs/development/release-notes.md) for the packaged changes.

## View installed documentation

The bundle includes `caddforge-docs` automatically. Its inherited pins still
need updating to the reviewed public releases before publication.
For bundle `0.21.0`, core-only, or selective plugin installations, install the
documentation package into the same environment as CADDForge:

```bash
python -m pip install caddforge-docs
caddforge docs
```

`caddforge docs` is available only when `caddforge-docs` is installed. The package installs
`caddforge-core>=0.21.0` automatically; core 0.21.0 includes CLI extension
discovery. The built site ships with the docs package, so viewing it requires no checkout,
documentation build tools, or network connection. Its content matches the installed docs release.

The command opens the default browser and keeps serving until you press Ctrl+C. By default it binds
to `127.0.0.1` on an automatically assigned port. Override the listening address or port as needed:

```bash
caddforge docs --host 0.0.0.0 --port 8001
caddforge docs --host localhost --no-browser
caddforge docs --host ::1
```

Hostnames, IPv4, and IPv6 addresses are supported. With wildcard bindings (`0.0.0.0` or `::`), the
automatic browser opens the matching loopback URL. The terminal prints the listening address and
browser URL; remote clients can use the server's reachable hostname or address and the printed port.
`--no-browser` keeps the server running without launching a browser. If automatic opening fails,
use the printed URL manually.

## Local preview

```bash
python -m pip install -r requirements.txt
properdocs serve
```

Then open <http://127.0.0.1:8000>.

Alternatively, install the optional docs dependencies from `pyproject.toml`:

```bash
python -m pip install ".[docs]"
```

For an editable install, `python -m pip install -e ".[docs]"` also builds the packaged site.
Reinstall after editing sources to refresh `caddforge docs`, or use `properdocs serve --open` for
live authoring. The packaged site is generated under `src/caddforge_docs/site/` and ignored by Git.
For source installations, install a compatible core revision first:
`python -m pip install -e ../caddforge-core`. See the documented version matrix.

## Build

```bash
properdocs build --strict
python scripts/check_public_content.py docs site
```

The generated static site is written to `site/`.

To build distributable documentation packages:

```bash
python -m pip install build
python -m build
```

Wheel builds run ProperDocs in strict mode and include all rendered pages and assets. The source
distribution includes the Markdown, configuration, and build hook needed to rebuild the wheel.
Build dependencies are installed in the isolated build environment and are not runtime requirements.

To run tests, install the authoring and test extras, then run `python -m pytest -q`:

```bash
python -m pip install -e ".[docs,test]"
python -m pytest -q
```

## Publishing

This repository includes a ProperDocs-based GitHub Pages workflow:

- `.github/workflows/pages.yml`

The MkDocs source is platform-neutral.

## Public documentation and validation

Start with `docs/getting-started/first-workflow.md` and `first-pipeline.md` for runnable
examples with invented input data. The example library supplies configurations for
26 public scientific workflows. Heavyweight templates require prepared inputs and
external engines; they are not bundled experimental datasets.

```bash
python -m pip install -r requirements.txt -r requirements-test.txt
python scripts/validate_examples.py
properdocs build --strict
python scripts/check_links.py site
python -m pytest -q
```

Install compatible public core/data-science packages before requiring tutorial tests
with `python -m pytest tests/test_examples.py -q --require-examples`.
Public API reference generation uses an explicit AST allowlist; builds do not discover
installed scientific plugins. Wheel builds check focused public content and
local links in both sources and rendered pages.

See [contributing](CONTRIBUTING.md), [security reporting](SECURITY.md), and the
[release checklist](docs/development/release-readiness.md). The project uses MIT;
bundled third-party assets retain the licences listed in the
[third-party notices](docs/explanation/third-party-notices.md). Public-index
availability remains a release prerequisite.
Pages deployment requires `DOCS_PUBLISH_ENABLED=true`; these workflows never upload
to a Python package index.
