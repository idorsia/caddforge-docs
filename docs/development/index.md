# Development

CADDForge development should preserve the split between core runtime behavior and tool-specific
science.

## Rules of thumb

- Keep core independent of specific scientific tools.
- Register tools as plugins instead of hardcoding them in core.
- Use typed, validated config models.
- Use shared job, registry, metadata, and result helpers.
- Keep pipeline stages generic unless the behavior belongs in a plugin.
- Add focused tests for config validation, artifact contracts, scatter behavior, and result loading.

## Contribute and maintain

- [Release notes](release-notes.md): changes in each documentation package release.
- [Contributing](contributing.md): setup, review, support, and community expectations.
- [Documentation](documentation.md): authoring, explicit API generation, examples, and validation.
- [Security reporting](security.md): confidential reports and deployment boundaries.
- [Release checklist](release-readiness.md): licensing, public content, history, and package availability.
