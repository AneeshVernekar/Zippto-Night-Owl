
import pandas as pd

df = pd.read_csv("data/raw/orders.csv")

print("=" * 60)
print("TIMESTAMP INVESTIGATION")
print("=" * 60)

# Identify UTC timestamps
utc_mask = df["created_at"].str.endswith("Z")

print("\n1. TIMESTAMP COUNTS")
print("UTC rows:", utc_mask.sum())
print("IST rows:", (~utc_mask).sum())

# Convert UTC timestamps to IST
utc_times = pd.to_datetime(
    df.loc[utc_mask, "created_at"],
    utc=True
).dt.tz_convert("Asia/Kolkata")

# Parse IST timestamps directly
ist_times = pd.to_datetime(
    df.loc[~utc_mask, "created_at"]
).dt.tz_localize("Asia/Kolkata")

# Create an empty timezone-aware column
df["created_at_ist"] = pd.Series(
    pd.NaT, index=df.index,
    dtype="datetime64[ns, Asia/Kolkata]"
)

# Assign converted timestamps
df.loc[utc_mask, "created_at_ist"] = utc_times
df.loc[~utc_mask, "created_at_ist"] = ist_times

print("\n2. CONVERTED TIMESTAMP EXAMPLES")

print(
    df[["created_at", "created_at_ist"]]
    .head(10).to_string(index=False)
)

# Extract hour in IST
df["hour_ist"] = df["created_at_ist"].dt.hour

print("\n3. ORDER HOUR DISTRIBUTION")

print(df["hour_ist"].value_counts().sort_index())

print("\n4. NIGHT VS DAY")

night_count = df["hour_ist"].between(0, 3).sum()
day_count = len(df) - night_count

print("Night orders:", night_count)
print("Day orders:", day_count)

print("\nTIMESTAMP INVESTIGATION COMPLETED")
print("=" * 60)
