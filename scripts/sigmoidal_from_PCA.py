import os
import pandas as pd
import numpy as np
import math

# Directory containing the CSV files
directory = "PCA_components"

# Function to calculate s_value and molecule count
def calculate_sigmoid(PC2_values,c=20,threshold_value_pc=25):
    total_fn_per_frame=0
    for j in range (0,len(PC2_values)):
        deviation=PC2_values[j]-threshold_value_pc
        function=1-(1/(1+np.exp(-c*(deviation))))
        total_fn_per_frame+=function

    return (total_fn_per_frame/len(PC2_values))

def calculate_less_than(PC2_values, p=500, q=1000, threshold_value_pc=-25):
    s = 0
    for j in range(len(PC2_values)):
        ratio = PC2_values[j] / threshold_value_pc

        # Handle extreme values to prevent overflow
        if abs(ratio) > 1e2:  # Avoid extreme exponentiation
            continue

        try:
            # Ensure ratio is positive before exponentiation
            if ratio > 0:
                numerator = 1 - math.pow(ratio, p)
                denominator = 1 - math.pow(ratio, q)
            else:
                # If ratio is negative, take absolute value and adjust sign if needed
                numerator = 1 - math.pow(abs(ratio), p)
                denominator = 1 - math.pow(abs(ratio), q)

            # Avoid division by near-zero values
            if abs(denominator) < 1e-10:
                continue

            s += numerator / denominator

        except OverflowError:
            continue  # Skip problematic calculations

    return round(s)


def calculate_more_than(PC2_values, p=500, q=1000, threshold_value_pc=-25):
    s = 0
    for j in range(len(PC2_values)):
        ratio = PC2_values[j] / threshold_value_pc

        # Handle extreme values to prevent overflow
        if abs(ratio) > 1e2:  # Avoid extreme exponentiation
            continue

        try:
            # Ensure ratio is positive before exponentiation
            if ratio > 0:
                numerator = 1 - math.pow(ratio, p)
                denominator = 1 - math.pow(ratio, q)
            else:
                # If ratio is negative, take absolute value and adjust sign if needed
                numerator = 1 - math.pow(abs(ratio), p)
                denominator = 1 - math.pow(abs(ratio), q)

            # Avoid division by near-zero values
            if abs(denominator) < 1e-10:
                continue

            s += 1-(numerator / denominator)

        except OverflowError:
            continue  # Skip problematic calculations

    return round(s)

# List to store time, summed s_value, and molecule count per frame
fn_value_data = []

# Loop through each file in the directory
for filename in os.listdir(directory):
    if filename.endswith("_pca_components.csv"):
        try:
            # Extract time from filename
            time = int(filename.split("_pca_components.csv")[0])

            # Load the CSV file
            file_path = os.path.join(directory, filename)
            df = pd.read_csv(file_path)

            csv_list = df['PC1'].astype(float).tolist()

            sigmoid_value =calculate_sigmoid(csv_list)
            lessthan_value=calculate_less_than(csv_list)
            morethan_value=calculate_more_than(csv_list)

            # Store time, summed s_value, and molecule count for the frame
            fn_value_data.append([time, sigmoid_value,lessthan_value,morethan_value])
        except Exception as e:
            print(f"Error processing file {filename}: {e}")

# Create a DataFrame for the collected data
s_value_df = pd.DataFrame(fn_value_data, columns=["Time", "Sigmoid_Value","LessThan_Function","MoreThan_Function"])

# Sort the DataFrame by time
s_value_df.sort_values(by="Time", inplace=True)

# Save the result to a new CSV file
output_file = "summed_fn_value_per_frame_with_counti_PC1.csv"
s_value_df.to_csv(output_file, index=False)

print(f"Summed fn values vs. time saved to '{output_file}'")



