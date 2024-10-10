import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
import glob
import os
from sklearn.decomposition import IncrementalPCA
import argparse
import pickle as pk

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
scaler=StandardScaler()
scaled_data_per_phase=[]

for file_name in npz_files:
    base_name = os.path.basename(file_name)
    phase_name = base_name.split('_')[2]  # Extract the phase name from the file name
    var_name = f"SOAP_{phase_name}"  # Generate a variable name dynamically
    print(f"Processing {phase_name}: loading file {file_name} into variable {var_name}")

    # Load the numpy array from the .npz file
    loaded_array = np.load(file_name)['arr_0']  # Adjust 'arr_0' if necessary
    print(len(loaded_array))

    for frame_index in range(len(loaded_array)):
        scaler.partial_fit(loaded_array[frame_index])
    variable_names.append(var_name)

for file_name in npz_files:
    print("Scaling ",file_name)
    # Load the numpy array from the .npz file
    loaded_array = np.load(file_name)['arr_0']
    scaled_data=[]
    for frame_index in range(len(loaded_array)):
        scaled_df=pd.DataFrame(scaler.transform(loaded_array[frame_index]))
        scaled_data.append(scaled_df)
    print(len(scaled_data))
    scaled_data_per_phase.append(scaled_data)

print("Phases scaled ",len(scaled_data_per_phase))

n_components=args.n_components
pca=IncrementalPCA(n_components=n_components)

for phase_index in range(len(variable_names)):
    for frame_index in range(len(scaled_data_per_phase[0])):
        pca.partial_fit(scaled_data_per_phase[phase_index][frame_index])

pk.dump(pca, open("pca_trained.pkl","wb"))

column_names = ['PC' + str(i) for i in range(1, n_components + 1)]
save_dir = args.save_directory
os.makedirs(save_dir, exist_ok=True)

for phase_index in range(len(variable_names)):
    phase_name=variable_names[phase_index]
    save_path = os.path.join(save_dir, f'{phase_name}_pca_components.csv')
    header_written=False
    phase_transformed_data=[]
    for frame_index in range(len(scaled_data_per_phase[0])):
        transformed_data=pd.DataFrame(pca.transform(scaled_data_per_phase[phase_index][frame_index]),columns=column_names)
        phase_transformed_data.append(transformed_data)
        
    combined_per_phase=pd.concat(phase_transformed_data,ignore_index=True)
    combined_per_phase.to_csv(save_path,index=False)




    
