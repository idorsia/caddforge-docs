# Portable tools and Host API v1

**Source preview.** [Bundle 0.29.0](../plugins/version-matrix.md) installs Core
0.26.1. It provides the standalone CLI. The Host examples below require
compatible wheels built from newer sources. Check the actual installation
before offering actions. An installed package version alone cannot establish
support for this preview.

## Prepare an environment

For a standalone public installation on a machine with micromamba, run

```bash
micromamba create -y -n cf-public -c conda-forge python=3.12 pip
micromamba run -n cf-public python -m pip install caddforge-core==0.26.1 caddforge-datascience==0.5.0
micromamba run -n cf-public python -m pip check
micromamba run -n cf-public caddforge list-tools
```

For the preview, create a separate environment. Point WHEELS at a trusted
directory with one reviewed wheel each for Core, GUI and Descriptors.
Record their SHA-256 digests before installing. Keep the installation report
private because it can contain paths and repository URLs.

```bash
micromamba create -y -n cf-host -c conda-forge python=3.12 pip openjdk=21
micromamba run -n cf-host python -m pip install --report install.json \
  "$WHEELS"/caddforge_core-*.whl "$WHEELS"/caddforge_gui-*.whl \
  "$WHEELS"/caddforge_descriptors-*.whl
micromamba run -n cf-host python -m pip check
```

The proposed bundle CI report (schema 1) identifies the profile, platform,
Python version, installed archives and hashes, protocol range and checked
descriptors. Other combinations and engine qualification remain unknown.
A legacy report cannot establish Host compatibility. Use release evidence
to select an installation. Discover tools live after every update.

## Connect and negotiate

Core owns `caddforge.host` so producers can provide batch operations without
a GUI dependency. The wire protocol evolves independently of package versions.
The optional GUI distribution supplies Workbench services. Start
`python -m caddforge.host` in a trusted environment. Set
`CADDFORGE_HOST_ROOT` to a persistent absolute directory with mode 0700
per client workspace. Omit it for read-only discovery. Treat installed
plugins as trusted code.

Send one UTF-8 JSON object at a time, prefixed with its byte count as four
unsigned big-endian bytes. Limit each frame to 4 MiB and drain stderr separately.
Begin with this request.

```json
{"id":"1","method":"hello","params":{"protocol":[1,0],"required":["readiness"]}}
```

Match reply IDs. Stop on a major mismatch or unsupported mandatory feature.
Use the negotiated lower minor version. Ignore extra optional fields.
Inspect `catalog` for provider diagnostics, tool fingerprints and blockers
per operation. Offer basic controls if an optional Workbench provider fails.
Disable affected actions when required setup, execution or result semantics
are unavailable. Preserve unavailable settings for explicit review.
Use `readiness` separately for planning, local and allocated targets.
Unknown means there is insufficient evidence to advertise readiness.

## Bind a reference and ordered candidates

Save the following as `review.py` and run
`micromamba run -n cf-host python review.py`. This disposable example
stops at review. PheSA needs Java 21 and PyOCL. Each role accepts an
ordered list of inline values here. Swapping the roles changes the calculation.

```python
import os
import sys
from tempfile import TemporaryDirectory
from caddforge.host.conformance import Client, check_descriptor, check_review

with TemporaryDirectory() as root:
    client = Client(sys.executable, dict(os.environ, CADDFORGE_HOST_ROOT=root))
    tool = check_descriptor(client, "descriptors/phesa")
    review = check_review(
        client, tool,
        {"reference_smiles": ["CCO"], "candidate_smiles": ["CCO", "CCN"]},
        {"max_confs": 5},
    )
    print(review["fingerprint"], review["snapshot"])
```

For file ports send base64 chunks with `upload`, continuing at the returned
offset with the upload ID. Include the final suffix and whole-file SHA-256.
Bind ordered handle arrays to named ports. Keep coupled records together.
Use the current descriptor fingerprint, tool ID, inputs and editable settings
through validate, prepare and review. Show normalized settings and record
identities before submission.

## Hand off a required editor

