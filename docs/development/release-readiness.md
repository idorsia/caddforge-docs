# Public Release Checklist

The [version matrix](../plugins/version-matrix.md) describes candidate bundle 0.26.0 and
its exact component versions. Use this checklist when preparing a release.

## Freeze the complete source set

Update package versions, dependency floors, bundle pins, release notes,
installation examples and generated API references together. Build and validate
wheels and source distributions before the first branch push. Keep each reviewed
commit fixed while its branch and tag workflows run; creating an annotated tag
requires no edits to source files. Preserve all historical tags.

## Release order

| Order | Repository | Candidate version |
| --- | --- | --- |
| 1 | `caddforge-core` | `0.25.0` |
| 2 | `caddforge-gui` | `0.8.0` |
| 3 | `caddforge-descriptors` | `0.13.0` |
| 4 | `caddforge-docs` | `0.5.0` |
| 5 | `caddforge-bundle` | `0.26.0` |

These candidates are pending validation, approval, tags and publication.
Docking 0.8.0, MD 0.15.0, FEP 0.8.0, data science 0.5.0, ML 0.4.0 and QM 0.3.0
retain their published versions. Derive the order from current metadata and workflow
validation requirements using the workspace caddforge-release helper.

For each repository:

1. Push only the reviewed branch commit: `git push --no-follow-tags origin main`.
2. Wait for all required GitHub Actions branch checks to pass on that exact commit.
3. Create an annotated `v<version>` tag on the reviewed commit, then push only that
   tag: `git push --no-follow-tags origin tag v<version>`.
4. Wait for tag CI and PyPI publication before proceeding to the next repository.

Avoid `--tags` and `--follow-tags`: existing local tags are independent of this
release sequence. Branch pushes and manual workflows validate but never publish.
If CI exposes a defect, stop the sequence and review the required correction
before proceeding; never tag a failed commit or silently move a release tag.

## Validation gates

- Build one wheel/source archive pair, validate public metadata and confirm that
  both artifacts and the intended tag match the explicit source version.
- Test the installed wheel on Linux/Python 3.10 and 3.12, excluding checkout runtime
  imports. Run frontend tests, typechecking and asset-reproducibility checks for GUI.
- Build docs strictly, check local links/anchors, validate examples and API-reference
  freshness, rebuild from the sdist and exercise installed CLI/Python tutorials.
- Validate the complete bundle's pins, extras, import/CLI ownership and discovery.
  Bundle CI must pass the public-index ownership-migration test and full clean
  installation before publication. Local candidate wheels are separate evidence.
- Record external-engine/CUDA validation and scientific qualification separately.
  Package CI does not establish target-system convergence or free-energy accuracy.

## Distribution and hosting

Retain project licences and bundled dependency notices, including React, Mol*,
the documentation theme/search assets, OpenBPMD, the GaMD integrator and OpenFE/GUFE
reference settings. Recheck attribution when dependencies or assets change.
External engines, model weights and scientific data retain their own terms.

Configure each PyPI project's Trusted Publisher for GitHub owner `idorsia`, its
repository, workflow `release.yml` and environment `pypi` before pushing release
tags. The bundle's PyPI project is `caddforge`. Repository workflows do not
configure PyPI account permissions. Pages deployment is separate and opt-in.
