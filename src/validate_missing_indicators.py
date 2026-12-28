from pathlib import Path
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

print("MISSING VALUE INDICATOR VALIDATION")
print("----------------------------------")

print("Dataset shape:", df.shape)

# Identify missing value indicator columns
indicator_columns = [
	col for col in df.columns
	if col.endswith("_was_missing")
]

print("\nTotal indicator columns:", len(indicator_columns))

for col in indicator_columns:
	print(col)

print("\nIndicator data types:")
print(df[indicator_columns].dtypes)

# Validate binary indicator values

print("\nINDICATOR VALUE VALIDATION")
print("--------------------------")

all_valid = True

for col in indicator_columns:

    unique_values = sorted(df[col].dropna().unique())

    invalid_count = (~df[col].isin([0, 1])).sum()

    missing_count = df[col].isna().sum()

    print(f"\nColumn: {col}")
    print("Unique values:", unique_values)
    print("Invalid values:", invalid_count)
    print("Missing indicator values:", missing_count)

    if invalid_count > 0 or missing_count > 0:
        all_valid = False

if all_valid:
    print("\nPASS: All indicators contain valid binary values.")
else:
    raise ValueError("Invalid missing-value indicators detected.")

# Row-level missing-value consistency

print("\nROW-LEVEL CONSISTENCY VALIDATION")
print("--------------------------------")

total_mismatches = 0

for col in indicator_columns:

    original_col = col.removesuffix("_was_missing")

    expected_indicator = df[original_col].isna().astype(int)

    actual_indicator = df[col]

    mismatches = (expected_indicator != actual_indicator).sum()

    total_mismatches += mismatches

    print(f"\nOriginal column: {original_col}")
    print("Actual missing values:", df[original_col].isna().sum())
    print("Flagged missing values:", actual_indicator.sum())
    print("Mismatched rows:", mismatches)

print("\nTotal mismatches:", total_mismatches)

if total_mismatches == 0:
    print("\nPASS: All indicators match actual missing values.")
else:
    raise ValueError("Missing indicator consistency check failed.")

# Final missing-count reconciliation

print("\nMISSING COUNT RECONCILIATION")
print("----------------------------")

original_columns = [
    col.removesuffix("_was_missing")
    for col in indicator_columns
]

total_actual = df[original_columns].isna().sum().sum()

total_flagged = df[indicator_columns].sum().sum()

affected_records = (
    df[indicator_columns].sum(axis=1) > 0
).sum()

unaffected_records = len(df) - affected_records

print("Total actual missing values:", total_actual)
print("Total flagged missing values:", total_flagged)
print("Records with missing values:", affected_records)
print("Records without missing values:", unaffected_records)

print("Affected records percentage:",
      round(affected_records / len(df) * 100, 2))

if total_actual == total_flagged:
    print("\nPASS: Missing count reconciliation successful.")
else:
    raise ValueError("Missing count reconciliation failed.")