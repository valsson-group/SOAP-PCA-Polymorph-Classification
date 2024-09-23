#!/bin/bash

# Base directory for SOAP vectors storage
base_dir="/storage/nas_scr/shared/groups/valsson/Kriti-Runs/Crystal_Project/SOAP_PCA/SOAP-PABA/SOAP_all_cutoff/parsing_script_testing"
# Python script to run (replace with your actual script name)
python_script="/storage/nas_scr/shared/groups/valsson/Kriti-Runs/Crystal_Project/SOAP_PCA/SOAP-PABA/SOAP_all_cutoff/parsing_script_testing/try_parsing/PCA_transformer.py"

# Cutoff values to loop over
cutoffs=(7.0 7.5 8.0 8.5 9.0)

# Loop over cutoff values
for cutoff in "${cutoffs[@]}"
do
    # Create a specific directory for each cutoff value
    npz_dir="$base_dir/SOAP_cutoff_$cutoff/"
    save_dir="$npz_dir/PCA_comps"
    
    cd "$npz_dir" || { echo "Directory $npz_dir does not exist. Exiting."; exit 1; }
    mkdir -p "$save_dir" 

    # Create a temporary SLURM batch script file
    batch_script="$npz_dir/PCA_slurm_script_cutoff_${cutoff}.sh"

    # Write the SLURM batch script to the temporary file
    cat <<EOF > $batch_script
#!/bin/bash
#
#SBATCH --job-name=PCA_transform
#SBATCH -e slurm-%j.out
#SBATCH -o slurm-%j.out
#SBATCH --ntasks-per-node=1        ## Number of tasks per node
#SBATCH --cpus-per-task=1          ## Number of cpus used per task
#SBATCH --nodes=1                  ## Number of nodes to be used
#SBATCH -p short.36
#SBATCH --time=24:00:00
#

# Echo start time and set OMP_NUM_THREADS
echo "# Starting calculation: \$(date)"
export OMP_NUM_THREADS=\${SLURM_NTASKS_PER_NODE}
echo "OMP_NUM_THREADS=\${OMP_NUM_THREADS}"

script_dir="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Run the Python script with the current cutoff and save results in the respective folder
python $python_script --n_components 3 --npz_directory $npz_dir --save_directory $save_dir

# Echo end time
echo "# Ending calculation: \$(date)"
EOF

    # Submit the SLURM batch script
    
    soap_job_id=$(cat "$npz_dir/soap_job_id.txt")

    # Submit the PCA job with a dependency on the SOAP job
    sbatch --dependency=afterok:$soap_job_id $batch_script
    echo "PCA job for cutoff $cutoff submitted with dependency on SOAP job ID: $soap_job_id"


done

