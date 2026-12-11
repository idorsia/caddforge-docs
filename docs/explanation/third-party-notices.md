# Third-party Notices

CADDForge's own code is MIT licensed. Components included in the rendered
documentation retain their upstream copyright and licence terms. The complete
texts below accompany the site, its wheel, and its source distribution.

## Theme and rendered documentation

| Component | Upstream | Licence text |
| --- | --- | --- |
| Material for MkDocs | [squidfunk/mkdocs-material](https://github.com/squidfunk/mkdocs-material) | [MIT](../assets/licenses/mkdocs-material-LICENSE.txt) |
| ProperDocs | [properdocs/properdocs](https://github.com/properdocs/properdocs) | [BSD](../assets/licenses/properdocs-LICENSE.txt) |
| mkdocstrings | [mkdocstrings/mkdocstrings](https://github.com/mkdocstrings/mkdocstrings) | [ISC](../assets/licenses/mkdocstrings-LICENSE.txt) |
| mkdocstrings-python | [mkdocstrings/python](https://github.com/mkdocstrings/python) | [ISC](../assets/licenses/mkdocstrings-python-LICENSE.txt) |
| Section Index | [oprypin/mkdocs-section-index](https://github.com/oprypin/mkdocs-section-index) | [MIT](../assets/licenses/mkdocs-section-index-LICENSE.txt) |
| PyMdown Extensions | [facelessuser/pymdown-extensions](https://github.com/facelessuser/pymdown-extensions) | [MIT and upstream notices](../assets/licenses/pymdown-extensions-LICENSE.txt) |
| Material Extensions | [facelessuser/mkdocs-material-extensions](https://github.com/facelessuser/mkdocs-material-extensions) | [MIT](../assets/licenses/mkdocs-material-extensions-LICENSE.txt) |

## JavaScript and styles

The reviewed theme assets come from Material for MkDocs 9.7.7. Its
[upstream dependency lockfile](https://github.com/squidfunk/mkdocs-material/blob/9.7.7/package-lock.json)
records the component versions. Dependencies used only to compile the theme are
not themselves shipped as executable build tools.

Documentation build dependencies pin this theme version, and the asset hook
rejects a different installed version. When upgrading, review the actual bundled
components and update the dependency pins, `scripts/site_assets.py`, this
inventory, and the full licence texts together. These build dependencies are not
required to view the installed documentation.

| Component | Version | Upstream | Licence text |
| --- | --- | --- | --- |
| clipboard.js | 2.0.11 | [zenorocha/clipboard.js](https://github.com/zenorocha/clipboard.js) | [MIT](../assets/licenses/clipboard-LICENSE.txt) |
| good-listener / delegate / select | 1.2.2 / 3.2.0 / 1.1.2 | [Zeno Rocha](https://github.com/zenorocha) | [MIT](../assets/licenses/zeno-rocha-components-LICENSE.txt) |
| tiny-emitter | 2.1.0 | [scottcorgan/tiny-emitter](https://github.com/scottcorgan/tiny-emitter) | [MIT](../assets/licenses/tiny-emitter-LICENSE.txt) |
| escape-html | 1.0.3 | [component/escape-html](https://github.com/component/escape-html) | [MIT](../assets/licenses/escape-html-LICENSE.txt) |
| focus-visible | 5.2.1 | [WICG/focus-visible](https://github.com/WICG/focus-visible) | [Upstream notice](../assets/licenses/focus-visible-LICENSE.txt), [W3C terms](../assets/licenses/W3C-Software-and-Document-2015.txt) |
| fuzzaldrin-plus | 0.6.0 | [jeancroy/fuzzaldrin-plus](https://github.com/jeancroy/fuzzaldrin-plus) | [MIT](../assets/licenses/fuzzaldrin-plus-LICENSE.txt) |
| Lunr | 2.3.9 | [olivernn/lunr.js](https://github.com/olivernn/lunr.js) | [MIT](../assets/licenses/lunr-LICENSE.txt) |
| RxJS | 7.8.2 | [ReactiveX/rxjs](https://github.com/ReactiveX/rxjs) | [Apache 2.0](../assets/licenses/rxjs-LICENSE.txt) |
| tslib helpers | 2.7.0 | [microsoft/tslib](https://github.com/microsoft/tslib) | [0BSD](../assets/licenses/tslib-LICENSE.txt) |
| Preact | 10.28.2 | [preactjs/preact](https://github.com/preactjs/preact) | [MIT](../assets/licenses/preact-LICENSE.txt) |
| material-design-color | 2.3.2 | [mrmlnc/material-color](https://github.com/mrmlnc/material-color) | [MIT](../assets/licenses/material-design-color-LICENSE.txt) |
| material-shadows | 3.0.1 | [mrmlnc/material-shadows](https://github.com/mrmlnc/material-shadows) | [MIT](../assets/licenses/material-shadows-LICENSE.txt) |

Copyrights include Martin Donath (theme), Zeno Rocha (clipboard and listener
utilities), Scott Corgan (emitter), TJ Holowaychuk, Andreas Lubbe and Tiancheng Gu
(escaping), WICG contributors (focus), Jean Christophe Roy and GitHub Inc.
(fuzzy matching), Oliver Nightingale (search), Google, Netflix, Microsoft and
contributors (RxJS), Jason Miller (Preact), and Denis Malinochkin (colours and
shadows). The licence files preserve the individual notices.

The fuzzaldrin-plus notice was checked against the redistributed original in
[IAH's licence inventory](https://industrial-assets.io/_licenses.html) and
[Siemens' software notices](https://cache.industry.siemens.com/dl/files/030/109824030/att_1153706/v1/OSS_SINEC-NMS_99.pdf).
The material-shadows copyright was checked against
[UNIVERGE BLUE's software notices](https://www.univerge.blue/pdf/emea/meet-open-source-notice-emea.pdf)
and its upstream MIT declaration.

The site provides English search. The build excludes unused language-search
assets, including `lunr-languages`, TinySegmenter and Wordcut. English search
uses Lunr inside the retained search worker. Adding another search language
requires reviewing and shipping its licences and any corresponding source
obligations before enabling it.

## Icons

Material embeds icons from these upstream collections; their original licences
are preserved even when only a subset of icons is rendered.

| Collection | Upstream | Licence text |
| --- | --- | --- |
| Font Awesome Free | [FortAwesome/Font-Awesome](https://github.com/FortAwesome/Font-Awesome) | [CC BY 4.0 icons, OFL fonts, MIT code](../assets/licenses/fontawesome-LICENSE.txt) |
| Material Design Icons | [Templarian/MaterialDesign](https://github.com/Templarian/MaterialDesign) | [Upstream terms](../assets/licenses/material-LICENSE.txt) |
| Octicons | [primer/octicons](https://github.com/primer/octicons) | [MIT](../assets/licenses/octicons-LICENSE.txt) |
| Simple Icons | [simple-icons/simple-icons](https://github.com/simple-icons/simple-icons) | [CC0 and upstream notices](../assets/licenses/simple-LICENSE.txt) |

## Scientific runtime dependencies

PyOCL is installed separately as
[`pyocl-idor`](https://pypi.org/project/pyocl-idor/) and imported as `pyocl`.
Its distribution supplies the Java helper classes and OpenChemLib runtime; these
files are not copied into CADDForge wheels or documentation assets. The dependency
retains its own licence and upstream notices. Refer to its published distribution
and [OpenChemLib upstream](https://github.com/Actelion/openchemlib) for attribution
and redistribution terms.

The ANNalog extra installs [ANNalog](https://github.com/DVNecromancer/ANNalog)
(MIT), [ChEMBL Gen Check](https://github.com/eloyfelix/chembl_gen_check) (MIT),
and [PyTorch](https://pytorch.org/) from their respective distributions.
Descriptors and ANNalog use [Dimorphite-DL](https://github.com/durrantlab/dimorphite_dl)
(Apache-2.0). Hybrid RBFE uses OpenFE 1.13.0 from a separately provisioned runtime. No
checkpoint, screening database, or copy of these libraries is
shipped inside a CADDForge wheel. Their distributions carry the applicable
licences and data notices.

The `third-party/` workspace maintains two independent distributions published
on PyPI. They are not vendored into CADDForge runtime wheels. Their upstream
Python code and parameter data are unchanged; Uni-Dock Tools
ships a rebuilt AutoGrid executable with its complete corresponding source.

| Distribution | Pinned upstream | Terms and licence texts |
| --- | --- | --- |
| [`caddforge-opencosmors` `0.0.1`](https://pypi.org/project/caddforge-opencosmors/0.0.1/) | [openCOSMO-RS_py commit 64e42bb](https://github.com/TUHH-TVT/openCOSMO-RS_py/tree/64e42bbfa1d9eda93714d7a346d5cbfdeb8dc5d1) | [LGPLv3](../assets/licenses/caddforge-opencosmors-LICENSE.txt), incorporating [GPLv3](../assets/licenses/caddforge-opencosmors-COPYING.txt) |
| [`caddforge-unidock-tools` `1.1.3`](https://pypi.org/project/caddforge-unidock-tools/1.1.3/) | [Uni-Dock tag 1.1.3, commit caf3161](https://github.com/dptech-corp/Uni-Dock/tree/caf3161b28f7ceb5aa3b13bc98a505cb76a39db3/unidock_tools) | Python code: [Apache-2.0](../assets/licenses/caddforge-unidock-tools-LICENSE.txt); AutoGrid executable and parameter data: [GPLv2 or later](../assets/licenses/autogrid-COPYING-GPL-2.txt) |

The import names remain `opencosmorspy` and `unidock_tools`; the Uni-Dock Tools
command remains `unidocktools`. The openCOSMO-RS licence follows the newer
upstream `LICENSE` and confirmed licence-change commit; its historical README
and setup metadata have an outdated GPLv2 statement. Its wheel must be supplied
with its matching complete source archive and LGPL/GPL texts.

The maintained Uni-Dock Tools distribution replaces its original prebuilt AutoGrid
executable with a validated Linux x86-64 build reported as `4.2.9+caddforge.1`.
Its source is [AutoGrid v4.2.9](https://github.com/ccsb-scripps/AutoGrid/tree/6d2847beaeac8ff43ca99094707fd74e3ca1ff37)
with a documented compatibility patch, including the GPL-licensed directional
hydrogen-bond vector loop from
[commit c3d5eafe](https://github.com/ccsb-scripps/AutoGrid/blob/c3d5eafe08e53c59d4479f9338b6e769e8ccdbb2/main.cpp).
The source, original GPL text, patch, offline build helper, and provenance are
included in both its wheel and source archive. Wheel installation places these
under `share/caddforge-unidock-tools/autogrid/` in the Python environment.
The matching GCC 11.4.0 OpenMP runtime is statically linked under GPLv3-or-later
with the GCC Runtime Library Exception 3.1. Its
[GPL text](../assets/licenses/autogrid-GCC-RUNTIME-COPYING-GPL-3.txt),
[exception](../assets/licenses/autogrid-GCC-RUNTIME-EXCEPTION.txt), and
[original notice](../assets/licenses/autogrid-GCC-RUNTIME-NOTICE.txt) are included.
The exception permits this GCC-compiled combination without changing the
licences of the independent AutoGrid and Uni-Dock Tools code. The
`manylinux_2_28_x86_64` wheel needs Linux x86-64 with glibc 2.28 or newer; users
need no separate `libgomp` installation.
The old ADFR Suite executable was identified exactly, but its complete source
could not be verified; that binary is excluded. Optional BH-tree source files
with conflicting MSMS-specific notices are neither distributed nor compiled.

The original `AD4.1_bound.dat` retains the copyright of Garrett M. Morris,
David S. Goodsell, Ruth Huey, and Arthur J. Olson. AutoGrid source retains The
Scripps Research Institute notices. These components retain GPLv2-or-later terms;
the complete distribution is not solely Apache-2.0. All 87 AD4 maps in the three
public regression boxes match the original executable exactly. The direct atom
scan is slower for AD4 grid generation; current default CADDForge receptor
preparation does not generate those grids. GPU docking is not covered by those
checks; see the release's [validation report](https://github.com/idorsia/caddforge-unidock-tools/blob/v1.1.3/VALIDATION.md)
and source README for practical limits.

Each distribution preserves upstream authors, original notices and licence files,
and records the exact revision and runtime hashes in `UPSTREAM.json`. CADDForge
itself remains MIT licensed; renaming these dependencies does not relicense them.
Both published distributions were installed together from public PyPI in a
fresh Python 3.12 Linux x86-64 environment. Imports, command help, the bundled
AutoGrid executable and source hashes, and a water/ethanol COSMO-RS numerical
regression passed. The edited QM and docking sources now require
`caddforge-opencosmors==0.0.1` and `caddforge-unidock-tools==1.1.3`,
respectively. Release updated components and test new bundle pins before
claiming a complete public CADDForge installation.

## Other CADDForge packages

The GUI ships React's full MIT text and copyright notice in
`caddforge_gui/static/THIRD_PARTY_LICENSES`. Its Mol* helper loads the upstream
viewer at runtime. The MD package preserves the vendored OpenBPMD notice and MIT
licence in its source and wheel. Scientific method citations are listed
separately in [Method References](references.md).

When changing the theme, frontend dependencies, or embedded assets, review and
update these notices and full texts against the actual generated distribution.
Preserve embedded upstream comments when rebuilding JavaScript and CSS.

## GaMD integrator in MD 0.15.0

The GaMD tool vendors the MIT-licensed scientific integrator subset from
[MiaoLab20/gamd-openmm, commit fb738c9037a48800ddba726657db3a19e394ebad](https://github.com/MiaoLab20/gamd-openmm/tree/fb738c9037a48800ddba726657db3a19e394ebad).
Copyright (c) 2020 University of Kansas. The [complete MIT licence](../assets/licenses/gamd-openmm-LICENSE.txt)
is included here and in MD wheel/sdist artifacts. The vendored NOTICE records
retained files and corrections to imports, units, first-step thermostat coefficients,
energy-update ordering, safe denominators, boost truncation, calibration statistics
and per-step monotonicity tracking. See [Copeland et al. (2022)](https://doi.org/10.1021/acs.jpcb.2c03765)
and the [GaMD guide](../plugins/md.md#gamd). No PyReweighting source is redistributed.

## OpenFE ABFE reference settings

The FEP 0.8.0 settings editor includes a fallback catalogue generated from
OpenFE 1.9.1 and GUFE 1.8.0 model metadata, with CADDForge defaults and presentation
labels. These projects are copyright © 2022 OpenFreeEnergy and licensed under MIT.
The catalogue contains metadata rather than executable engine code. Installed
OpenFE models take precedence when available. The FEP wheel retains both licence
texts alongside the reference catalogue; documentation copies are available here:
[OpenFE licence](../assets/licenses/openfe-LICENSE.txt) and
[GUFE licence](../assets/licenses/gufe-LICENSE.txt).

The MD 0.15.0 OpenBPMD coordinate/scoring correction is a local adaptation. Its
vendored NOTICE records continuous-coordinate output, native score definitions,
selection corrections and validation provenance. The upstream MIT copyright,
permission and disclaimer are retained in source and built distributions.
