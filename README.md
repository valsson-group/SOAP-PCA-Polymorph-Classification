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

### Command-line usage of the SOAP generation and PCA transformation script
1. SOAP generation from simulation trajectories / molecular snapshots
   - Specify the folder of the stored .gro files for the snapshot from each phase to generate SOAP vectors from and the SOAP generation parameters.

   ```
   python SOAP_generator.py [--r_cut R_CUT] [--n_max N_MAX] [--l_max L_MAX] [--heavy_atom_averaging] --save_directory SAVE_DIRECTORY --frames_directory FRAMES_DIRECTORY
   ```
2. PCA transformation of the SOAP vectors
   - For applying a PCA transformation on the generated SOAP vectors.
   - The PCA components are stored as .csv files in the named folder for plotting (the default is a PCA of 3 components).
   - The PCA model post fitting is stored for testing and further use as a pickel (.pkl) file in the save directory.

   ```
   python PCA_transformer.py [--n_components N_COMPONENTS] --npz_directory NPZ_DIRECTORY --save_directory SAVE_DIRECTORY
   ```

### Trajectory Analysis
The `scripts/` folder has two Python scripts to analyse the PCA results from a trajectory

After performing the PCA of the SOAP vectors from each frame of the trajectory, there are two metrics to calculate, `<PC1> or <PC2>` and the sigmoidal function to count the number of frames between the two phases to classify them based on the KDE of the PC1 or PC2 components of the two phases.


## Acknowledgements
