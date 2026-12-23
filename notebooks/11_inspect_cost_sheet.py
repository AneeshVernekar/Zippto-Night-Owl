
import json

print("=" * 60)
print("ZIPPTO - COMPLETE COST SHEET")
print("=" * 60)

with open("data/raw/cost_sheet.json", "r") as file:
    costs = json.load(file)

print("\nCOMPLETE COST DATA:\n")

print(json.dumps(costs, indent=4))

print("\nCOST DATA TYPE:", type(costs))

print("\nINSPECTION COMPLETED")
print("=" * 60)
