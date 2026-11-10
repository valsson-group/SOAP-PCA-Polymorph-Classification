# SOAP-PCA Classification of Molecular Crystal Polymorphs

Code for classifying molecular crystal polymorphs (and their melt) using SOAP descriptors followed by PCA.

Pipeline overview:

```
.gro frames (one folder per phase)
   │  SOAP_generation_added_parser.py
   ▼
<phase>_SOAP_vectors.npz        (one SOAP vector per molecule, per frame)
   │  PCA_transformer.py
   ▼
<phase>_pca_components.csv      (PC1..PCn per molecule) + pca_trained.pkl + scaler_trained.pkl
   │  Plot_SOAP_PCA.py
   ▼
Histogram_and_KDE_for_each_component.png, Scatter_plot_between_PC1_and_PC2.png
   │  sigmoidal_from_PCA.py   (optional, trajectory analysis)
   ▼
summed_fn_value_per_frame_with_counti_PC1.csv
```

## Authors
- Kriti Alam, University of North Texas

## Requirements
Python packages:
- numpy
- pandas
- scikit-learn
- MDAnalysis
- DScribe
- ASE
- matplotlib
- seaborn

## Repository layout
| Path | Purpose |
|------|---------|
| `scripts/SOAP_generation_added_parser.py` | Step 1: SOAP vectors from `.gro` frames |
| `scripts/PCA_transformer.py` | Step 2: scale + PCA on the SOAP vectors |
| `scripts/Plot_SOAP_PCA.py` | Step 3: KDE/histogram and PC1-vs-PC2 scatter plots |
| `scripts/sigmoidal_from_PCA.py` | Optional: sigmoidal frame counting for a trajectory |
| `scripts/example_frames/` | Example `.gro` frames (ROY, pABA, Oxindole, Isonicotinamide, ROY melting) |
| `generate_submission_script_multiple_cutoffs.sh` | Writes a Slurm script that runs steps 1-3 for each SOAP cutoff |

## Step 0: Prepare the input frames
Extract frames from your MD trajectory as GROMACS `.gro` files and put **each phase in its own sub-folder** of one parent folder:

```
my_frames/                      <- this is --frames_directory
├── frames_Alpha/
│   ├── name-initial-geo-20ps.gro
│   ├── name-initial-geo-5000ps.gro
│   └── ...
├── frames_Beta/
│   └── ...
└── frames_Melt/
    └── ...
```

Requirements on the input:
- `--frames_directory` **must end with a trailing `/`** (the script appends `*/` to it to find the phase folders).
- Every file name must end in `-<time>ps.gro` (for example `...-geo-5000ps.gro`). The script sorts the frames by that number.
- The sub-folder name becomes the phase name, so give each phase a **unique, short name without extra underscores** (see the note under Step 2).
- All molecules should be residues in the `.gro` file, with the same atoms in every molecule. Atom types `DUMMY` are ignored, and `H` can be excluded from the averaging with `--heavy_atom_averaging`.

See `scripts/example_frames/` for a working layout.

## Running the workflow

### Option A: Slurm (recommended, runs all three steps)
Do not run the calculations on the login node. Use the helper script to generate a Slurm job.

1. Open `generate_submission_script_multiple_cutoffs.sh` and fill in the variables at the top:
   - `frames_dir` : absolute path to the parent folder of the phase folders (with trailing `/`)
   - `cutoffs` : list of SOAP cutoff radii, for example `(5.0 6.0 7.0)`
   - `python_dir` : folder containing the `python` executable of an environment with the packages above (for example `/path/to/env/bin`)
   - `components_for_pca` : number of PCA components (default 3)
   - the Slurm partition (`-p`) and time limit inside the heredoc, if needed
2. From the repository root, generate the job scripts:
   ```
   bash generate_submission_script_multiple_cutoffs.sh
   ```
   For each cutoff this creates `cutoff_<value>/`, copies `scripts/*.py` into it, and writes `cutoff_<value>/calculation_SOAP_PCA_cutoff_<value>.sub`.
3. Review the generated `.sub` file, then submit it from inside its folder (outputs are written relative to that folder):
   ```
   cd cutoff_6.0
   sbatch calculation_SOAP_PCA_cutoff_6.0.sub
   ```
   (The `sbatch` line inside the generator is commented out, so nothing is submitted automatically.)

Results appear in `cutoff_<value>/` as `SOAP_vectors/`, `PCA_components/`, `Plots/`, plus `pca_trained.pkl` and `scaler_trained.pkl`.

