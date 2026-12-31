from pathlib import Path
import pandas as pd
import csv

# Load cleaned dataset
project_folder = Path(__file__).resolve().parent.parent

file_path = (
	project_folder
	/ "data"
	/ "processed"
	/ "focus_cleaned_intermediate.csv"
)

df = pd.read_csv(file_path)

print("DATASET SCHEMA VALIDATION")
print("-------------------------")

# Validate dataset dimensions
expected_rows = 10000
expected_columns = 49

print("\nDataset shape:", df.shape)
print("Expected rows:", expected_rows)
print("Actual rows:", len(df))
print("Expected columns:", expected_columns)
print("Actual columns:", len(df.columns))

if df.shape == (expected_rows, expected_columns):
	print("PASS: Dataset dimensions are correct.")
else:
	raise ValueError("Unexpected dataset dimensions.")

# Check original CSV header for duplicate column names
with file_path.open(
	"r", encoding="utf-8-sig", newline=""
) as file:
	headers = next(csv.reader(file))

duplicate_columns = pd.Index(headers).duplicated().sum()

print("\nDuplicate column names:", duplicate_columns)

if duplicate_columns == 0:
	print("PASS: No duplicate column names.")
else:
	raise ValueError("Duplicate column names detected.")

# Display all column names
print("\nDataset columns:")

for number, column in enumerate(df.columns, start=1):
	print(f"{number}. {column}")

# Required column validation

print("\nREQUIRED COLUMN VALIDATION")
print("--------------------------")

required_columns = [
    "Id",
    "ProviderName",
    "ServiceName",
    "ServiceCategory",
    "ResourceId",
    "BillingCurrency",
    "BilledCost",
    "EffectiveCost",
    "ContractedCost",
    "ListCost",
    "ChargeCategory",
    "PricingCategory",
    "ConsumedQuantity",
    "PricingQuantity",
    "BillingPeriodStart",
    "BillingPeriodEnd",
    "ChargePeriodStart",
    "ChargePeriodEnd"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

print("Required columns:", len(required_columns))

print("Available required columns:",
      len(required_columns) - len(missing_columns))

print("Missing required columns:", missing_columns)

if not missing_columns:
    print("PASS: All required columns are available.")
else:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

# Verify removal of ChargeClass

if "ChargeClass" not in df.columns:
    print("PASS: ChargeClass column correctly excluded.")
else:
    raise ValueError("Unexpected ChargeClass column.")

# Numerical data type validation

print("\nNUMERICAL DATA TYPE VALIDATION")
print("------------------------------")

numeric_columns = [
    "BilledCost",
    "EffectiveCost",
    "ContractedCost",
    "ListCost",
    "ContractedUnitPrice",
    "ListUnitPrice",
    "ConsumedQuantity",
    "PricingQuantity"
]

invalid_numeric_columns = []

for column in numeric_columns:

    is_numeric = pd.api.types.is_numeric_dtype(df[column])

    print(f"{column}: {df[column].dtype} "
          f"- {'PASS' if is_numeric else 'FAIL'}")

    if not is_numeric:
        invalid_numeric_columns.append(column)

print("\nExpected numerical columns:", len(numeric_columns))

print("Valid numerical columns:",
      len(numeric_columns) - len(invalid_numeric_columns))

print("Invalid numerical columns:", invalid_numeric_columns)

if not invalid_numeric_columns:
    print("PASS: All selected numerical data types are valid.")
else:
    raise ValueError("Invalid numerical data types detected.")

# Date column validation

print("\nDATE COLUMN VALIDATION")
print("----------------------")

date_columns = [
    "BillingPeriodStart",
    "BillingPeriodEnd",
    "ChargePeriodStart",
    "ChargePeriodEnd"
]

invalid_date_columns = []

for column in date_columns:

    converted_dates = pd.to_datetime(
        df[column],
        errors="coerce"
    )

    missing_dates = df[column].isna().sum()

    invalid_dates = (
        df[column].notna() & converted_dates.isna()
    ).sum()

    print(f"\nColumn: {column}")
    print("Converted data type:", converted_dates.dtype)
    print("Missing dates:", missing_dates)
    print("Invalid dates:", invalid_dates)

    if missing_dates == 0 and invalid_dates == 0:
        print("Status: PASS")
    else:
        print("Status: FAIL")
        invalid_date_columns.append(column)

print("\nExpected date columns:", len(date_columns))

print("Valid date columns:",
      len(date_columns) - len(invalid_date_columns))

print("Invalid date columns:", invalid_date_columns)

if not invalid_date_columns:
    print("PASS: All date columns are valid.")
else:
    raise ValueError("Date column validation failed.")

# Missing indicator schema validation

print("\nMISSING INDICATOR SCHEMA VALIDATION")
print("-----------------------------------")

indicator_columns = [
    "ConsumedQuantity_was_missing",
    "ContractedCost_was_missing",
    "ContractedUnitPrice_was_missing",
    "ListCost_was_missing",
    "ListUnitPrice_was_missing",
    "PricingQuantity_was_missing"
]

invalid_indicators = []

for column in indicator_columns:

    if column not in df.columns:
        print(f"{column}: MISSING")
        invalid_indicators.append(column)
        continue

    is_integer = pd.api.types.is_integer_dtype(df[column])
    is_binary = df[column].isin([0, 1]).all()
    missing_values = df[column].isna().sum()

    print(f"\nColumn: {column}")
    print("Data type:", df[column].dtype)
    print("Integer type:", is_integer)
    print("Binary values only:", is_binary)
    print("Missing values:", missing_values)

    if is_integer and is_binary and missing_values == 0:
        print("Status: PASS")
    else:
        print("Status: FAIL")
        invalid_indicators.append(column)

print("\nExpected indicator columns:", len(indicator_columns))

print("Valid indicator columns:",
      len(indicator_columns) - len(invalid_indicators))

print("Invalid indicator columns:", invalid_indicators)

if not invalid_indicators:
    print("PASS: All indicator columns are valid.")
else:
    raise ValueError("Indicator schema validation failed.")

print("\nFINAL DATASET SCHEMA VALIDATION: PASS")

