"""Submit a public tool from a downloaded YAML using its declared input ports."""

from __future__ import annotations

import argparse
from pathlib import Path

from caddforge.core.execution import load_result_for_job, submit_workflow
from caddforge.core.job import JobStatus
from caddforge.plugins import get_tool


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("section")
    parser.add_argument("tool")
    parser.add_argument("config", type=Path)
    args = parser.parse_args()
    spec = get_tool(args.section, args.tool)
    cfg = spec.config_cls.from_yaml(args.config)
    workflow = spec.workflow_cls(cfg)
    job = submit_workflow(
        workflow, cfg, backend_name=cfg.backend,
        input_ports=tuple(getattr(spec.plugin, "input_ports", ())),
    )
    print(job.id)
    result = load_result_for_job(job)
    if result is None:
        if cfg.backend == "local":
            raise RuntimeError("Local job has no result; inspect its logs")
        print("Submitted; check status before loading completed results")
        return
    if result.status != JobStatus.COMPLETED:
        raise RuntimeError(f"Job {job.id}: {result.status.value}; inspect its logs")
    print(result.metrics)
    print(result.paths)


if __name__ == "__main__":
    main()
