"""Build the installed documentation site as wheel package data."""

from __future__ import annotations

from pathlib import Path
import subprocess
import sys
from typing import Any

from hatchling.builders.hooks.plugin.interface import BuildHookInterface


class DocumentationBuildHook(BuildHookInterface):
    """Render fresh documentation for both normal and editable wheels."""

    def initialize(self, version: str, build_data: dict[str, Any]) -> None:
        """Build into an ignored directory, then include it in the wheel."""
        root = Path(self.root)
        site = root / "src" / "caddforge_docs" / "site"
        subprocess.run(
            [sys.executable, str(root / "scripts" / "check_public_content.py"),
             *[str(root / name) for name in (
                 "docs", "README.md", "properdocs.yml", "pyproject.toml",
                 "scripts", "tests", "src/caddforge_docs", "LICENSE",
             )]],
            cwd=root, check=True,
        )
        subprocess.run(
            [
                sys.executable, "-m", "properdocs", "build", "--strict",
                "--config-file", str(root / "properdocs.yml"), "--site-dir", str(site),
            ],
            cwd=root,
            check=True,
        )
        for required in (site / "index.html", site / "search" / "search_index.json"):
            if not required.is_file():
                raise RuntimeError(f"Documentation build did not produce {required}")
        for checker in ("check_public_content.py", "check_links.py"):
            subprocess.run(
                [sys.executable, str(root / "scripts" / checker), str(site)],
                cwd=root, check=True,
            )
        build_data.setdefault("force_include", {})[str(site)] = "caddforge_docs/site"
