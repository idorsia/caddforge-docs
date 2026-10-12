"""Keep generated assets within the reviewed attribution and search scope."""

from __future__ import annotations

import json
from pathlib import Path
try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib

import pytest

from scripts import site_assets


def test_unreviewed_theme_version_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(site_assets, "version", lambda name: "99.0.0")
    with pytest.raises(RuntimeError, match="third-party notices"):
        site_assets.on_config({})


def test_reviewed_theme_version_is_accepted(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(site_assets, "version", lambda name: site_assets.REVIEWED_THEME_VERSION)
    config = {"site_dir": "site"}
    assert site_assets.on_config(config) is config


def test_theme_pins_and_notices_match_asset_review() -> None:
    root = Path(__file__).resolve().parents[1]
    project = tomllib.loads((root / "pyproject.toml").read_text())
    expected = f"mkdocs-material=={site_assets.REVIEWED_THEME_VERSION}"
    assert expected in (root / "requirements.txt").read_text().splitlines()
    for dependencies in (
        project["build-system"]["requires"],
        project["project"]["optional-dependencies"]["docs"],
    ):
        assert [item for item in dependencies if item.startswith("mkdocs-material")] == [expected]
    assert f"Material for MkDocs {site_assets.REVIEWED_THEME_VERSION}" in (
        root / "docs/explanation/third-party-notices.md"
    ).read_text()


@pytest.mark.parametrize("languages", [["en"], ["en", "de"]])
def test_search_assets_are_removed_only_for_english(tmp_path: Path, languages: list[str]) -> None:
    search = tmp_path / "search"
    search.mkdir()
    (search / "search_index.json").write_text(json.dumps({"config": {"lang": languages}}))
    unused = tmp_path / "assets/javascripts/lunr"
    unused.mkdir(parents=True)
    (unused / "language.js").write_text("optional library")
    worker = unused.parent / "worker.js"
    worker.write_text("English search worker")
    if languages != ["en"]:
        with pytest.raises(RuntimeError, match="non-English"):
            site_assets.on_post_build({"site_dir": str(tmp_path)})
        assert unused.is_dir()
    else:
        site_assets.on_post_build({"site_dir": str(tmp_path)})
        assert not unused.exists()
    assert worker.read_text() == "English search worker"
