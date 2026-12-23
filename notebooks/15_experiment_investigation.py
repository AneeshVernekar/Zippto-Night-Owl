
import pandas as pd

print("=" * 65)
print("ZIPPTO - EXPERIMENT DATA INVESTIGATION")
print("=" * 65)

# Load datasets
assignment = pd.read_csv(
    "data/raw/experiment_assignment.csv"
)

customers = pd.read_csv(
    "data/raw/customers.csv"
)

orders = pd.read_csv(
    "outputs/cleaned_all_orders.csv"
)

print("\n1. EXPERIMENT ASSIGNMENT")

print("Total assigned customers:", len(assignment))

print("\nGroup counts:")
print(assignment["experiment_group"].value_counts())

print("\nGroup percentages:")
print(
    assignment["experiment_group"]
    .value_counts(normalize=True)
    .mul(100)
    .round(2)
)

print("\n2. ASSIGNMENT DUPLICATES")

print(
    "Duplicate customer assignments:",
    assignment["customer_id"].duplicated().sum()
)

print("\n3. ASSIGNMENT DATES")

print(assignment["assigned_at"].value_counts())

print("\n4. CUSTOMER COVERAGE")

print("Unique assigned customers:",
      assignment["customer_id"].nunique())

print("Unique customer records:",
      customers["customer_id"].nunique())

print("\n5. ORDER STATUS")

print(orders["status"].value_counts())

print("\n6. ORDER DATE RANGE")

print("First order:", orders["created_at_ist"].min())
print("Last order:", orders["created_at_ist"].max())

print("\n7. EXPERIMENT GROUPS")

print(
    orders.merge(
        assignment,
        on="customer_id",
        how="left"
    )["experiment_group"].value_counts(dropna=False)
)

print("\nINVESTIGATION COMPLETED")
print("=" * 65)
