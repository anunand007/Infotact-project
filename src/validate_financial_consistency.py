from pathlib import Path

import numpy as np
import pandas as pd

# Load cleaned dataset
project_folder = Path(__file__).resolve().parent.parent

file_path = (
	project_folder
	/ "data"
	/ "processed"
	/ "focus_cleaned_intermediate.csv"
)

df = pd.read_csv(file_path)

print("FINANCIAL DATA CONSISTENCY VALIDATION")
print("-------------------------------------")

print("Dataset shape:", df.shape)

financial_columns = [
	"BilledCost",
	"EffectiveCost",
	"ContractedCost",
	"ListCost",
	"ContractedUnitPrice",
	"ListUnitPrice",
]

print("\nFinancial column data types:")
print(df[financial_columns].dtypes)

print("\nMissing financial values:")
print(df[financial_columns].isna().sum())

print("\nInfinite financial values:")
print(np.isinf(df[financial_columns]).sum())

# Billing currency validation

print("\nBILLING CURRENCY VALIDATION")
print("---------------------------")

print("Currency distribution:")
print(df["BillingCurrency"].value_counts(dropna=False))

unique_currencies = df["BillingCurrency"].nunique()

missing_currencies = df["BillingCurrency"].isna().sum()

print("\nUnique currencies:", unique_currencies)
print("Missing currency values:", missing_currencies)

if (
    unique_currencies == 1
    and missing_currencies == 0
    and df["BillingCurrency"].eq("USD").all()
):
    print("\nPASS: All billing records use USD.")
else:
    raise ValueError("Billing currency requires further review.")

# Financial cost comparison

print("\nFINANCIAL COST COMPARISON")
print("-------------------------")

cost_columns = [
    "BilledCost",
    "EffectiveCost",
    "ContractedCost",
    "ListCost"
]

cost_summary = pd.DataFrame({
    "Total_USD": df[cost_columns].sum(),
    "Mean_USD": df[cost_columns].mean(),
    "Minimum": df[cost_columns].min(),
    "Maximum": df[cost_columns].max(),
    "Negative_Count": (df[cost_columns] < 0).sum(),
    "Zero_Count": (df[cost_columns] == 0).sum(),
    "Positive_Count": (df[cost_columns] > 0).sum(),
    "Missing_Count": df[cost_columns].isna().sum()
})

print(cost_summary.to_string())

# Compare billed and effective costs

cost_difference = df["BilledCost"] - df["EffectiveCost"]

print("\nBilledCost vs EffectiveCost:")

print("Matching records:",
      np.isclose(cost_difference, 0, atol=1e-9).sum())

print("Different records:",
      (~np.isclose(cost_difference, 0, atol=1e-9)).sum())

print("Total difference (USD):",
      cost_difference.sum())

# Raw vs cleaned financial reconciliation

print("\nRAW VS CLEANED FINANCIAL RECONCILIATION")
print("---------------------------------------")

raw_path = (
    project_folder
    / "data"
    / "focus_sample_10000.csv"
)

raw_df = pd.read_csv(raw_path)

print("Raw dataset shape:", raw_df.shape)
print("Cleaned dataset shape:", df.shape)

if len(raw_df) != len(df):
    raise ValueError("Dataset row counts do not match.")

results = []

for column in financial_columns:

    raw_values = raw_df[column].to_numpy()
    cleaned_values = df[column].to_numpy()

    matches = np.isclose(
        raw_values,
        cleaned_values,
        rtol=0,
        atol=1e-9,
        equal_nan=True
    )

    results.append({
        "Column": column,
        "Raw_Missing": raw_df[column].isna().sum(),
        "Cleaned_Missing": df[column].isna().sum(),
        "Matching_Rows": matches.sum(),
        "Mismatched_Rows": (~matches).sum()
    })

reconciliation = pd.DataFrame(results)

print("\nReconciliation results:")
print(reconciliation.to_string(index=False))

total_mismatches = reconciliation["Mismatched_Rows"].sum()

print("\nTotal mismatches:", total_mismatches)

if total_mismatches == 0:
    print("PASS: Original financial values preserved.")
else:
    print("WARNING: Financial differences require investigation.")