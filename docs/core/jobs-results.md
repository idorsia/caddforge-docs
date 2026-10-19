# Jobs and Results

CADDForge writes each workflow execution into a standardized run directory.

Example layout:

```text
runs/
  2026-05-05/
    <job-id>/
      config.json
      config.yaml          # optional tool-specific copy
      metadata.json
      stdout.log
      stderr.log
      results/
        results.json
        result_record.json
        tool_specific/
```

## Metadata

Core saves `config.json` as the canonical restart configuration. A tool may also
write a YAML copy; preserve the original submitted YAML alongside the run for
provenance.

`metadata.json` should capture job identity, tool name, user, timestamps, backend, versions, and key
runtime parameters when available.

## Registry

The job registry maps job IDs to status and paths. CLI commands such as `status` and `logs` should
use the shared registry helpers rather than plugin-specific lookup code.

Registry access is serialized with a filesystem lock so controller-side updates remain consistent
under multiprocess fan-out and shared filesystems. Slurm worker payloads do not write to the shared
registry; status refresh reconciles scheduler state with the job-local metadata and canonical result
records. A completed scientific result is therefore not overwritten by a conflicting terminal
scheduler state.

Composite and repeat workflows record parent-child relationships. Released repeat
parents may be refreshed through their children and publish `replicas_manifest.json`
plus aggregate completion metrics once all children become terminal.

In the locally tagged core `0.23.0`, dependent workflows use registered task graphs with
an explicitly scheduled terminal reducer. Slurm submits nodes with native
dependencies; local execution can use one detached coordinator. Status refresh
reconciles execution evidence without running scientific analysis. Resume verifies
committed artifacts, reuses finished tasks, preserves failed attempts and avoids
duplicate live submissions. Tool-specific protocols decide which results can be
reused. GaMD emits its own `replicas_manifest.csv`; consumers use declared Result
paths rather than assuming one manifest filename for every tool.

Monitor the parent with `caddforge logs <parent-job-id> -f` to combine its declared
child stdout/stderr. Workers use backend scratch, core log synchronization and
retrying artifact publication; unresolved final copy-back retains recovery data
instead of reporting success. The [version matrix](../plugins/version-matrix.md#next-release-targets)
distinguishes these source APIs from published core `0.22.0`.

## Loading results

Use the core execution helpers to load canonical results:

```python
from caddforge.core.execution import load_result_for_job

result = load_result_for_job(job)
```

Tool-specific summaries may exist. `result_record.json` takes precedence when
present; the loader also accepts a canonical `results.json` from older or simpler
workflows. Use `load_result_for_job` to select the record instead of loading a
tool-specific summary as though it were a CADDForge result.
