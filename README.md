# SOAP-PCA Classification of Molecular Crystal Polymorphs

Code for classification of molecular crystals using SOAP-PCA.  


## Authors
- Kriti Alam, University of North Texas

## Requirments
- scikit-learn
- MDAnalysis
- numpy
- DScribe
- ASE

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

### `<PC1>` and `<PC2>`
The `<PC1>` and `<PC2>` are the average PC's for each frame, that is, averaged over each frame, accounting for all the molecules in the frame.
The script `average_PC1_PC2_frame.py` will be used for this case by specifying the directory of the stored PCA components for each phase (from the `PCA_transformer.py` script) inside the script. On running the script, there is a csv file for the `<PC1>` and `<PC2>` with time.

### Counting frames using a sigmoidal function from the trajectory
The `sigmoidal_from_PCA.py` script is used to classify the frames between two phases as well as intermediate frames to have a continuous sigmoidal function between the two states.

## Acknowledgements
This research was entirely supported by the US Department of Energy (DOE), Office of Science, Basic Energy Sciences (BES), CPIMS Program, under Award DE-SC0024283. All simulations were run on CRUNTCH4, the  University of North Texas Chemistry Department HPC cluster that is supported by the National Science Foundation (NSF) under Award No. OAC-2117247. 


