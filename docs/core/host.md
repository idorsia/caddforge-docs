# Portable tools and Host API v1

[Bundle 0.30.0](../plugins/version-matrix.md) includes Core 0.27.0 and
Host API v1. Negotiate capabilities at runtime and check readiness before
offering each action.

## Prepare an environment

For a standalone public installation on a machine with micromamba, run

```bash
micromamba create -y -n cf-public -c conda-forge python=3.12 pip
micromamba run -n cf-public python -m pip install caddforge-core==0.27.0 caddforge-datascience==0.6.0
micromamba run -n cf-public python -m pip check
micromamba run -n cf-public caddforge list-tools
```

For the Workbench and PheSA example, use Java 21 and a separate environment.
Keep installation reports private because they can contain local paths.

```bash
micromamba create -y -n cf-host -c conda-forge python=3.12 pip openjdk=21
micromamba run -n cf-host python -m pip install --report install.json caddforge-core==0.27.0 caddforge-gui==0.12.0 "caddforge-descriptors[gui]==0.15.0"
micromamba run -n cf-host python -m pip check
```

The bundle CI report (schema 1) identifies the profile, platform,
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

In a checkout of the bundle at tag `v0.30.0` with the Host environment active, run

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

Use a shared path accessible to the cluster. Pack the active Host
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

The published Core 0.27.0 process supports local batch jobs. With that release use standalone execution for
Slurm and pipelines. Start with a simple detached chain of registered tools.
Check the installed coordinator before adding built-ins or file and path
scatter. Core retains a checksummed split plan, submits local shards
before waiting and reduces in shard order. Older runs lacking that plan
cannot safely resume scatter. Reattach through the parent after a monitoring
timeout and reconcile uncertain shards before retrying.

## Scheduler and pipeline candidates

