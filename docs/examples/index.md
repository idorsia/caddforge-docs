# Example Library

Start with the [local workflow](../getting-started/first-workflow.md) and [small pipeline](../getting-started/first-pipeline.md). Their synthetic inputs and expected outputs are included and exercised by integration tests. See [data provenance](quickstart/README.md).

## Scientific configuration templates

These templates accompany the public plugin pages. They need prepared inputs and the scientific runtimes listed below. For released tools, schema checks use the tagged components in the [version matrix](../plugins/version-matrix.md). Replace placeholders, check molecular preparation, and scale compute settings before running a scientific job.

| Workflow | Configuration | Runtime / preparation |
| --- | --- | --- |
| [`docking/unidock`](../plugins/docking.md#unidock) | [YAML](tools/docking-unidock.yaml) | Uni-Dock executable, supported GPU; prepared PDBQT receptor and ligand SDF; replace box center/size |
| [`docking/idockya`](../plugins/docking.md#idockya) | [YAML](tools/docking-idockya.yaml) | pyocl-idor/OpenChemLib (Java 21+); receptor and native ligand SDF in the same frame |
| [`docking/gnina`](../plugins/docking.md#gnina) | [YAML](tools/docking-gnina.yaml) | GNINA executable; prepared receptor and ligands; review CNN/GPU settings |
| [`descriptors/aimnet2-single-point`](../plugins/descriptors.md#aimnet2-single-point) | [YAML](tools/descriptors-aimnet2-single-point.yaml) | AIMNet2-2025 weights. 3D SDF with explicit hydrogen coordinates |
| [`descriptors/aimnet2-conformers`](../plugins/descriptors.md#aimnet2-conformers) | [YAML](tools/descriptors-aimnet2-conformers.yaml) | AIMNet2-2025 weights and ASE. One connected molecule per input with MMFF94s coverage |
| [`descriptors/aimnet2-psa`](../plugins/descriptors.md#aimnet2-psa) | [YAML](tools/descriptors-aimnet2-psa.yaml) | AIMNet2-2025 weights and ASE. MMFF94s coverage and van der Waals radii |
| [`descriptors/ani-psa`](../plugins/descriptors.md#ani-psa) | [YAML](tools/descriptors-ani-psa.yaml) | RDKit, TorchANI and model weights; check allowed elements and conformer settings |
| [`descriptors/phesa`](../plugins/descriptors.md#phesa) | [YAML](tools/descriptors-phesa.yaml) | pyocl-idor/OpenChemLib (Java 21+); validated reference chemistry and coordinate-frame handling |
| [`descriptors/ani-conformers`](../plugins/descriptors.md#ani-conformers) | [YAML](tools/descriptors-ani-conformers.yaml) | RDKit, TorchANI and model weights; SMILES and supported elements |
| [`descriptors/cluster-molecules`](../plugins/descriptors.md#cluster-molecules) | [YAML](tools/descriptors-cluster-molecules.yaml) | RDKit and declared clustering dependencies; CSV/SMILES/SDF inputs; select a sensible cluster count |
| [`md/fix-structure`](../plugins/md.md#fix-structure) | [YAML](tools/md-fix-structure.yaml) | OpenMM/PDBFixer and matching force fields; check protonation, termini, and untouched cofactors |
| [`md/center-and-align`](../plugins/md.md#center-and-align) | [YAML](tools/md-center-and-align.yaml) | MDAnalysis; matching topology and trajectory, atom selections |
| [`md/extract-frames`](../plugins/md.md#extract-frames) | [YAML](tools/md-extract-frames.yaml) | MDAnalysis and applicable trajectory readers; frame/time selections |
| [`md/cluster-representative`](../plugins/md.md#cluster-representative) | [YAML](tools/md-cluster-representative.yaml) | MDAnalysis and clustering stack; matching topology/trajectory and representative criteria |
| [`md/cluster-complexes`](../plugins/md.md#cluster-complexes) | [YAML](tools/md-cluster-complexes.yaml) | Gemmi, RDKit, SciPy; pose manifests with SDF poses and PDB/mmCIF receptors; benchmark the thresholds |
| [`md/gamd`](../plugins/md.md#gamd) | [YAML](tools/md-gamd.yaml) | Core 0.27.0 and MD 0.16.0, AmberTools, OpenMM; resolved protein/ligand chemistry |
| [`md/plain-md`](../plugins/md.md#plain-md) | [YAML](tools/md-plain-md.yaml) | OpenMM and preparation/parameterization stack; authoritative protein/ligand chemistry |
| [`md/minimize`](../plugins/md.md#minimize) | [YAML](tools/md-minimize.yaml) | OpenMM, ParmEd and AmberTools for automatic preparation; or validated prepared topology and mapping |
| [`md/openbpmd`](../plugins/md.md#openbpmd) | [YAML](tools/md-openbpmd.yaml) | OpenMM, OpenBPMD preparation stack and AmberTools; complete complex and ligand chemistry |
| [`md/grand`](../plugins/md.md#grand) | [YAML](tools/md-grand.yaml) | grand, OpenMM, OpenMMTools/force fields and OpenFF; ligand-centered pocket and parameterized complex |
| [`md/inducia`](../plugins/md.md#inducia) | [YAML](tools/md-inducia.yaml) | Public descriptor/docking dependencies, GNINA, grand, OpenMM, AmberTools and OpenBPMD; prepared inputs |
| [`fep/rbfe`](../plugins/fep.md#rbfe) | [YAML](tools/fep-rbfe.yaml) | FEP 0.12.0, OpenFE 1.13.0, and a reviewed network bundle |
| [`fep/openfe-abfe`](../plugins/fep.md#openfe-abfe) | [YAML](tools/fep-openfe-abfe.yaml) | OpenFE, OpenFF and parameterization stack; prepared complex, convergence assessment |
| [`fep/openfe-rbfe-septop`](../plugins/fep.md#openfe-rbfe-septop) | [YAML](tools/fep-openfe-rbfe-septop.yaml) | OpenFE/SepTop runtime, ligand mapping and parameterization; scientifically suitable paired systems |
| [`qm/transfer-free-energy`](../plugins/qm.md#transfer-free-energy) | [YAML](tools/qm-transfer-free-energy.yaml) | PySCF/openCOSMO-RS stack; conformers, solvent structures, and standard state |
| [`ml/simple-gp`](../plugins/ml.md#simple-gp) | [YAML](tools/ml-simple-gp.yaml) | Declared GP/ML stack; numeric CSV features and training/prediction split |
| [`ml/pca`](../plugins/ml.md#pca) | [YAML](tools/ml-pca.yaml) | Declared ML stack; numeric CSV and appropriate preprocessing |
| [`ml/model-zoo`](../plugins/ml.md#model-zoo) | [YAML](tools/ml-model-zoo.yaml) | Dependencies for selected registry models; leakage-free training/validation data |
| [`ml/model-factory`](../plugins/ml.md#model-factory) | [YAML](tools/ml-model-factory.yaml) | Dependencies for selected registry models; explicit target/task and split |
| [`ml/explore-classifier`](../plugins/ml.md#explore-classifier) | [YAML](tools/ml-explore-classifier.yaml) | Interactive UI dependencies and prepared classification data |
| [`datascience/csv-scatter`](../plugins/datascience.md#csv-scatter) | [YAML](tools/datascience-csv-scatter.yaml) | pandas/Bokeh; CSV columns and optional RDKit for molecule hover |
| [`datascience/distribution-diagnostics`](../plugins/datascience.md#distribution-diagnostics) | [YAML](tools/datascience-distribution-diagnostics.yaml) | pandas/SciPy/Matplotlib; numeric CSV column; runnable synthetic tutorial also supplied |

## Run a downloaded template

Save [run_tool.py](run_tool.py) beside a chosen configuration. Supply all input files,
then run from that directory so relative workflow paths resolve consistently:

```bash
caddforge show-config datascience distribution-diagnostics
caddforge run datascience distribution-diagnostics --config diagnostics.yaml
python run_tool.py datascience distribution-diagnostics diagnostics.yaml
```

Use your template's section, tool, and filename in these commands. The Python runner
uses `get_tool` and `submit_workflow`, passes declared input ports for runtime staging,
and checks the canonical result. For Slurm, it prints the submitted job ID; inspect
status before reading completed outputs. Per-plugin pages explain expected files and
result keys. No generic CLI command validates the scientific suitability of inputs.

## Units and preparation

| Family | Quantities to record |
| --- | --- |
| Docking / alignment | Coordinate frame and distance units; score definition, not an inferred affinity unit |
| MD / minimization | Length/time/temperature units in field names; engine energy units, force field, and restraint definitions |
| FEP / QM | Energy units reported by the selected engine, temperature, standard state, uncertainty/convergence |
| Descriptors | Descriptor/model definition; PheSA frame behavior; dimensionless similarities where appropriate |
| ML / data science | Feature/target units, transformations, split and seed; synthetic examples are dimensionless |

See [scientific interpretation](../explanation/reproducibility.md) and
[method references](../explanation/references.md). Advanced
[pipeline templates](../pipelines/examples.md) and
[minimization configurations](minimize/ligand_only.yaml) require prepared input data;
their schema checks are separate from real scientific execution.
