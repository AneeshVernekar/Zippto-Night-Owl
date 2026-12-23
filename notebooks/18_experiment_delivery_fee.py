
import pandas as pd

print("=" * 65)
print("ZIPPTO - EXPERIMENT DELIVERY FEE INVESTIGATION")
print("=" * 65)

assignment = pd.read_csv(
    "data/raw/experiment_assignment.csv"
)

orders = pd.read_csv(
    "outputs/cleaned_orders.csv"
)

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"]
)

launch = pd.Timestamp(
    "2026-09-28",
    tz="Asia/Kolkata"
)

orders = orders[
    orders["created_at_ist"] >= launch
].copy()

orders["hour"] = orders["created_at_ist"].dt.hour

night = orders[
    orders["hour"].between(0, 3)
].copy()

night = night.merge(
    assignment,
    on="customer_id",
    how="inner"
)

print("\n1. DELIVERY FEE BY EXPERIMENT GROUP")

print(
    night.groupby("experiment_group")[
        "delivery_fee"
    ].agg(["count", "mean", "sum", "min", "max"])
)

print("\n2. ZERO DELIVERY FEE ORDERS")

print(
    night.assign(
        zero_fee=night["delivery_fee"] == 0
    ).groupby("experiment_group")["zero_fee"]
    .agg(["sum", "mean"])
)

print("\n3. DELIVERY FEE DISTRIBUTION")

print(
    night.groupby(
        ["experiment_group", "delivery_fee"]
    ).size().to_string()
)

print("\nINVESTIGATION COMPLETED")
print("=" * 65)
