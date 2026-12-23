
import pandas as pd

print("=" * 65)
print("ZIPPTO - NIGHT CUSTOMER REPEAT RATE")
print("=" * 65)

# Load cleaned delivered orders
df = pd.read_csv("outputs/cleaned_orders.csv")

df["created_at_ist"] = pd.to_datetime(
    df["created_at_ist"]
)

# Launch date
launch_date = pd.Timestamp(
    "2026-09-28 00:00:00",
    tz="Asia/Kolkata"
)

# Filter since launch
df = df[
    df["created_at_ist"] >= launch_date
].copy()

# Identify night orders
df["hour"] = df["created_at_ist"].dt.hour

night_orders = df[
    df["hour"].between(0, 3)
].copy()

# Count night orders per customer
customer_orders = (
    night_orders.groupby("customer_id")
    .size()
)

# Total customers with night orders
total_night_customers = len(customer_orders)

# Customers with 2 or more night orders
repeat_customers = (
    customer_orders >= 2
).sum()

# Repeat rate
repeat_rate = (
    repeat_customers / total_night_customers * 100
)

print("\nQUESTION 8: NIGHT REPEAT RATE")

print("Customers with night orders:",
      total_night_customers)

print("Customers with 2+ night orders:",
      repeat_customers)

print("Night repeat rate:",
      round(repeat_rate, 2), "%")

print("\nNIGHT ORDER FREQUENCY")
print(customer_orders.value_counts().sort_index())

print("\nANALYSIS COMPLETED")
print("=" * 65)
