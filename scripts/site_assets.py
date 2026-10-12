"""Ship the assets used by the English documentation site."""

from __future__ import annotations

import json
from importlib.metadata import version
from pathlib import Path
import shutil
from typing import Any, Mapping


REVIEWED_THEME_VERSION = "9.7.7"


def on_config(config: Mapping[str, Any], **kwargs: Any) -> Mapping[str, Any]:
    """Require the theme version covered by the shipped third-party notices."""
    installed = version("mkdocs-material")
    if installed != REVIEWED_THEME_VERSION:
        raise RuntimeError(
            f"Documentation assets were reviewed for mkdocs-material "
            f"{REVIEWED_THEME_VERSION}, but {installed} is installed. "
            "Install the pinned documentation dependencies, or review and update "
            "the theme pin, asset guard, and third-party notices together."
        )
    return config


def on_post_build(config: Mapping[str, Any], **kwargs: Any) -> None:
    """Omit unused multilingual search libraries and their bundled dependencies."""
    site = Path(config["site_dir"])
    index = json.loads((site / "search" / "search_index.json").read_text(encoding="utf-8"))
    if index["config"]["lang"] != ["en"]:
        raise RuntimeError(
            "Review and include the search-language library licences and corresponding "
            "sources before enabling non-English documentation search."
        )
    # English search uses the Lunr implementation already bundled in the worker.
    # This directory contains optional stemmers, TinySegmenter, and Wordcut.
    languages = site / "assets" / "javascripts" / "lunr"
    if languages.is_dir():
        shutil.rmtree(languages)
