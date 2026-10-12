# CADDForge Version Matrix

These docs describe the public source snapshot in the new repositories. Release
versions and tags have not been assigned yet. The versions below are inherited baselines
from the copied packages and current bundle pins; they are not releases of this
edited snapshot and do not establish package-index publication.

| Distribution | Inherited baseline | New public version | Public commit / tag |
| --- | --- | --- | --- |
| `caddforge-core` | `0.21.0` | Pending | Pending |
| `caddforge-datascience` | `0.4.0` | Pending | Pending |
| `caddforge-descriptors` | `0.10.1` | Pending | Pending |
| `caddforge-docking` | `0.6.1` | Pending | Pending |
| `caddforge-fep` | `0.6.0` | Pending | Pending |
| `caddforge-gui` | `0.5.0` | Pending | Pending |
| `caddforge-md` | `0.12.1` | Pending | Pending |
| `caddforge-ml` | `0.3.0` | Pending | Pending |
| `caddforge-qm` | `0.2.1` | Pending | Pending |
| `caddforge` | `0.22.1` | Pending | Pending |
| `caddforge-docs` | `0.2.1` | Pending | Pending |

The public snapshot removes ESOL from descriptors and Glide / Glide WS from
docking, including their Python exports and GUI integrations. Those interfaces
are not available in this source tree. The copied MD fixes and encoded PheSA
reference support remain present. All migrated plugins require
`caddforge-core>=0.21.0`.

The bundle's current dependency pins are the baselines above. Its default
installation includes the built documentation viewer without documentation
authoring or test extras. The edited component sources need new releases and a
tested set of updated bundle pins before public distribution. Installing the
inherited versions does not install these source changes.

Continue each package's existing version sequence and choose unused versions
after checking existing artifacts. The bundle's `0.x` series remains initial
development; `1.0.0` is reserved for a future stable public API commitment.
Bundle and component versions evolve independently.

## PyOCL runtime dependency

The edited QM, descriptors, and docking sources require the public
[`pyocl-idor`](https://pypi.org/project/pyocl-idor/) distribution, version `0.8.3`
or newer. The Python import package remains `pyocl`. Java 21 or newer is required.
This dependency change is not present in the inherited CADDForge releases above;
include it in the new component releases and then update the bundle pins.

## Maintenance rule

When the reviewed sources are committed and tagged, replace the pending entries
with the actual public versions, commits, and tags, and record publication status
separately. Update bundle pins, installation examples, plugin callouts, and release
notes in the same release work. Do not recreate historical tags on new initial
commits or label inherited baselines as releases of this snapshot.

Local validation may use temporary VCS version overrides at the inherited
baselines. Such overrides do not assign release versions; never publish those
validation artifacts.
