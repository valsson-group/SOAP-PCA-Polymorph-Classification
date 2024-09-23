#!/bin/bash

# Base directory for SOAP vectors storage
base_dir="/storage/nas_scr/shared/groups/valsson/Kriti-Runs/Crystal_Project/SOAP_PCA/SOAP-PABA/SOAP_all_cutoff/parsing_script_testing" #folder to save the vectors
frames_dir="../../../frames_PABA/frames_testing/"
# Python script to run (replace with your actual script name)
python_script="/storage/nas_scr/shared/groups/valsson/Kriti-Runs/Crystal_Project/SOAP_PCA/SOAP-PABA/SOAP_all_cutoff/parsing_script_testing/try_parsing/SOAP_generation_added_parser.py"

# Cutoff values to loop over
cutoffs=(7.0 7.5 8.0 8.5 9.0)

# Loop over cutoff values
for cutoff in "${cutoffs[@]}"
do
    # Create a specific directory for each cutoff value
    cutoff_dir="$base_dir/SOAP_cutoff_$cutoff"
    mkdir -p "$cutoff_dir"

    # Create a temporary SLURM batch script file
    batch_script="$cutoff_dir/SOAP_slurm_script_cutoff_${cutoff}.sh"

    # Write the SLURM batch script to the temporary file
    cat <<EOF > $batch_script
#!/bin/bash
#
#SBATCH --job-name=dscribe_SOAP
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


# Run the Python script with the current cutoff and save results in the respective folder
~/miniforge3/envs/DScribe/bin/python $python_script --r_cut $cutoff --save_directory $cutoff_dir --frames_directory $frames_dir

# Echo end time
echo "# Ending calculation: \$(date)"
EOF

    # Submit the SLURM batch script
    soap_job_id=$(sbatch $batch_script | awk '{print $4}')
    echo "SOAP job for cutoff $cutoff submitted with Job ID: $soap_job_id"

    # Save the job ID for use in PCA submission
    echo "$soap_job_id" > "$cutoff_dir/soap_job_id.txt"
done
