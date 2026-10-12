"""Check local links, fragments, and assets in a rendered documentation site."""

from __future__ import annotations

import argparse
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class Links(HTMLParser):
    """Collect link targets and HTML anchors."""

    def __init__(self) -> None:
        super().__init__()
        self.targets: list[str] = []
        self.anchors: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        if attributes.get("id"):
            self.anchors.add(str(attributes["id"]))
        if tag == "a" and attributes.get("name"):
            self.anchors.add(str(attributes["name"]))
        for key in ("href", "src"):
            if attributes.get(key):
                self.targets.append(str(attributes[key]))


def check(site: Path) -> list[str]:
    """Return broken local targets, including missing anchor fragments."""
    site = site.resolve()
    pages: dict[Path, Links] = {}
    for path in site.rglob("*.html"):
        parser = Links()
        parser.feed(path.read_text(encoding="utf-8"))
        pages[path] = parser
    failures = []
    for page, links in pages.items():
        for target in links.targets:
            url = urlsplit(target)
            if url.scheme or url.netloc:
                continue
            raw_path = unquote(url.path)
            if not raw_path:
                destination = page
            elif raw_path.startswith("/"):
                destination = site / raw_path.lstrip("/")
            else:
                destination = page.parent / raw_path
            destination = destination.resolve()
            if destination.is_dir():
                destination /= "index.html"
            if not destination.is_relative_to(site) or not destination.is_file():
                failures.append(f"{page.relative_to(site)}: missing target {target}")
            elif url.fragment and destination in pages:
                if unquote(url.fragment) not in pages[destination].anchors:
                    failures.append(f"{page.relative_to(site)}: missing anchor {target}")
    return failures


def main() -> None:
    """Check a freshly built site."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path)
    args = parser.parse_args()
    if not (args.site / "index.html").is_file():
        parser.error("Expected a rendered site containing index.html")
    failures = check(args.site)
    if failures:
        raise SystemExit("\n".join(failures))
    print("Local links and anchors passed.")


if __name__ == "__main__":
    main()
