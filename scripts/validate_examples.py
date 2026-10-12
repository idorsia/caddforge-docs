"""Validate the reviewed public example manifest, optionally using runtime schemas."""

from __future__ import annotations

import argparse
import ast
import importlib
import json
from pathlib import Path

import yaml


PUBLIC_SECTIONS = {"docking", "descriptors", "md", "fep", "qm", "ml", "datascience"}


def validate(root: Path, *, runtime: bool = False) -> list[str]:
    """Check example syntax and, when requested, explicitly named public schemas."""
    examples = root / "docs" / "examples"
    entries = json.loads((examples / "manifest.json").read_text(encoding="utf-8"))
    failures = []
    for entry in entries:
        section = entry["section"]
        module, _, name = entry["config"].rpartition(".")
        if section not in PUBLIC_SECTIONS or not module.startswith(f"cadd_{section}."):
            failures.append(f"Unapproved configuration target: {entry['config']}")
            continue
        path = (examples / entry["path"]).resolve()
        if not path.is_relative_to(examples.resolve()):
            failures.append(f"Example escapes documentation directory: {entry['path']}")
            continue
        try:
            config = yaml.safe_load(path.read_text(encoding="utf-8"))
            if not isinstance(config, dict) or not config:
                raise ValueError("Expected a nonempty configuration mapping")
            if runtime:
                cls = getattr(importlib.import_module(module), name)
                unknown = set(config) - set(cls.model_fields)
                if unknown:
                    raise ValueError(f"Unknown fields: {sorted(unknown)}")
                # Config model validators may require molecular files to exist.
                # Validate types/default constraints without pretending that template
                # paths are usable inputs or invoking preparation code.
                from jsonschema import Draft202012Validator
                Draft202012Validator(cls.model_json_schema()).validate(config)
        except Exception as exc:
            failures.append(f"{entry['path']}: {exc}")
    for path in examples.rglob("*.yaml"):
        try:
            payload = yaml.safe_load(path.read_text(encoding="utf-8"))
            if not isinstance(payload, dict):
                raise ValueError("Expected a YAML mapping")
            if runtime and "stages" in payload:
                from caddforge.pipeline.spec import PipelineSpec
                PipelineSpec.model_validate(payload)
            elif runtime and path.parent.name == "minimize":
                from cadd_md.minimize import MinimizeConfig
                from jsonschema import Draft202012Validator
                Draft202012Validator(MinimizeConfig.model_json_schema()).validate(payload)
        except Exception as exc:
            failures.append(f"{path.relative_to(examples)}: {exc}")
    for path in examples.rglob("*.py"):
        try:
            ast.parse(path.read_text(encoding="utf-8"), feature_version=(3, 10))
        except SyntaxError as exc:
            failures.append(f"{path.relative_to(examples)}: {exc}")
    return failures


def main() -> None:
    """Validate syntax, or require the installed public scientific config schemas."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", action="store_true", help="Require public config classes; do not run scientific engines")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    failures = validate(root, runtime=args.runtime)
    if failures:
        raise SystemExit("\n".join(failures))
    print("Example schemas passed." if args.runtime else "Example syntax and public manifest passed.")


if __name__ == "__main__":
    main()
