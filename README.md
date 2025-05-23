# SOAP-PCA Classification of Molecular Crystal Polymorphs

Code for classification of molecular crystals using SOAP-PCA.  


## Authors
- Kriti Alam, University of North Texas

## Requirments
- scikit-learn
- MDAnalysis
- numpy
- DScribe
- ase

## Project Structure
The code is structured as follows:
- `scripts/` : Contains scripts for SOAP generation, PCA calculation, and Visualization.

## Instructions
Here is an example of how to setup a training workflow.

### Loading the dataset
1. First the dataset can be prepared by generating simulation frames from MD trajectory. The SOAP generation script runs on .gro files and has an argparse related to the SOAP parameters for the calculation
2. The script will generate .npz files for the SOAP vectors for each frame stored as folders for each phase 
```python
```
### Command-line usage of the SOAP generation and PCA transformation script
1. SOAP generator code
   Specify the folder of the stored .gro files for the snapshot from each phase to generate SOAP vectors from and the SOAP generation parameters.
   
   SOAP_generator.py [-h] [--r_cut R_CUT] [--n_max N_MAX] [--l_max L_MAX] [--heavy_atom_averaging] --save_directory SAVE_DIRECTORY --frames_directory FRAMES_DIRECTORY

Generate and save SOAP vectors.

options:
  -h, --help            show this help message and exit
  --r_cut R_CUT         Cutoff radius for SOAP descriptor (default is 7.0).
  --n_max N_MAX         Maximum number of radial basis functions (default is 10).
  --l_max L_MAX         Maximum degree of spherical harmonics (default is 6).
  --heavy_atom_averaging
                        Flag to enable only heavy atom averaging(excluding -H atoms) (default is False).
  --save_directory SAVE_DIRECTORY
                        Directory to save SOAP vectors.
  --frames_directory FRAMES_DIRECTORY
                        Directory of the frames for the analysis

## Acknowledgements
