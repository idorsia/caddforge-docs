"""Execute the distributed CLI/Python tutorials using public runtimes and toy data."""

from pathlib import Path
import csv
import importlib.util
import json
import os
import shutil
import subprocess
import sys

import pytest


SOURCE = Path(__file__).resolve().parents[1] / "docs" / "examples" / "quickstart"


@pytest.fixture
def example_dir(tmp_path: Path, request: pytest.FixtureRequest) -> Path:
    missing = [module for module in ("caddforge", "cadd_datascience") if importlib.util.find_spec(module) is None]
    if missing:
        reason = f"Tutorial runtimes unavailable: {', '.join(missing)}"
        if request.config.getoption("--require-examples"):
            pytest.fail(reason)
        pytest.skip(reason)
    shutil.copytree(SOURCE, tmp_path / "examples")
    return tmp_path / "examples"


def run(directory: Path, *args: str) -> str:
    # Limit discovery to the public tutorial entry points; an unrelated installed
    # plugin must not turn this into a scientific-engine integration test.
    shim = directory / "cli.py"
    shim.write_text(
        "from importlib.metadata import EntryPoint\n"
        "import caddforge.plugins\n"
        "caddforge.plugins._iter_tool_entry_points = lambda: [\n"
        "EntryPoint(name='datascience', value='cadd_datascience.tool:DistributionDiagnosticsTool', group='caddforge.tools')]\n"
        "from caddforge.cli.main import app\n"
        "app()\n"
    )
    command = [sys.executable, str(shim), *args[1:]] if args[0] == "cli" else [sys.executable, *args]
    env = dict(os.environ, MPLBACKEND="Agg", CADD_FORGE_DEV_PLUGINS="")
    completed = subprocess.run(command, cwd=directory, capture_output=True, text=True, env=env)
    assert completed.returncode == 0, completed.stdout + completed.stderr
    return completed.stdout


@pytest.mark.parametrize("interface", ["cli", "python"])
def test_distribution_tutorial_creates_canonical_result(example_dir: Path, interface: str) -> None:
    if interface == "cli":
        run(example_dir, "cli", "run", "datascience", "distribution-diagnostics", "--config", "diagnostics.yaml")
    else:
        # Select only the public tutorial plugin for the downloaded Python script too.
        wrapper = (
            "import caddforge.plugins; from importlib.metadata import EntryPoint; import runpy; "
            "caddforge.plugins._iter_tool_entry_points=lambda: [EntryPoint(name='datascience', "
            "value='cadd_datascience.tool:DistributionDiagnosticsTool', group='caddforge.tools')]; "
            "runpy.run_path('run.py', run_name='__main__')"
        )
        run(example_dir, "-c", wrapper)
    record_path = next(example_dir.glob("runs/*/*/results/result_record.json"))
    record = json.loads(record_path.read_text())
    assert record["status"] == "COMPLETED"
    assert record["metrics"]["n_total"] == 30
    report = json.loads(Path(record["paths"]["report_json"]).read_text())
    assert report["counts"]["n_total"] == 30
    assert Path(record["paths"]["plot_png"]).stat().st_size > 0
    assert "COMPLETED" in run(example_dir, "cli", "status", record["job_id"])
    run(example_dir, "cli", "logs", record["job_id"])


@pytest.mark.parametrize("interface", ["cli", "python"])
def test_pipeline_tutorial_preserves_group_selection(example_dir: Path, interface: str) -> None:
    if interface == "cli":
        run(example_dir, "cli", "pipeline", "run", "--config", "pipeline.yaml")
    else:
        run(example_dir, "run_pipeline.py")
    shortlist = next(example_dir.glob("runs/*/*/stages/shortlist/results/shortlist.csv"))
    with shortlist.open() as handle:
        rows = list(csv.DictReader(handle))
    assert [row["pose_id"] for row in rows] == ["c1", "a2"]
    best = next(example_dir.glob("runs/*/*/stages/best_per_ligand/results/best_per_ligand.csv"))
    with best.open() as handle:
        assert {row["pose_id"] for row in csv.DictReader(handle)} == {"a2", "b1", "c1"}
