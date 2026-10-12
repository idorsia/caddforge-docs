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

## Other CADDForge packages

The GUI ships React's full MIT text and copyright notice in
`caddforge_gui/static/THIRD_PARTY_LICENSES`. Its Mol* helper loads the upstream
viewer at runtime. The MD package preserves the vendored OpenBPMD notice and MIT
licence in its source and wheel. Scientific method citations are listed
separately in [Method References](references.md).

When changing the theme, frontend dependencies, or embedded assets, review and
update these notices and full texts against the actual generated distribution.
Preserve embedded upstream comments when rebuilding JavaScript and CSS.
