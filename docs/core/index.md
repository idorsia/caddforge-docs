# Core

!!! info "Version 0.26.1"
    This page describes `caddforge-core==0.26.1`, included in bundle 0.27.0.
    See the [version matrix](../plugins/version-matrix.md).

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

Core `0.25.0` provides shared task graphs, durable worker attempts and
submission reconciliation, verified artifact publication, graph-wide logs and
stage progress helpers. Tools supply their scientific policies; core owns the
execution lifecycle. See [jobs and results](jobs-results.md),
[CLI monitoring](cli.md#jobs) and the [API reference](../reference/api.md).
