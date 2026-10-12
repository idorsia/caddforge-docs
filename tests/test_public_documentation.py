"""Validate documentation links, examples, and API reference generation."""

from pathlib import Path
import json
import re
import tarfile
from zipfile import ZipFile

import pytest

from scripts.check_links import check as check_links
from scripts.check_public_content import check
from scripts.validate_examples import validate
from scripts import update_reference

import yaml


ROOT = Path(__file__).resolve().parents[1]


def test_sources_exclude_private_packages_and_internal_hosts() -> None:
    assert not check([ROOT / name for name in (
        "docs", "README.md", "properdocs.yml", "pyproject.toml", "scripts", "tests",
        "src", "hatch_build.py", "CONTRIBUTING.md", "SECURITY.md", ".github", "LICENSE",
    )])


@pytest.mark.parametrize("identifier", [
    "caddforge-" + "idor" + "sia",
    "caddforge_" + "idor" + "sia",
    "cadd_" + "idor" + "sia",
    "nex" + "us." + "idor" + "sia.com",
    "gitl" + "ab." + "idor" + "sia.com",
])
def test_content_guard_checks_filenames_sources_and_archives(tmp_path: Path, identifier: str) -> None:
    forbidden = tmp_path / f"{identifier.upper()}.md"
    forbidden.write_text("Placeholder", encoding="utf-8")
    assert check([forbidden])
    source = tmp_path / "innocent.md"
    forbidden.rename(source)
    source.write_text(identifier.upper(), encoding="utf-8")
    assert check([source])
    wheel = tmp_path / "sample.whl"
    with ZipFile(wheel, "w") as archive:
        archive.write(source, "site/search/search_index.json")
    sdist = tmp_path / "sample.tar.gz"
    with tarfile.open(sdist, "w:gz") as archive:
        archive.add(source, arcname="sample/docs/page.md")
    assert check([wheel]) and check([sdist])
    # Names must be checked even when a member's content is innocuous.
    source.write_text("Placeholder", encoding="utf-8")
    with ZipFile(wheel, "w") as archive:
        archive.write(source, identifier + "/index.html")
    with tarfile.open(sdist, "w:gz") as archive:
        archive.add(source, arcname="sample/" + identifier + ".md")
    assert check([wheel]) and check([sdist])


def test_content_guard_allows_attribution_and_scientific_references(tmp_path: Path) -> None:
    source = tmp_path / "public.md"
    source.write_text(
        "Contact: manuel.sellner@" + "idor" + "sia.com\n"
        "Scientific references: OpenMM, Schrödinger, Glide, ESOL.\n",
        encoding="utf-8",
    )
    assert not check([source])


def test_content_guard_reports_missing_inputs(tmp_path: Path) -> None:
    assert any("missing input" in error for error in check([tmp_path / "missing"]))


def test_cached_sites_are_skipped_in_sources_but_checked_as_build_outputs(tmp_path: Path) -> None:
    site = tmp_path / "site"
    site.mkdir()
    (site / "index.html").write_text("caddforge-" + "idor" + "sia")
    assert not check([tmp_path])
    assert check([site])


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
