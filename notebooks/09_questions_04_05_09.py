
import pandas as pd

print("=" * 65)
print("ZIPPTO - BUSINESS QUESTIONS 4, 5 AND 9")
print("=" * 65)

launch_date = pd.Timestamp(
    "2026-09-28 00:00:00",
    tz="Asia/Kolkata"
)

# Load datasets
orders = pd.read_csv("outputs/cleaned_orders.csv")
refunds = pd.read_csv("outputs/cleaned_refunds.csv")

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"]
)

refunds["created_at_ist"] = pd.to_datetime(
    refunds["created_at_ist"]
)

# Filter delivered orders since launch
orders = orders[
    orders["created_at_ist"] >= launch_date
].copy()

# Identify night and day
orders["hour"] = orders["created_at_ist"].dt.hour

orders["period"] = orders["hour"].apply(
    lambda h: "Night" if 0 <= h < 4 else "Day"
)

# ==================================================
# QUESTION 4: AVERAGE ORDER VALUE
# ==================================================

print("\nQUESTION 4: AVERAGE ORDER VALUE")

aov = orders.groupby("period")["gmv"].mean()

print(aov.round(2))

# ==================================================
# QUESTION 5: ON-TIME DELIVERY
# ==================================================

print("\nQUESTION 5: ON-TIME DELIVERY")

orders["on_time"] = (
    orders["delivered_minutes"]
    <= orders["promised_minutes"]
)

on_time = (
    orders.groupby("period")["on_time"]
    .mean() * 100
)

print(on_time.round(2))


# ==================================================
# QUESTION 9: REFUND RATE
# ==================================================

print("\nQUESTION 9: REFUND RATE")

# Match each refund to its original order
refunds["original_order_id"] = (
    refunds["order_id"].str.replace(
        r"-R$", "", regex=True
    )
)

original_orders = orders[
    ["order_id", "created_at_ist"]
].rename(
    columns={
        "created_at_ist": "original_order_time"
    }
)

refunds = refunds.merge(
    original_orders,
    left_on="original_order_id",
    right_on="order_id",
    how="inner"
)

# Classify refunds using the original order timestamp
refunds["period"] = (
    refunds["original_order_time"].dt.hour.apply(
        lambda h: "Night" if 0 <= h < 4 else "Day"
    )
)

# Calculate refunded GMV
refund_amount = (
    refunds.groupby("period")["gmv"]
    .sum()
    .abs()
)

# Calculate delivered GMV
gross_gmv = orders.groupby("period")["gmv"].sum()

# Calculate refund rate
refund_rate = (
    refund_amount / gross_gmv * 100
)

print("\nRefunded GMV:")
print(refund_amount.round(2))

print("\nGross GMV:")
print(gross_gmv.round(2))

print("\nRefund rate (%):")
print(refund_rate.round(2))

print("\nANALYSIS COMPLETED")
print("=" * 65)
