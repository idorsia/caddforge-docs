# Plugin Catalog

Plugins provide scientific workflows while reusing the shared CADDForge runtime.

The central plugin pages summarize the available tools and their main inputs, outputs, and external
requirements. The existing plugin `README.md` files remain in place for now and can continue to hold
package-local details until the central docs fully replace them.

See the [plugin version matrix](version-matrix.md) for the exact plugin revisions described by these
pages.

## Available plugin packages

| Plugin | Tools |
| --- | --- |
| Docking | `unidock`, `idockya`, `gnina` |
| Descriptors | `ani-psa`, `phesa`, `ani-conformers`, `cluster-molecules`, `dimorphite` |
| MD | [`fix-structure`](md.md#fix-structure), `center-and-align`, `extract-frames`, `cluster-representative`, [`cluster-complexes`](md.md#cluster-complexes), `plain-md`, `trajectory-analysis`, [`stripes`](md.md#stripes), [`stripes-similarity`](md.md#stripes-similarity), `gamd`, `gamd-analysis`, [`minimize`](md.md#minimize), `openbpmd`, `grand`, `inducia`, `ligand-parameters` |
| FEP | [`rbfe`](fep.md#rbfe), `openfe-abfe`, [`openfe-abfe-extend`](fep.md#extend-selected-abfe-states), `openfe-rbfe-septop` |
| QM | `transfer-free-energy` |
| ML | `simple-gp`, `pca`, `model-zoo`, `model-factory`, `explore-classifier`, `classifier-threshold`, `annalog` |
| [Structure](structure.md) (0.1.0, installed separately) | [`databases`](structure.md#databases), [`colabfold-search`](structure.md#colabfold-search), [`predict`](structure.md#predict), [`cofoldia`](structure.md#cofoldia) |
| Data Science | `csv-scatter`, `distribution-diagnostics` |
