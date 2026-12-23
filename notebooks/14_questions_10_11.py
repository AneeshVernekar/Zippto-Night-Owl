
import pandas as pd

print("=" * 65)
print("ZIPPTO - DATA QUALITY QUESTIONS 10 AND 11")
print("=" * 65)

# Load raw data
df = pd.read_csv("data/raw/orders.csv")

# QUESTION 10
print("\nQUESTION 10: DUPLICATE ORDER ROWS REMOVED")

exact_duplicates = df.duplicated().sum()

repeated_ids = df.duplicated(
    subset="order_id",
    keep="first"
).sum()

print("Exact duplicate rows:", exact_duplicates)
print("Additional repeated ID rows:", 
      repeated_ids - exact_duplicates)

print("Total duplicate rows removed:",
      exact_duplicates + repeated_ids - exact_duplicates)

# QUESTION 11
print("\nQUESTION 11: RAW UTC TIMESTAMPS")

utc_count = df["created_at"].str.endswith("Z").sum()

ist_count = len(df) - utc_count

print("UTC timestamp rows:", utc_count)
print("IST timestamp rows:", ist_count)

print("\nANALYSIS COMPLETED")
print("=" * 65)
