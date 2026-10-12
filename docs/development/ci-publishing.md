# CI and Publishing

Documentation validation is separate from deployment and Python package upload.

## Validate a change

```bash
python -m pip install -r requirements.txt -r requirements-test.txt
python scripts/check_public_content.py docs README.md properdocs.yml pyproject.toml scripts tests src hatch_build.py CONTRIBUTING.md SECURITY.md .github LICENSE
properdocs build --strict --site-dir site
python scripts/check_public_content.py site
python scripts/check_links.py site
python -m pytest -q
```

The tests build wheels and rebuild from a source distribution, check packaged
assets and focused public content, and test the installed-docs CLI and server. Tutorial
integration tests require compatible core and data-science installations; they
report skips when those packages are absent. Run them explicitly in a compatible
public-component environment before release.

```bash
python -m pytest tests/test_examples.py -q --require-examples
```

GitHub branch and tag pushes and pull requests run documentation checks without
requiring deployment. Publication jobs depend
on successful validation. Optional scientific
template schema checks use an explicit list of public configuration classes;
they do not discover arbitrary installed plugins.

## Host the generated site

GitHub Pages uses `.github/workflows/pages.yml`. Enable Pages with the GitHub
Actions source, then opt in with repository variable `DOCS_PUBLISH_ENABLED=true`.
Builds produce static artifacts on ordinary changes, but deployments run only for an
enabled default branch, including a manual workflow on that branch. Release tags
run validation without deploying Pages.

Configure the public site and repository URLs in `properdocs.yml` after hosting
is established. The source is platform-neutral. The installed docs package ships
its own site; hosting is not required to use `caddforge docs`.

## Python distribution releases

`caddforge-core` owns Python modules and the CLI. The metadata-only bundle publishes
the `caddforge` distribution and pins the reviewed component set. See
[release prerequisites](release-readiness.md) before any release.

Package upload requires an explicit `PYPI_PUBLISH_ENABLED=true` setting and a
configured Trusted Publisher. Building documentation never enables this setting
and these documentation workflows contain no package-upload step.
