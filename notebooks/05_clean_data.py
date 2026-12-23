
import pandas as pd
import os

print("=" * 60)
print("ZIPPTO - FINAL DATA CLEANING")
print("=" * 60)

# 1. Load original data
df = pd.read_csv("data/raw/orders.csv")
raw_count = len(df)

print("\n1. RAW DATA")
print("Raw rows:", raw_count)

# 2. Convert timestamps correctly
utc_mask = df["created_at"].str.endswith("Z")

utc_times = pd.to_datetime(
    df.loc[utc_mask, "created_at"],
    utc=True
).dt.tz_convert("Asia/Kolkata")

ist_times = pd.to_datetime(
    df.loc[~utc_mask, "created_at"]
).dt.tz_localize("Asia/Kolkata")

df["created_at_ist"] = pd.concat(
    [utc_times, ist_times]
).sort_index()

print("\n2. TIMESTAMPS")
print("UTC converted:", utc_mask.sum())
print("IST retained:", (~utc_mask).sum())

# 3. Standardise cities
city_mapping = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}

df["city_clean"] = (
    df["city"].str.strip().str.lower().map(city_mapping)
)

print("\n3. CITY STANDARDISATION")
print(df["city_clean"].value_counts())

# 4. Remove exact duplicate rows
before = len(df)
df = df.drop_duplicates().copy()
exact_removed = before - len(df)

print("\n4. EXACT DUPLICATES")
print("Removed:", exact_removed)

# 5. Remove remaining repeated order IDs
before = len(df)

df = df.drop_duplicates(
    subset="order_id",
    keep="first"
).copy()

id_removed = before - len(df)

print("\n5. DUPLICATE ORDER IDs")
print("Additional rows removed:", id_removed)

# 6. Remove test orders after deduplication
test_rows = df["is_test"].sum()

df = df[~df["is_test"]].copy()

print("\n6. TEST ORDERS")
print("Removed after deduplication:", test_rows)

# 7. Add analysis columns
df["hour_ist"] = df["created_at_ist"].dt.hour

df["is_night"] = df["hour_ist"].between(0, 3)

# Remove timezone only for calendar-week labelling.
df["week"] = (
    df["created_at_ist"]
    .dt.tz_localize(None)
    .dt.to_period("W")
    .astype(str)
)

# 8. Separate datasets
delivered = df[df["status"] == "DELIVERED"].copy()

refunds = df[df["status"] == "REFUNDED"].copy()

# 9. Save all cleaned records and separate analysis datasets
os.makedirs("outputs", exist_ok=True)

df.to_csv(
    "outputs/cleaned_all_orders.csv",
    index=False
)

delivered.to_csv(
    "outputs/cleaned_orders.csv",
    index=False
)

refunds.to_csv(
    "outputs/cleaned_refunds.csv",
    index=False
)

# 10. Final summary
print("\n7. FINAL SUMMARY")
print("Raw rows:", raw_count)
print("Exact duplicates removed:", exact_removed)
print("Additional duplicate IDs removed:", id_removed)
print("Test rows removed:", test_rows)
print("All cleaned records:", len(df))
print("Delivered orders:", len(delivered))
print("Refund records:", len(refunds))
print("Night delivered orders:", delivered["is_night"].sum())

print("\n8. OUTPUT FILES")
print("outputs/cleaned_all_orders.csv")
print("outputs/cleaned_orders.csv")
print("outputs/cleaned_refunds.csv")

print("\nCLEANING COMPLETED")
print("=" * 60)
