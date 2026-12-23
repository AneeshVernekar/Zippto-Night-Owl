
import pandas as pd
import os

print("=" * 60)
print("ZIPPTO - COST DATA INSPECTION")
print("=" * 60)

files = os.listdir("data/raw")

for file in files:
    if "cost" in file.lower():
        path = os.path.join("data/raw", file)

        print("\nFILE:", file)

        df = pd.read_csv(path)

        print("Shape:", df.shape)
        print("Columns:", list(df.columns))

        print("\nFirst 10 rows:")
        print(df.head(10).to_string(index=False))

        print("\nMissing values:")
        print(df.isnull().sum())

print("\nCOST INSPECTION COMPLETED")
print("=" * 60)
