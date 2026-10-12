"""Run from the directory containing diagnostics.yaml and values.csv."""
from caddforge.core.execution import load_result_for_job, submit_workflow
from caddforge.core.job import JobStatus
from caddforge.plugins import get_tool

spec = get_tool("datascience", "distribution-diagnostics")
cfg = spec.config_cls.from_yaml("diagnostics.yaml")
workflow = spec.workflow_cls(cfg)
job = submit_workflow(
    workflow, cfg, backend_name=cfg.backend,
    input_ports=tuple(getattr(spec.plugin, "input_ports", ())),
)
result = load_result_for_job(job)
if result is None or result.status != JobStatus.COMPLETED:
    raise RuntimeError(f"Job {job.id} failed; inspect its logs")
print(job.id)
print(result.paths["report_json"])
print(result.metrics["n_total"])