The following additions are **unreleased**. Check the
[version matrix](../plugins/version-matrix.md#host-client-qualification)
and negotiate each feature independently. A 1.0 handshake alone does
not enable scheduler access. Keep local tools available when the login
probe is blocked. Never silently run a scheduled request locally.

### Configure an existing login node

Start the bridge on the login node under the user's account. Keep its
private root, run directories and pinned packs on shared storage at the
same absolute paths on workers. Use the pack and inspection commands
above with the actual producer distribution. Check the Python minor
version, exact Core and plugin versions, platform, architecture and
allocated requirements, including external executables and data.
Set the approved resource limits in `$CADDFORGE_HOST_ROOT/profiles.json`.
Replace the example digest with the inspected SHA-256.

```json
{
  "lab": {
    "archive": "/shared/envs/cf-host.tar.gz",
    "sha256": "0000000000000000000000000000000000000000000000000000000000000000",
    "partition": "compute", "account": "lab", "minutes": 20,
    "cpus": 2, "memory_mb": 2048, "gpus": 0,
    "cache": true, "cache_dir": "/local/private/cf-cache"
  }
}
```

With `slurm.v1` and `packs.v1`, request `readiness` with
`target="login"`. Inspect `missing` and `profiles`. The login probe
checks for sbatch, squeue, sacct and scancel. Workers check their own
requirements. Include `compute={"backend":"slurm","profile":"lab"}`
in a tool review or inside a graph. Inspect the resource and pack
snapshot before submission. A profile change requires fresh review.
The shared digest copy protects queued work when the original archive
changes. Cache hits still require verified pack bytes. Use a private
worker cache, or set `cache` to false. Remove retired profiles from
new submissions. A family's `pin="retirable"` concerns only that
family. Check all users of the digest and pending recovery before
manual cleanup. Keep the pack during scheduler outages.

### Exercise a recoverable graph

Use an installed Core candidate with its matching test checkout. Run
`python -m pytest -q tests/test_host_scheduler.py` from the Core
checkout with pytest available. This uses temporary scheduler commands,
a small pack with a forwarding interpreter and an installed echo fixture.
It exercises the generated script, missing acknowledgements, failed and
cancelled stages, queued recovery and changed upstream data. It does
not verify a site's cluster or environment isolation.

The following client functions use the test's `site` fixture. Its
`client` speaks framed JSON on a fresh process for every call. The
`draft` contains the installed sample descriptor and uploaded file.
Supply your own installed tool, reviewed ports and handles outside the
test. Inspect `pipeline.capabilities` first. Version 1 supports ordered
file links and branching across up to 64 stages. Use standalone
pipelines for built-ins, scatter and reduce. Grouped files, directories,
required editors, retained inputs and custom result publishers are
outside this graph grammar.

```python
from uuid import uuid4

def review_chain(client, draft, compute="local"):
    client.call("hello", protocol=[1, 0], required=["pipeline.v1", "monitor.v1"])
    assert "file" in client.call("pipeline.capabilities")["bindings"]
    first = dict(draft, id="first", outputs=["reply"])
    first.pop("compute", None)
    second = dict(first, id="second", inputs={}, links={"document": "first.reply"})
    graph = dict(version=1, compute=compute, stages=[first, second])
    return client.call("review", graph=graph)

def intent(review):
    return dict(review=review["review"], fingerprint=review["fingerprint"],
                key=uuid4().hex)

def reconnect(client, request):
    observed = client.call("lookup", **request)
    if "job" not in observed:
        return observed
    job = observed["job"]
    state = client.call("status", job=job, offset=0, limit=20)
    stages = client.call("pipeline.results", job=job, offset=0, limit=20)
    return job, state["children"], stages["rows"]

def recovery(client, job):
    plan = client.call("pipeline.plan_resume", job=job)
    if plan["eligible"]:
        return plan, dict(job=job, key=uuid4().hex, fingerprint=plan["fingerprint"])
    return plan, None
```

1. Inspect `review_chain(client, draft)["snapshot"]` and retain that
   review response. For the simulated scheduler pass `draft["compute"]`
   as the third argument and use the fixture's automatic launch mode.
2. Save `request = intent(review)` durably **before**
   `client.call("submit", **request)`. After a dropped reply use
   `reconnect(client, request)` with exactly the saved fields and root.
   An unobserved intent or uncertain scheduler response is insufficient
   evidence to submit another job. Reconcile the existing attempt first.
3. Page children and stages using offset and limit. Download a completed
   stage with `client.call("download", handle=row["outputs"]["reply"]["handle"])`.
   Use the cursor from `logs` for the next read and respect `rotated`.
   Missing or stale telemetry means progress is unknown. Check scheduler
   state and terminal evidence separately from heartbeat or ETA.
4. To stop work use `client.call("cancel", job=job)` and monitor the
   family until terminal. Inspect the tasks returned by
   `plan, retry = recovery(client, job)`. For an eligible plan, persist
   the reviewed retry fields and call `client.call("pipeline.resume", **retry)`.
   Reuse those fields after a lost reply. Recovery keeps the parent and
   verified completed stages. Replan if the fingerprint becomes stale.

For an optional site smoke test, run a tiny approved job and chain.
Compare the allocation, worker package versions and actual output with
the reviewed snapshot. Reconnect from a new login session, compare
child IDs with accounting, check log rotation, cancel and confirm
termination. Resume an eligible failed stage and verify completed
outputs were reused. Repeat with a warm cache and check scratch retention
after a controlled publication interruption.

### Scientific handoffs

Check `producer-review.v1`, `grouped-files.v1`, each tool's blockers
and its planning and worker requirements. Use issued handles in the same
workspace. Reuploading bytes loses the producer association.

| Operation | What to bind and verify |
| --- | --- |
| Repair and minimization | Review installed force fields and residue states. Match ordered cofactor templates to explicit atom maps and supply prepared Amber topology, coordinates and mapping together. Inspect output mappings, quality warnings and convergence before replacing a structure. |
| Plain MD, OpenBPMD and GaMD | Pair topology and trajectory members by producer, attempt and replica. Read the Host simulation manifest for frame origin, units, bias and timing segments. XTC coordinates are in nm and DCD coordinates in Å. The first OpenBPMD score corresponds to frame 1 with zero-based indexing. |
| Trajectory tools | Supply paired topology and trajectory handles, or ordered topologies and sources for trajectory analysis. Follow atom and frame maps through selections and representatives. Production clocks use ps and analysis tables report ns. Inspect the analysis ZIP for original frame numbers and RMSD in Å. An uploaded pair has user-asserted atom order. |
| GaMD analysis | Select retained replica evidence from the matching GaMD job. A trajectory by itself cannot establish boost history. Review replica selection and reweighting diagnostics. |
| GRAND and Inducia | Check the selected pose, source frame, pocket water indices, ligand mapping and checksums. A partial pocket record cannot establish a verified hydrated complex. |
| OpenFE ABFE | Requires Workbench settings. Review a prepared receptor and one neutral positioned ligand in the same Å frame. Check the recorded protocol version, solvent and complex schedules. Read diagnostics by leg and repeat, including series bounds, state indices and dimensionless matrices. Keep kcal/mol estimates, MBAR errors and repeat spread separate. A failed leg, missing repeat or unavailable matrix cannot establish convergence. |

See the [MD](../plugins/md.md) and [FEP](../plugins/fep.md) guides
for method choices and native dependencies.
