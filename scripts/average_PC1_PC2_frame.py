import os
import pandas as pd

# Directory containing the CSV files
directory = "PCA_components"

# List to store time, average PC1, and average PC2 values
average_pc_data = []

# Loop through each file in the directory
for filename in os.listdir(directory):
    if filename.endswith("_pca_components.csv"):
        # Extract time from filename (e.g., '9996' from '9996_pca_components.csv')
        time = int(filename.split("_pca_components.csv")[0])

        # Load the CSV file
        file_path = os.path.join(directory, filename)
        df = pd.read_csv(file_path)

        # Calculate the average of PC1 and PC2 (assuming PC1 is in the first column and PC2 in the second column)
        average_pc1 = df.iloc[:, 1].mean()
        average_pc2 = df.iloc[:, 2].mean()

        # Store the time, average PC1, and average PC2 values
        average_pc_data.append([time, average_pc1, average_pc2])

# Create a DataFrame for the collected data
average_pc_df = pd.DataFrame(average_pc_data, columns=["Time", "Average_PC1", "Average_PC2"])

# Sort the DataFrame by time
average_pc_df.sort_values(by="Time", inplace=True)

# Save the result to a new CSV file
output_file = "average_pc_per_frame.csv"
average_pc_df.to_csv(output_file, index=False)

print(f"Average PC1 and PC2 values saved to '{output_file}'")


