
import pandas as pd
import os

# Location of our original dataset
DATA_PATH = "data/raw"

# Dataset files
files = [
    "orders.csv",
    "customers.csv",
    "stores.csv",
    "riders.csv",
    "experiment_assignment.csv",
    "cost_rider_by_hour.csv"
]

print("=" * 60)
print("ZIPPTO NIGHT OWL - DATASET INSPECTION")
print("=" * 60)

for file in files:

    path = os.path.join(DATA_PATH, file)

    # Load CSV file
    df = pd.read_csv(path)

    print(f"\nFILE: {file}")
    print("-" * 40)

    # Number of rows and columns
    print("Shape:", df.shape)

    # Column names
    print("\nColumns:")
    print(df.columns.tolist())

    # Missing values
    print("\nMissing values:")
    print(df.isnull().sum())

    # First five records
    print("\nFirst 5 records:")
    print(df.head())

    print("\n" + "=" * 60)
