"""Render an explicit public API allowlist from core source without importing it."""

from __future__ import annotations

import argparse
import ast
from pathlib import Path


# Do not discover installed entry points or recursively export modules.
PUBLIC_API: dict[str, tuple[str, ...]] = {
    "config/base.py": ("BaseConfig",),
    "config/distribution.py": ("DistributionConfig",),
    "core/dataset.py": ("Dataset", "MoleculeSet"),
    "core/model.py": ("Model",),
    "core/job.py": ("JobStatus", "Job"),
    "core/result.py": ("Result",),
    "core/workflow.py": ("Workflow",),
    "core/execution.py": ("BackendOptions", "submit_workflow", "load_result_for_job"),
    "core/lifecycle.py": ("execute_job", "persist_result", "JobExecutionError"),
    "core/execution_state.py": ("ExecutionUncertainError", "reconcile_submission"),
    "core/runtime_context.py": ("RuntimeContext",),
    "core/filesystem.py": ("atomic_write_json", "copy_verified"),
    "core/artifact_sync.py": ("ArtifactCopy", "ArtifactSyncReport", "ArtifactSyncQueue"),
    "core/task_graph.py": ("Task", "submit_task_graph", "cancel_task_graph"),
    "core/job_logs.py": ("LogCursor", "job_log_sources", "worker_logging"),
    "core/progress.py": ("StageProgress",),
    "core/backend.py": ("Backend",),
    "core/artifacts.py": ("ArtifactKind", "ArtifactRef", "InputPort", "OutputPort", "SplitContract"),
    "core/tool.py": ("ToolPlugin", "ToolSpec"),
    "plugins.py": ("get_tool",),
    "pipeline/spec.py": ("PipelineSpec", "PipelineStageSpec", "PipelineDefaults", "ScatterSpec", "OrchestrationConfig", "load_pipeline_spec"),
    "pipeline/executor.py": ("PipelineExecutionResult", "run_pipeline"),
}


def describe(node: ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef, level: int) -> str:
    """Render signatures, documented fields, and public methods from the AST."""
    prefix = "#" * level
    if isinstance(node, ast.ClassDef):
        signature = f"class {node.name}({', '.join(ast.unparse(base) for base in node.bases)})"
    else:
        returns = f" -> {ast.unparse(node.returns)}" if node.returns else ""
        signature = f"def {node.name}({ast.unparse(node.args)}){returns}"
    chunks = [f"{prefix} `{node.name}`\n", f"```python\n{signature}\n```\n"]
    doc = ast.get_docstring(node)
    if doc:
        # A text fence preserves Google-style sections without accidental Markdown links.
        chunks.append(f"```text\n{doc}\n```\n")
    if isinstance(node, ast.ClassDef):
        fields = []
        for child in node.body:
            if isinstance(child, ast.AnnAssign) and isinstance(child.target, ast.Name):
                if child.target.id.startswith("_") or child.target.id == "model_config":
                    continue
                value = f" = {ast.unparse(child.value)}" if child.value else ""
                fields.append(f"{child.target.id}: {ast.unparse(child.annotation)}{value}")
            elif isinstance(child, ast.Assign):
                if all(isinstance(target, ast.Name) and target.id.isupper() for target in child.targets):
                    fields.append(ast.unparse(child))
        if fields:
            chunks.append("Declared fields and enum values (inherited fields are documented on the base class):\n")
            chunks.append("```python\n" + "\n".join(fields) + "\n```\n")
        for child in node.body:
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if not child.name.startswith("_") or child.name == "__init__":
                    chunks.append(describe(child, level + 1))
    return "\n".join(chunks)


def render(core_source: Path) -> str:
    """Generate only the symbols explicitly listed above."""
    chunks = [
        "# Public Python API\n",
        "Generated from the reviewed core sources using `scripts/update_reference.py`. "
        "Builds consume this checked-in reference and do not import or discover plugins. "
        "Version and tag provenance are recorded in the [version matrix](../plugins/version-matrix.md).\n",
        "This reference describes the Core 0.27.0 candidate. See the "
        "[bundle 0.30.0 component set](../plugins/version-matrix.md#component-versions).\n",
        "Use [plugin contracts](../core/plugins.md) to obtain tool configurations and workflows. "
        "Call `submit_workflow` for backend-aware execution; direct workflow calls are intended "
        "for tests and custom inline execution. See [the first workflow](../getting-started/first-workflow.md).\n",
        "`Dataset.from_file()` currently raises `NotImplementedError`. A frozen dataclass prevents "
        "field reassignment; it does not make nested molecule objects or lists immutable.\n",
    ]
    for file, names in PUBLIC_API.items():
        tree = ast.parse((core_source / file).read_text(encoding="utf-8"))
        symbols = {node.name: node for node in tree.body if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))}
        module = "caddforge." + file.removesuffix(".py").replace("/", ".")
        chunks.append(f"## `{module}`\n")
        for name in names:
            chunks.append(describe(symbols[name], 3))
    return "\n".join(chunks).rstrip() + "\n"


def main() -> None:
    """Update, or check, the generated reference against a specified source tree."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("core_source", type=Path, help="Path to core's src/caddforge")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    output = Path(__file__).resolve().parents[1] / "docs" / "reference" / "api.md"
    content = render(args.core_source)
    if args.check:
        if not output.exists() or output.read_text(encoding="utf-8") != content:
            raise SystemExit("Public API reference needs regeneration")
    else:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
