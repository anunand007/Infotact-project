from pathlib import Path
import pandas as pd

# Load cleaned dataset
project_folder = Path(__file__).resolve().parent.parent

file_path = (
	project_folder / "data" / "processed"
	/ "focus_cleaned_intermediate.csv"
)

df = pd.read_csv(file_path)

# Expected results from EDA
expected_counts = {
	"Negative": 193,
	"Zero": 3189,
	"Positive": 6618,
	"Total": 10000,
}

# Calculate actual results
actual_counts = {
	"Negative": (df["BilledCost"] < 0).sum(),
	"Zero": (df["BilledCost"] == 0).sum(),
	"Positive": (df["BilledCost"] > 0).sum(),
	"Total": len(df),
}

# Compare preprocessing and EDA results
print("\nPOST-EDA CONSISTENCY VALIDATION")
print("--------------------------------")

for category, expected in expected_counts.items():
	actual = actual_counts[category]
	status = "PASS" if actual == expected else "FAIL"

	print(f"{category}: Expected={expected}, "
		  f"Actual={actual}, Status={status}")

# Check missing billing costs
missing_cost = df["BilledCost"].isna().sum()

print("\nMissing BilledCost values:", missing_cost)

# Final validation
if actual_counts == expected_counts and missing_cost == 0:
	print("\nValidation PASSED: Billing counts match EDA.")
else:
	raise ValueError("Validation FAILED: Review discrepancies.")
