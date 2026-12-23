
import pandas as pd

# Load cleaned delivered orders
df = pd.read_csv("outputs/cleaned_orders.csv")

# Convert timestamp column
df["created_at_ist"] = pd.to_datetime(
    df["created_at_ist"]
)

# Question 1
print("=" * 60)
print("ZIPPTO - BUSINESS ANALYSIS")
print("=" * 60)

print("\nQUESTION 1: TOTAL DELIVERED ORDERS")

print(
    "Delivered orders after cleaning:",
    len(df)
)

# Check date range
print("\nDATE RANGE")

print("First order:", df["created_at_ist"].min())
print("Last order:", df["created_at_ist"].max())

# Check city counts
print("\nDELIVERED ORDERS BY CITY")

print(df["city_clean"].value_counts())

# Check night and day orders
df["hour"] = df["created_at_ist"].dt.hour

df["period"] = df["hour"].apply(
    lambda x: "Night" if 0 <= x < 4 else "Day"
)

print("\nNIGHT VS DAY ORDERS")

print(df["period"].value_counts())

print("\nANALYSIS COMPLETED")
print("=" * 60)