### Option B: Run each step manually (inside a Slurm job or interactive allocation)

**Step 1. SOAP generation** (`scripts/SOAP_generation_added_parser.py`)
```
python SOAP_generation_added_parser.py \
    --frames_directory /path/to/my_frames/ \
    --save_directory SOAP_vectors \
    --r_cut 6.0 --n_max 10 --l_max 6 [--heavy_atom_averaging]
```
| Argument | Default | Meaning |
|----------|---------|---------|
| `--frames_directory` | required | Parent folder of the phase folders (trailing `/`) |
| `--save_directory` | required | Output folder (created if missing) |
| `--r_cut` | 7.0 | SOAP cutoff radius |
| `--n_max` | 10 | Number of radial basis functions |
| `--l_max` | 6 | Max degree of spherical harmonics |
| `--heavy_atom_averaging` | off | Exclude H atoms when averaging over the molecule |

Output: one `<phase>_SOAP_vectors.npz` per phase folder, array shape `(n_frames, n_molecules, n_features)`. Each molecule's vector is the average of the SOAP vectors of its atoms.

**Step 2. PCA** (`scripts/PCA_transformer.py`)
```
python PCA_transformer.py \
    --npz_directory SOAP_vectors \
    --save_directory PCA_components \
    --n_components 3
```
| Argument | Default | Meaning |
|----------|---------|---------|
| `--npz_directory` | required | Folder with the `*_SOAP_vectors.npz` files from Step 1 |
| `--save_directory` | required | Output folder for the `.csv` files (created if missing) |
| `--n_components` | 3 | Number of principal components |

The scaler and a single PCA are fitted on **all phases together**, so the phases share the same PC axes. Output:
- `PCA_components/<phase>_pca_components.csv`: columns `PC1 ... PCn`, one row per molecule per frame
- `pca_trained.pkl` and `scaler_trained.pkl`: the fitted models, written to the **current working directory** (not to `--save_directory`), for later testing on new data

> Note: the phase name is taken from the npz file name as `name.split('_')[2]`. With a folder called `frames_Alpha` the file is `frames_Alpha_SOAP_vectors.npz` and the phase is `Alpha`. If your folder names contain more underscores (for example `frames_ROY_Y` and `frames_ROY_R`), different phases can end up with the same name and overwrite each other's csv. Rename the folders so that the third `_`-separated field is unique.

**Step 3. Plots** (`scripts/Plot_SOAP_PCA.py`)
```
python Plot_SOAP_PCA.py --csv_file_path PCA_components --save_file_path Plots
```
| Argument | Default | Meaning |
|----------|---------|---------|
| `--csv_file_path` | required | Folder with the `*_pca_components.csv` files |
| `--save_file_path` | `.` | Output folder for the figures (created if missing) |

Output: `Histogram_and_KDE_for_each_component.png` and `Scatter_plot_between_PC1_and_PC2.png`. Phase labels come from the csv file names (the part after the first `_`); files with `Melt` in the name are plotted first. The scatter plot title is currently hard-coded to "ROY" in the script; edit it for other molecules.

## Trajectory analysis (optional)
After the PCA, the trajectory can be analysed with the sigmoidal counting function in `scripts/sigmoidal_from_PCA.py`. It uses the PC1 distribution of the molecules in each frame to count how many molecules are on each side of a threshold, giving a continuous measure between two phases.

The script has no command-line arguments. Edit these at the top/inside the script before running:
- `directory` : folder with the per-frame csv files (default `PCA_components`)
- `threshold_value_pc` and `c` in `calculate_sigmoid`, and `threshold_value_pc`, `p`, `q` in `calculate_less_than` / `calculate_more_than` : choose the thresholds from the KDE of PC1 of the two phases (from Step 3)

Input: csv files named `<time>_pca_components.csv` (for example `1000_pca_components.csv`), one per trajectory frame, each with a `PC1` column. These are the per-frame PCA components obtained by transforming each trajectory frame with the trained scaler and PCA.

Run:
```
python sigmoidal_from_PCA.py
```
Output: `summed_fn_value_per_frame_with_counti_PC1.csv` with columns `Time`, `Sigmoid_Value`, `LessThan_Function`, `MoreThan_Function`.

## Acknowledgements
This research was entirely supported by the US Department of Energy (DOE), Office of Science, Basic Energy Sciences (BES), CPIMS Program, under Award DE-SC0024283. All simulations were run on CRUNTCH4, the University of North Texas Chemistry Department HPC cluster that is supported by the National Science Foundation (NSF) under Award No. OAC-2117247.
