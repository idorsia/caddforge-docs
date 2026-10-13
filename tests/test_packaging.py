"""Distribution builds must ship a usable site and rebuild from their sdist."""

from __future__ import annotations

from configparser import ConfigParser
from email import message_from_bytes
from html.parser import HTMLParser
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
from zipfile import ZipFile

import pytest

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib

PROJECT = tomllib.loads((Path(__file__).resolve().parents[1] / "pyproject.toml").read_text())["project"]


@pytest.fixture(scope="module")
def distributions(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, Path, Path]:
    """Build from an independent source copy, then from the resulting sdist."""
    root = tmp_path_factory.mktemp("docs-distributions")
    source = root / "source"
    shutil.copytree(
        Path(__file__).resolve().parents[1], source,
        ignore=shutil.ignore_patterns(".git", ".venv", "site", ".cache", "__pycache__", ".pytest_cache", "dist", "build"),
    )
    output = root / "dist"
    result = subprocess.run(
        [sys.executable, "-m", "build", "--no-isolation", "--outdir", str(output), str(source)],
        capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    wheel = next(output.glob("*.whl"))
    sdist = next(output.glob("*.tar.gz"))
    extracted = root / "extracted"
    # Extract only the archive we just built, with traversal protection on 3.10 too.
    with tarfile.open(sdist) as archive:
        for member in archive.getmembers():
            assert not member.issym() and not member.islnk()
            assert (extracted / member.name).resolve().is_relative_to(extracted.resolve())
        if hasattr(tarfile, "data_filter"):
            archive.extractall(extracted, filter="data")
        else:
            archive.extractall(extracted)
    rebuilt = root / "rebuilt"
    result = subprocess.run(
        [sys.executable, "-m", "build", "--no-isolation", "--wheel", "--outdir", str(rebuilt),
         str(next(extracted.iterdir()))], capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return wheel, sdist, next(rebuilt.glob("*.whl"))


def test_wheels_ship_site_search_assets_and_command_metadata(distributions) -> None:
    for path in (distributions[0], distributions[2]):
        with ZipFile(path) as wheel:
            names = wheel.namelist()
            prefix = "caddforge_docs/site/"
            for page in ["index.html", "core/cli/index.html", "search/search_index.json"]:
                assert prefix + page in names
                assert wheel.read(prefix + page)
            for example in ["values.csv", "diagnostics.yaml", "pipeline.yaml", "scores.csv", "run.py"]:
                assert prefix + "examples/quickstart/" + example in names
            assert prefix + "reference/api/index.html" in names
            assert any(name.startswith(prefix + "assets/javascripts/") and name.endswith(".js") for name in names)
            assert any(name.startswith(prefix + "assets/stylesheets/") and name.endswith(".css") for name in names)
            assert prefix + "explanation/third-party-notices/index.html" in names
            licences = Path(__file__).resolve().parents[1] / "docs/assets/licenses"
            for licence in licences.iterdir():
                assert wheel.read(prefix + "assets/licenses/" + licence.name) == licence.read_bytes()
            # English search is bundled in the worker; optional language assets
            # include additional dependencies and must not enter this site.
            assert not any(name.startswith(prefix + "assets/javascripts/lunr/") for name in names)
            index = wheel.read(prefix + "index.html").decode()
            assert "fonts.googleapis.com" not in index
            assert "fonts.gstatic.com" not in index
            # Syntax highlighting splits command words across HTML elements.
            text = []
            parser = HTMLParser()
            parser.handle_data = text.append
            parser.feed(wheel.read(prefix + "core/cli/index.html").decode())
            assert "caddforge docs" in "".join(text)
            metadata = message_from_bytes(wheel.read(next(name for name in names if name.endswith(".dist-info/METADATA"))))
            assert metadata["Name"] == "caddforge-docs"
            assert metadata["Version"] == PROJECT["version"]
            dependencies = metadata.get_all("Requires-Dist", [])
            assert "caddforge-core>=0.21.0" in dependencies
            assert all("extra ==" in item for item in dependencies if not item.startswith("caddforge-core"))
            entries = ConfigParser()
            entries.read_string(wheel.read(next(name for name in names if name.endswith(".dist-info/entry_points.txt"))).decode())
            assert entries["caddforge.cli_commands"]["docs"] == "caddforge_docs.cli:docs"
            assert "console_scripts" not in entries


def test_sdist_contains_sources_and_hook_without_generated_site(distributions) -> None:
    with tarfile.open(distributions[1]) as archive:
        names = [name.split("/", 1)[1] for name in archive.getnames() if "/" in name]
    for required in ["properdocs.yml", "hatch_build.py", "docs/index.md", "src/caddforge_docs/cli.py",
                     "scripts/check_links.py", "requirements-test.txt",
                     "scripts/site_assets.py", "docs/explanation/third-party-notices.md",
                     "docs/examples/quickstart/values.csv"]:
        assert required in names
    assert not any(name.startswith("src/caddforge_docs/site/") for name in names)
    licences = Path(__file__).resolve().parents[1] / "docs/assets/licenses"
    with tarfile.open(distributions[1]) as archive:
        root = archive.getnames()[0].split("/", 1)[0]
        for licence in licences.iterdir():
            member = archive.extractfile(root + "/docs/assets/licenses/" + licence.name)
            assert member is not None
            assert member.read() == licence.read_bytes()
