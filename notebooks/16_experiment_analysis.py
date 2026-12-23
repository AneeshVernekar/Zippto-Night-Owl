
import pandas as pd
import numpy as np
from scipy import stats

print("=" * 70)
print("ZIPPTO - FREE DELIVERY EXPERIMENT ANALYSIS")
print("=" * 70)

# 1. Load data
assignment = pd.read_csv(
    "data/raw/experiment_assignment.csv"
)

orders = pd.read_csv(
    "outputs/cleaned_orders.csv"
)

# 2. Convert timestamps
orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"]
)

launch_date = pd.Timestamp(
    "2026-09-28 00:00:00",
    tz="Asia/Kolkata"
)

# 3. Filter delivered orders since experiment launch
orders = orders[
    (orders["created_at_ist"] >= launch_date)
].copy()

# 4. Identify night orders
orders["hour"] = orders["created_at_ist"].dt.hour

night_orders = orders[
    orders["hour"].between(0, 3)
].copy()

# 5. Attach experiment group
night_orders = night_orders.merge(
    assignment,
    on="customer_id",
    how="inner"
)

# 6. Create customer-level dataset
customer_metrics = (
    night_orders.groupby("customer_id")
    .agg(
        night_orders=("order_id", "nunique"),
        total_gmv=("gmv", "sum"),
        avg_aov=("gmv", "mean")
    )
)

# Include customers with zero night orders
experiment = assignment.merge(
    customer_metrics,
    on="customer_id",
    how="left"
)

experiment["night_orders"] = (
    experiment["night_orders"].fillna(0)
)

experiment["total_gmv"] = (
    experiment["total_gmv"].fillna(0)
)

# 7. Calculate group metrics
results = []

for group in ["free_delivery", "control"]:

    data = experiment[
        experiment["experiment_group"] == group
    ]

    total_users = len(data)

    converted_users = (
        data["night_orders"] > 0
    ).sum()

    conversion = (
        converted_users / total_users * 100
    )

    frequency = (
        data["night_orders"].mean()
    )

    aov = (
        night_orders[
            night_orders["customer_id"].isin(data["customer_id"])
        ]["gmv"].mean()
    )

    results.append({
        "Group": group,
        "Assigned users": total_users,
        "Converted users": converted_users,
        "Conversion %": conversion,
        "Night orders per assigned user": frequency,
        "Night AOV": aov
    })

result_df = pd.DataFrame(results)

print("\n1. EXPERIMENT PERFORMANCE")
print(result_df.round(2).to_string(index=False))

# 8. Conversion difference and confidence interval
free = experiment[
    experiment["experiment_group"] == "free_delivery"
]

control = experiment[
    experiment["experiment_group"] == "control"
]

free_converted = (free["night_orders"] > 0).sum()
control_converted = (control["night_orders"] > 0).sum()

p1 = free_converted / len(free)
p2 = control_converted / len(control)

difference = p1 - p2

se = np.sqrt(
    p1 * (1 - p1) / len(free)
    + p2 * (1 - p2) / len(control)
)

ci_low = difference - 1.96 * se
ci_high = difference + 1.96 * se

pooled = (
    free_converted + control_converted
) / (
    len(free) + len(control)
)

z = difference / np.sqrt(
    pooled * (1 - pooled)
    * (1 / len(free) + 1 / len(control))
)

p_value = 2 * stats.norm.sf(abs(z))

print("\n2. CONVERSION EXPERIMENT EFFECT")

print("Absolute difference:",
      round(difference * 100, 2), "percentage points")

print("95% confidence interval:",
      round(ci_low * 100, 2), "to",
      round(ci_high * 100, 2), "percentage points")

print("P-value:", round(p_value, 5))

# 9. Night order frequency significance
frequency_test = stats.ttest_ind(
    free["night_orders"],
    control["night_orders"],
    equal_var=False
)

print("\n3. NIGHT ORDER FREQUENCY TEST")

print("P-value:",
      round(frequency_test.pvalue, 5))

# 10. Weekly novelty analysis
night_orders["week"] = (
    night_orders["created_at_ist"]
    .dt.strftime("%Y-%U")
)

weekly = (
    night_orders.groupby(
        ["week", "experiment_group"]
    )
    .agg(
        night_orders=("order_id", "nunique"),
        active_customers=("customer_id", "nunique")
    )
    .reset_index()
)

print("\n4. WEEKLY NIGHT ORDER ACTIVITY")
print(weekly.to_string(index=False))

print("\nEXPERIMENT ANALYSIS COMPLETED")
print("=" * 70)
