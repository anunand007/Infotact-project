from pathlib import Path

import pandas as pd

# Get the project folder
project_folder = Path(__file__).resolve().parent.parent

# Dataset location
file_path = project_folder / "data" / "focus_sample_10000.csv"

# Load the dataset
df = pd.read_csv(file_path)

# Display basic information
print("DATASET LOADED SUCCESSFULLY")

print("\nFirst 5 rows:")
print(df.head())
print("\nDataset shape:")
print(df.shape)

print("\nColumn names:")
print(df.columns.tolist())

print("\nDataset information:")
df.info()
