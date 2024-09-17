import os
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
import numpy as np
import glob

#os.chdir('/storage/nas_scr/shared/groups/valsson/Kriti-Runs/Crystal_Project/SOAP_PCA/SOAP-PABA/SOAP_generation_script')

def extract_phase_names(variable_names):
    # Extract phase names from variable names
    return [var.split('_')[-1] for var in variable_names]

def data_for_pca(phase_soaps):
    # Convert each phase's NumPy array list to a combined DataFrame for each phase
    combined_dfs = [pd.concat([pd.DataFrame(f) for f in phase]) for phase in phase_soaps]

    # Initialize the StandardScaler
    scaler = StandardScaler()

    # Partial fit on each phase's data
    for phase_df in combined_dfs:
        scaler.partial_fit(phase_df)

    # Transform and combine all DataFrames into one DataFrame for scaling and PCA
    scaled_dfs = [pd.DataFrame(scaler.transform(phase_df)) for phase_df in combined_dfs]
    scaled_data = pd.concat(scaled_dfs)

    return scaled_data, combined_dfs, scaler

def pca_and_save(variable_names, phase_soaps, n_components, save_dir=None):
    # Retrieve SOAP data using the variable names
    phase_names = extract_phase_names(variable_names)

    # Process the input data
    scaled_data, combined_dfs, scaler = data_for_pca(phase_soaps)
    column_names = ['PC' + str(i) for i in range(1, n_components + 1)]

    # Initialize and fit PCA on the combined scaled data
    pca = PCA(n_components=n_components)
    pca.fit(scaled_data)

    # Transform each phase separately using the fitted PCA (no need to scale again)
    transformed_phases = [pd.DataFrame(pca.transform(df), columns=column_names) for df in combined_dfs]

    # Save transformed phases to CSV files in the specified directory, if provided
    if save_dir:
        os.makedirs(save_dir, exist_ok=True)
        for idx, phase_name in enumerate(variable_names):
            save_path = os.path.join(save_dir, f'{phase_name}_pca_components.csv')
            try:
                transformed_phases[idx].to_csv(save_path, index=False)
                print(f'Successfully saved: {save_path}')
            except Exception as e:
                print(f'Error saving {save_path}: {e}')

# Path to the directory containing the .npz files
npz_directory = '/storage/nas_scr/shared/groups/valsson/Kriti-Runs/Crystal_Project/SOAP_PCA/SOAP-PABA/SOAP_all_cutoff/SOAP_cutoff_7.0/SOAP_vecs'

# File pattern to detect .npz files in the specified directory
npz_files = glob.glob(os.path.join(npz_directory, "*_SOAP_vectors.npz"))

# Initialize an empty list to store variable names
variable_names = []

# Loop through detected .npz files and load them into the corresponding variables
for file_name in npz_files:
    base_name = os.path.basename(file_name)
    phase_name = base_name.split('_')[0]  # Extract the phase name from the file name
    var_name = f"SOAP_PABA_{phase_name}"  # Generate a variable name dynamically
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


n_components = 3
save_dir = '/storage/nas_scr/shared/groups/valsson/Kriti-Runs/Crystal_Project/SOAP_PCA/SOAP-PABA/SOAP_all_cutoff/SOAP_cutoff_7.0/SOAP_vecs/PCA_comps'

pca_and_save(variable_names,phase_soaps,n_components, save_dir)

