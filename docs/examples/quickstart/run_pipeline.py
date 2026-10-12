"""Run the toy selection pipeline from the example directory."""
from caddforge.pipeline.executor import run_pipeline

result = run_pipeline("pipeline.yaml", emit=print)
print(result.pipeline_job.id)
print(result.artifacts["shortlist.filtered_table"].primary_path())
