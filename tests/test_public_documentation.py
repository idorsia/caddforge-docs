"""Validate documentation links, examples, and API reference generation."""

from pathlib import Path
import json
import re

import pytest

from scripts.check_links import check as check_links
from scripts.validate_examples import validate
from scripts import update_reference

import yaml


ROOT = Path(__file__).resolve().parents[1]


def test_examples_validate() -> None:
    assert not validate(ROOT)


def test_links_check_missing_assets_and_fragments(tmp_path: Path) -> None:
    (tmp_path / "index.html").write_text(
        '<a href="page/#exists">OK</a><a href="https://example.org/">external</a>'
        '<img src="asset.png"><a href="#local">self</a><h2 id="local">Heading</h2>'
    )
    page = tmp_path / "page"
    page.mkdir()
    (page / "index.html").write_text('<h1 id="exists">Page</h1>')
    (tmp_path / "asset.png").write_bytes(b"placeholder")
    assert not check_links(tmp_path)
    (page / "index.html").write_text('<h1 id="different">Page</h1>')
    assert any("missing anchor" in error for error in check_links(tmp_path))
    (tmp_path / "asset.png").unlink()
    assert any("missing target" in error for error in check_links(tmp_path))


@pytest.mark.parametrize("site_path", ["", "/caddforge-docs", "/team/docs"])
def test_links_resolve_hosting_path_and_still_report_broken_targets(
    tmp_path: Path, site_path: str,
) -> None:
    """Check Pages-style absolute links without hiding broken assets or anchors."""
    (tmp_path / "index.html").write_text(
        f'<link rel="canonical" href="https://example.org{site_path}/">'
        f'<a href="{site_path}/page/#exists">Page</a>'
        f'<a href="{site_path or "/"}">Home</a>'
        f'<img src="{site_path}/asset.png">'
        '<a href="page/#exists">Relative</a>'
    )
    page = tmp_path / "page"
    page.mkdir()
    (page / "index.html").write_text('<h1 id="exists">Page</h1>')
    (tmp_path / "asset.png").write_bytes(b"placeholder")
    assert not check_links(tmp_path)
    (page / "index.html").write_text('<h1 id="different">Page</h1>')
    assert any("missing anchor" in error for error in check_links(tmp_path))
    (tmp_path / "asset.png").unlink()
    assert any("missing target" in error for error in check_links(tmp_path))
    if site_path:
        with (tmp_path / "index.html").open("a") as handle:
            handle.write(f'<a href="{site_path}-other/page/">Other site</a>')
        assert any(site_path + "-other/page/" in error for error in check_links(tmp_path))


def test_manifest_covers_public_workflows_and_matches_page_examples() -> None:
    entries = json.loads((ROOT / "docs/examples/manifest.json").read_text())
    documented = set()
    for section in ("docking", "descriptors", "md", "fep", "qm", "ml", "datascience"):
        text = (ROOT / f"docs/plugins/{section}.md").read_text()
        for match in re.finditer(r"^## `([^`]+)`", text, re.MULTILINE):
            documented.add((section, match[1]))
    assert {(entry["section"], entry["tool"]) for entry in entries} == documented
    for entry in entries:
        text = (ROOT / f"docs/plugins/{entry['section']}.md").read_text()
        configs = [yaml.safe_load(block) for block in re.findall(r"```yaml\n(.*?)\n```", text, re.DOTALL)]
        template = yaml.safe_load((ROOT / "docs/examples" / entry["path"]).read_text())
        assert template in configs, entry["path"]


def test_reference_generation_never_executes_modules(tmp_path: Path, monkeypatch) -> None:
    source = tmp_path / "safe.py"
    source.write_text(
        'raise RuntimeError("Module must not execute")\n'
        'class Public:\n    """Documented interface."""\n    value: int = 3\n'
        'class Undocumented:\n    pass\n'
    )
    monkeypatch.setattr(update_reference, "PUBLIC_API", {"safe.py": ("Public",)})
    rendered = update_reference.render(tmp_path)
    assert "Public" in rendered and "value: int = 3" in rendered
    assert "Undocumented" not in rendered
