# Reference

Use reference pages while configuring a known workflow. Start with tutorials if
you are learning the runtime for the first time.

- [Public Python API](api.md): reviewed core symbols, signatures, and declared fields.
- [CLI](../core/cli.md): commands and common options; `--help` reflects the installed version.
- [Plugin catalog](../plugins/index.md): public scientific workflows.
- [Version matrix](../plugins/version-matrix.md): tags, reviewed revisions, and candidates.
- [Example library](../examples/index.md): downloadable configs and validation status.
- [Pipeline specification](../pipelines/specification.md) and [built-ins](../pipelines/built-ins.md).

`caddforge show-config <section> <tool>` prints a configuration template from an
installed plugin. Configurations use Pydantic validation; fields and defaults are
versioned with the plugin. A template is not a guarantee that an engine or input
file is available. Supply paths and scientific preparation appropriate to the method.
