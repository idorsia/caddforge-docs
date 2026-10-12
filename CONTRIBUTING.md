# Contributing to CADDForge Documentation

See [contributor guidance](docs/development/contributing.md) for development setup,
review expectations, support, and public-content requirements, and
[documentation maintenance](docs/development/documentation.md) for build commands.

Use synthetic or redistributable public example data with provenance. Keep workflow
examples complete, identify external engine prerequisites, and distinguish released
behavior from development candidates. Do not include credentials or research data.

```bash
python -m pip install -r requirements.txt -r requirements-test.txt
properdocs build --strict
python scripts/check_public_content.py docs site
python scripts/check_links.py site
python -m pytest -q
```

For tutorial integration tests, also install compatible public core and data-science
packages and run `python -m pytest tests/test_examples.py -q --require-examples`.
No package upload or site deployment is needed to propose a documentation change.
