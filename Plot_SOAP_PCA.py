import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
import os
import pandas as pd
import glob
import argparse

def parse_arguments():
    parser = argparse.ArgumentParser(description='Plot the PCA components')
    parser.add_argument('--csv_file_path', type=str, required=True,
                        help='Directory of the csv files.')
    parser.add_argument('--save_file_path',type=str,default='.',required=False,
            help='Directory to save the plots')
    #parser.add_argument('--select_phases,',type=)
    args = parser.parse_args()
    return args

if __name__ == '__main__':
    args = parse_arguments()

def load_phase_data(folder_path, file_pattern='*.csv'):
    """
    Loads the CSV files matching the specified pattern from a folder.
    """
    # Use glob to find all CSV files in the folder matching the file pattern
    csv_paths = glob.glob(os.path.join(folder_path, file_pattern))

    csv_paths = sorted(csv_paths, key=lambda x: ('Melt' not in os.path.basename(x), os.path.basename(x)))

    # Load the data from each CSV file
    phase_data = [pd.read_csv(csv_path) for csv_path in csv_paths]
    
    return phase_data, csv_paths

def extract_phase_names(csv_paths):
    """
    Extracts phase names from the CSV file names.
    """
    # Extract phase names by splitting file names
    phase_names = [os.path.basename(path).split('_')[1] for path in csv_paths]

    phase_names=sorted(phase_names, key=lambda x: x != 'Melt')

    return phase_names

def pca_plot_from_csv(folder_path, file_pattern='*.csv', n_components=3, plot_hist=True,plot_selected_phases=False):
    """
    Plots the PCA components from CSV files in the specified folder.
    """
    # Load the phase data from the CSV files and get file paths
    transformed_phases, csv_paths = load_phase_data(folder_path, file_pattern)
    # Extract phase names from the file paths
    phase_names = extract_phase_names(csv_paths)
    
    # Define color map
    cmap = plt.get_cmap('tab20')
    num_phases = len(transformed_phases)
    colors = [cmap(i / num_phases) for i in range(num_phases)]
    
    # Plotting
    plt.figure(figsize=(15, 5))
    column_names = ['PC' + str(i) for i in range(1, n_components + 1)]

    for i, component in enumerate(column_names, 1):
        plt.subplot(1, n_components, i)

        if plot_hist:
            for j, (PC_phase, color) in enumerate(zip(transformed_phases, colors)):
                plt.hist(PC_phase[component], bins=100, alpha=0.3, density=True, label=phase_names[j], color=color)

        for j, (PC_phase, color) in enumerate(zip(transformed_phases, colors)):
            sns.kdeplot(PC_phase[component], bw_adjust=0.6, color=color)

        plt.title(f'KDE of {component}')
        plt.xlabel(component)
        plt.ylabel('Density')
        plt.legend()

    plt.tight_layout()
    plt.savefig(save_path+"/"+"Histogram_and_KDE_for_each_component.png",dpi=150)

def scatter_plot_from_csv(folder_path, file_pattern='*.csv'):
    """
    Creates a scatter plot of PC1 vs PC2 from CSV files in the specified folder.
    """
    # Load the phase data from the CSV files and get file paths
    transformed_phases, csv_paths = load_phase_data(folder_path,file_pattern)

    # Extract phase names from the file paths
    phase_names = extract_phase_names(csv_paths)

    plt.figure(figsize=(10, 10))

    # Define color map
    cmap = plt.get_cmap('tab20')
    num_phases = len(transformed_phases)
    colors = [cmap(i / num_phases) for i in range(num_phases)]

    # Plot scatter plots for each phase
    for PC_phase, color, label in zip(transformed_phases, colors, phase_names):
        plt.scatter(PC_phase['PC1'], PC_phase['PC2'], alpha=0.6, label=label, s=1.0, c=color)

    plt.xlabel('PC1')
    plt.ylabel('PC2')
    plt.legend(markerscale=6)
    plt.title('SOAP-PCA (Molecule Average) for ROY')
    plt.savefig(save_path+"/"+"Scatter_plot_between_PC1_and_PC2.png",dpi=150)

folder_path=args.csv_file_path
save_path=args.save_file_path
os.makedirs(save_path,exist_ok=True)
pca_plot_from_csv(folder_path)
scatter_plot_from_csv(folder_path)
