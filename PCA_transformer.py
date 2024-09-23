import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
import glob
import os
from sklearn.decomposition import IncrementalPCA
import argparse

def parse_arguments():
    parser = argparse.ArgumentParser(description='Transform SOAP vectors by applying Principal Component Analysis (PCA)')
    parser.add_argument('--n_components', type=int, default=3,
                        help='Number of components for applying PCA transformation')
    parser.add_argument('--npz_directory', type=str, required=True, help='The directory for the saved SOAP vectors')
    parser.add_argument('--save_directory',type=str,required=True,help='The directory to save the .csv files for the components')

    args = parser.parse_args()

    return args

if __name__ == '__main__':
    # Parse command-line arguments
    args = parse_arguments()

npz_directory = args.npz_directory

# File pattern to detect .npz files in the specified directory
npz_files = glob.glob(os.path.join(npz_directory, "*_SOAP_vectors.npz"))

# Initialize an empty list to store variable names
variable_names = []

for file_name in npz_files:
    base_name = os.path.basename(file_name)
    phase_name = base_name.split('_')[0]  # Extract the phase name from the file name
    var_name = f"SOAP_{phase_name}"  # Generate a variable name dynamically
    print(f"Processing {phase_name}: loading file {file_name} into variable {var_name}")

    # Load the numpy array from the .npz file
    loaded_array = np.load(file_name)['arr_0']  # Adjust 'arr_0' if necessary
    locals()[var_name] = loaded_array
    variable_names.append(var_name)

# Now, collect the loaded arrays into a list (phase_soaps)
phase_soaps = []
for var_name in variable_names:
    try:
        phase_soaps.append(locals()[var_name])
        print(f"Added {var_name} to phase_soaps.")
    except KeyError:
        print(f"Warning: {var_name} not found in locals(). Skipping.")
scaler=StandardScaler()
scaled_data_per_phase=[]
for phase_index in range(len(phase_soaps)):
    for frame_index in range(len(phase_soaps[0])):
        scaler.partial_fit(phase_soaps[phase_index][frame_index])

for phase_index in range(len(phase_soaps)):
    for frame_index in range(len(phase_soaps[0])):
        scaled_data_per_phase.append(pd.DataFrame(scaler.transform(phase_soaps[phase_index][frame_index])))

n_components=args.n_components
pca=IncrementalPCA(n_components=n_components)

for data in scaled_data_per_phase:
    pca.partial_fit(data)

combined_dfs = [pd.concat([pd.DataFrame(f) for f in phase]) for phase in phase_soaps]
column_names = ['PC' + str(i) for i in range(1, n_components + 1)]
transformed_phases = [pd.DataFrame(pca.transform(scaler.transform(df)), columns=column_names) for df in combined_dfs]

save_dir = args.save_directory
os.makedirs(save_dir, exist_ok=True)

for idx, phase_name in enumerate(variable_names):
    save_path = os.path.join(save_dir, f'{phase_name}_pca_components.csv')
    transformed_phases[idx].to_csv(save_path, index=False)
