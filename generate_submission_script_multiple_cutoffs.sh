#!/bin/bash

# Define variables
frames_dir="../../frames/GAFF2-AM1-BCC/train_frames/"
cutoffs=(6.0)              # List of cutoff values to loop through
save_SOAP_vectors="SOAP_vectors"
save_PCA_components="PCA_components"
save_plots="Plots"
python_dir="$HOME/miniforge3/envs/DScribe/bin"   # Replace '~' with $HOME for proper expansion
components_for_pca=3                            # Ensure this is an integer if needed
component_for_benchmarking=10
# Loop through each cutoff value
for cutoff in "${cutoffs[@]}"
do
    # Create a directory for the current cutoff
    cutoff_dir="cutoff_${cutoff}"
    mkdir -p "$cutoff_dir"
    cp scripts/*.py "$cutoff_dir"
    # Generate the batch script name
    batch_script="${cutoff_dir}/calculation_SOAP_PCA_cutoff_${cutoff}.sub"

    # Write the SLURM batch script
    cat <<EOF > "$batch_script"
#!/bin/bash
#
#SBATCH --job-name=calc_$cutoff
#SBATCH -e slurm-%j.err                # Separate error file
#SBATCH -o slurm-%j.out                # Output file
#SBATCH --ntasks-per-node=1            ## Number of tasks per node
#SBATCH --cpus-per-task=1              ## Number of CPUs per task
#SBATCH --nodes=1                      ## Number of nodes to be used
#SBATCH -p short.36
#SBATCH --time=24:00:00                ## Time limit
# Echo start time and set OMP_NUM_THREADS
echo "# Starting calculation: \$(date)"
export OMP_NUM_THREADS=\${SLURM_NTASKS_PER_NODE}
echo "OMP_NUM_THREADS=\${OMP_NUM_THREADS}"

# Define variables inside the script
frames_dir="${frames_dir}"
cutoff="${cutoff}"
n_components="${components_for_pca}"
soap_vectors_dir="${save_SOAP_vectors}"
pca_vecs_save_dir="${save_PCA_components}"
plots_dir="${save_plots}"
python_dir="${python_dir}"
component_benchmarking="${component_for_benchmarking}"

# Print the variables for debugging purposes
echo "Frames directory: \${frames_dir}"
echo "Cutoff: \${cutoff}"
echo "SOAP vectors directory: \${soap_vectors_dir}"
echo "PCA vectors save directory: \${pca_vecs_save_dir}"
echo "Plots directory: \${plots_dir}"
echo "Python executable directory: \${python_dir}"

# Run the Python scripts with the values stored in the variables
"\${python_dir}/python" SOAP_generation_added_parser.py --r_cut "\${cutoff}" --save_directory "\${soap_vectors_dir}" --frames_directory "\${frames_dir}"

"\${python_dir}/python" PCA_transformer.py --n_components "\${n_components}" --npz_directory "\${soap_vectors_dir}" --save_directory "\${pca_vecs_save_dir}"

"\${python_dir}/python" Plot_SOAP_PCA.py --csv_file_path "\${pca_vecs_save_dir}" --save_file_path "\${plots_dir}"

# Echo end time
echo "# Ending calculation: \$(date)"
EOF

    # Provide feedback on successful script generation
    echo "Batch script created: $batch_script"

    # Optionally submit the SLURM job after generating the script
    #sbatch "$batch_script"

done

