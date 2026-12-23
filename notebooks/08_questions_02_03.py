
import pandas as pd

print("=" * 65)
print("ZIPPTO - BUSINESS QUESTIONS 2 AND 3")
print("=" * 65)

# Launch date
launch_date = pd.Timestamp("2026-09-28 00:00:00", tz="Asia/Kolkata")

# Load cleaned datasets
all_orders = pd.read_csv("outputs/cleaned_all_orders.csv")
delivered = pd.read_csv("outputs/cleaned_orders.csv")

# Parse timestamps
all_orders["created_at_ist"] = pd.to_datetime(
    all_orders["created_at_ist"]
)

delivered["created_at_ist"] = pd.to_datetime(
    delivered["created_at_ist"]
)

# ==================================================
# QUESTION 2: NET GMV BY CITY
# ==================================================

print("\nQUESTION 2: NET GMV BY CITY SINCE LAUNCH")

# Include delivered and refunded records
gmv_data = all_orders[
    all_orders["status"].isin(["DELIVERED", "REFUNDED"])
].copy()

# Filter since launch
gmv_data = gmv_data[
    gmv_data["created_at_ist"] >= launch_date
]

# Calculate net GMV by city
net_gmv = (
    gmv_data.groupby("city_clean")["gmv"]
    .sum()
    .sort_values(ascending=False)
)

print("\nNET GMV RANKING")
print(net_gmv.round(2))

# ==================================================
# QUESTION 3: NIGHT ORDER SHARE
# ==================================================

print("\nQUESTION 3: NIGHT ORDER SHARE SINCE LAUNCH")

# Filter delivered orders since launch
launch_orders = delivered[
    delivered["created_at_ist"] >= launch_date
].copy()

# Identify night orders
launch_orders["hour"] = (
    launch_orders["created_at_ist"].dt.hour
)

launch_orders["is_night"] = (
    launch_orders["hour"].between(0, 3)
)

total_orders = len(launch_orders)

night_orders = launch_orders["is_night"].sum()

day_orders = total_orders - night_orders

night_percentage = (
    night_orders / total_orders * 100
)

print("Total delivered orders:", total_orders)
print("Night orders:", night_orders)
print("Day orders:", day_orders)
print("Night order share:", round(night_percentage, 2), "%")

print("\nANALYSIS COMPLETED")
print("=" * 65)