For `editor.v1`, verify the Workbench document digest. Start an editor
session with the bound draft using method `editor`, version 1 and action
`start`. Mount the document in an isolated scripts-only sandbox. Give it
only portable state. The host retains session and revision, handles Save and
Cancel and serializes each full-state `update` until acknowledged.
Use `resume` after interruption. Dirty edits revoke previous reviews.
On `save`, show validation errors or review the returned draft including
its receipt. Cancel revokes that receipt. Sessions expire after one hour.
Only explicit submission launches work. See the
[authoring contract](../gui/plugin-authoring.md).

For Hybrid and SepTop, plan first. To sample, inspect the installed
`retained_inputs` declaration and select a successful same-tool network
asset by its issued handle. Save the locked network through
the editor first, then verify its producer digest in the new run review. An uploaded copy
cannot substitute for that retained result.

## Recover and read results

Persist the review ID, fingerprint and a unique submission key before
sending `submit`. If the reply is lost, use `lookup` with the identical
three fields when advertised. An unobserved intent can still arrive.
Keep a cancellation pending and recheck. Replaying submit can start work.
Escalate an uncertain intent without a job ID to the operator.

Use the job ID for status, cancellation, logs and results. Keep the original
snapshot with the job. Read committed outputs in pages of at most 100 rows.
Download in chunks up to 1 MiB and verify the assembled SHA-256. Join only
on declared record roles, coordinate frames and artifact positions. Offer
unmapped files for download without assigning them to molecules. Preserve
partial failures and uncertainty labels.

## Qualify a plugin update

In a checkout of the preview bundle with the Host environment active, run

```bash
python -m pip install hatchling
python scripts/upgrade_check.py
```

The script checks absence from the catalog, installs a new entry-point
producer into a temporary directory, discovers its default count of one,
then replaces it with a second build. The same client sees a count of two
and a new label. The child interpreter restarts with the changed installation.
For full lifecycle coverage use Core's `tests/test_host_jobs.py` in its
installed-wheel suite. Set `CADDFORGE_TEST_PRIOR_PYTHON` to a previous
v1 interpreter without producers to test the runtime change too.
Run with and without GUI services on Python 3.10 and 3.12.

When a fingerprint changes, compare defaults, choices, inputs and results.
Preserve explicit edits. Prompt for removed fields and changed meanings,
then issue a fresh review. Read existing jobs using their retained snapshots.
Plugin authors should check representative bindings and expected file bytes
with `check_descriptor`, `check_review` and `check_results`, then independently
verify identities, units and numerical tolerances.

## Engines and cluster deployment

| Profile | Verify before use |
| --- | --- |
| Descriptors | Java 21 for PheSA. Test actual model cache access for ANI even after a successful package probe. |
| QM | Check xTB and PySCF with a small calculation under the target stack limit. |
| Docking | Verify the selected executable and accelerator on the worker. |
| MD | Check AmberTools for automatic preparation and CUDA for GPU methods. Preserve topology, atom mapping and trajectory clocks. |
| FEP | Test the exact OpenFE protocol version, mapper, force field XML and charge backend. Planning alone cannot qualify sampling. |
| ML and Datascience | Verify model resources and table roles. Keep interactive sessions in their standalone UI. |

Use a shared path accessible to the cluster. Pack the active preview
environment and inspect it before submission.

```bash
prefix=$(micromamba run -n cf-host python -c 'import sys; print(sys.prefix)')
micromamba run -n cf-host caddforge pack-env --prefix "$prefix" --output /shared/envs/cf-host.tar.gz
micromamba run -n cf-host caddforge inspect-env /shared/envs/cf-host.tar.gz --package caddforge-core --package caddforge-descriptors
```

Compare the digest with the deployment record and verify the sidecar,
architecture and package versions. Follow the [Slurm guide](slurm.md)
to stage the same pack. In an allocation check the unpacked interpreter,
`caddforge list-tools`, `java -version`, target drivers and a representative
small job. Check scheduler state, logs and committed output before marking
the target verified. Rebuild the pack after upgrading.

The v1 process supports local batch jobs. Use standalone execution for
Slurm and pipelines. Start with a simple detached chain of registered tools.
Check the installed coordinator before adding built-ins or file and path
scatter. The preview retains a checksummed split plan, submits local shards
before waiting and reduces in shard order. Older runs lacking that plan
cannot safely resume scatter. Reattach through the parent after a monitoring
timeout and reconcile uncertain shards before retrying.
