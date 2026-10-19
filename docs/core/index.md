# Core

!!! info "Public source tag"
    Released core `0.22.0`, tagged `v0.22.0`, is published on PyPI. These
    sources also document additions in annotated local tag `v0.23.0`;
    that tag has not been pushed or published by this work. See the
    [version matrix](../plugins/version-matrix.md).

`caddforge-core` provides the shared runtime that all tool plugins build on:

- base abstractions for data, workflows, jobs, backends, and results
- Pydantic-based configuration loading and validation
- CLI entry point
- plugin discovery
- local and Slurm execution backends
- standardized run directories, logs, metadata, and result loading
- pipeline specification and execution

The core package must stay independent of specific scientific tools. Tool-specific behavior belongs
in plugin packages.

For HPC usage, see the [Slurm backend guide](slurm.md).

Source version `0.23.0` adds shared task graphs, durable worker attempts and
submission reconciliation, verified artifact publication, graph-wide logs and
stage progress helpers. Tools supply their scientific policies; core owns the
execution lifecycle. See [jobs and results](jobs-results.md),
[CLI monitoring](cli.md#jobs) and the [API reference](../reference/api.md).
