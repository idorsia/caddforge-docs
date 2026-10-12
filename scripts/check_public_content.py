"""Reject private package identifiers and internal service hosts in public docs."""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import tarfile
from typing import Iterable
from zipfile import ZipFile


# Match the private distribution/import names, not author emails or vendor names.
# Bracketed letters let this guard scan its own sources without matching the rules.
EXCLUDED = re.compile(
    r"\bcaddforge[-_]idor[s]ia\b|\bcadd_idor[s]ia\b|"
    r"\b(?:nex[u]s|gitl[a]b)\.idor[s]ia\.com\b",
    re.IGNORECASE,
)
IGNORED = {
    ".git", ".venv", "__pycache__", ".pytest_cache", ".ruff_cache",
    ".hypothesis", "node_modules", "site",
}


def members(path: Path) -> Iterable[tuple[str, bytes]]:
    """Read source files or wheel/sdist members without extracting archives."""
    if path.suffix == ".whl":
        with ZipFile(path) as archive:
            for name in archive.namelist():
                if not name.endswith("/"):
                    yield name, archive.read(name)
    elif path.name.endswith(".tar.gz"):
        with tarfile.open(path, "r:gz") as archive:
            for member in archive.getmembers():
                if member.isfile():
                    stream = archive.extractfile(member)
                    if stream is not None:
                        with stream:
                            yield member.name, stream.read()
    else:
        yield str(path), path.read_bytes()


def check(paths: Iterable[Path]) -> list[str]:
    """Return diagnostics for excluded filenames, hosts, and UTF-8 content."""
    failures = []
    for root in paths:
        if not root.exists():
            failures.append(f"{root}: missing input")
            continue
        candidates = sorted(root.rglob("*")) if root.is_dir() else [root]
        for path in candidates:
            relative = path.relative_to(root) if root.is_dir() else Path(path.name)
            if not path.is_file() or any(part in IGNORED for part in relative.parts):
                continue
            for name, data in members(path):
                if EXCLUDED.search(name):
                    failures.append(f"{path}: excluded identifier in filename {name}")
                try:
                    content = data.decode("utf-8")
                except UnicodeDecodeError:
                    continue
                for number, line in enumerate(content.splitlines(), start=1):
                    if EXCLUDED.search(line):
                        failures.append(f"{path}:{name}:{number}: private package or internal host")
    return failures


def main() -> None:
    """Check public documentation sources, rendered sites, and distributions."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path)
    args = parser.parse_args()
    failures = check(args.paths)
    if failures:
        raise SystemExit("\n".join(failures))
    print("Focused public-content checks passed.")


if __name__ == "__main__":
    main()
