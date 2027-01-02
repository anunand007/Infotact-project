from pathlib import Path
import pandas as pd
import numpy as np

# Load cleaned dataset
project_folder = Path(__file__).resolve().parent.parent

file_path = (
	project_folder
	/ "data"
	/ "processed"
	/ "focus_cleaned_intermediate.csv"
)

df = pd.read_csv(file_path)

print("DASHBOARD DATA READINESS VALIDATION")
print("-----------------------------------")

# Required dashboard columns
dashboard_columns = [
	"ProviderName",
	"ServiceName",
	"ServiceCategory",
	"BilledCost",
	"EffectiveCost",
	"BillingCurrency",
	"ChargePeriodStart",
	"ChargeCategory",
	"RegionName",
]

missing_columns = [
	column for column in dashboard_columns
	if column not in df.columns
]

print("\nRequired dashboard columns:", len(dashboard_columns))
print("Missing dashboard columns:", missing_columns)

if missing_columns:
	raise ValueError("Required dashboard columns are missing.")

print("PASS: All dashboard columns are available.")

# Check missing values
print("\nDashboard column missing values:")
print(df[dashboard_columns].isna().sum())

# Dashboard summary metrics
print("\nDASHBOARD SUMMARY METRICS")
print("-------------------------")

print("Total records:", len(df))
print("Total billed cost (USD):", df["BilledCost"].sum())
print("Total effective cost (USD):", df["EffectiveCost"].sum())
print("Unique providers:", df["ProviderName"].nunique())
print("Unique services:", df["ServiceName"].nunique())
print("Unique service categories:", df["ServiceCategory"].nunique())

# Dashboard aggregation validation

print("\nDASHBOARD AGGREGATION VALIDATION")
print("--------------------------------")

original_total = df["BilledCost"].sum()

grouping_columns = [
    "ProviderName",
    "ServiceName",
    "ServiceCategory",
    "RegionName",
    "ChargeCategory"
]

for column in grouping_columns:

    grouped_cost = df.groupby(
        column,
        dropna=False
    )["BilledCost"].sum()

    aggregated_total = grouped_cost.sum()

    matches = np.isclose(
        original_total,
        aggregated_total,
        rtol=0,
        atol=1e-9
    )

    print(f"\nGrouping column: {column}")
    print("Number of groups:", len(grouped_cost))
    print("Missing grouping values:", df[column].isna().sum())
    print("Aggregated cost:", aggregated_total)
    print("Status:", "PASS" if matches else "FAIL")

    if not matches:
        raise ValueError(
            f"Cost reconciliation failed for {column}"
        )

print("\nPASS: All dashboard aggregations preserve total cost.")

# Daily dashboard trend reconciliation

print("\nDAILY DASHBOARD TREND VALIDATION")
print("--------------------------------")

charge_dates = pd.to_datetime(
    df["ChargePeriodStart"],
    errors="coerce"
)

invalid_dates = charge_dates.isna().sum()

print("Missing or invalid dates:", invalid_dates)

if invalid_dates > 0:
    raise ValueError("Invalid dates detected.")

daily_summary = df.groupby(
    charge_dates.dt.normalize()
).agg(
    BilledCost=("BilledCost", "sum"),
    EffectiveCost=("EffectiveCost", "sum"),
    RecordCount=("BilledCost", "size")
).sort_index()

print("\nDaily trend summary:")
print(daily_summary.to_string())

print("\nFirst date:", daily_summary.index.min())
print("Last date:", daily_summary.index.max())
print("Total observed days:", len(daily_summary))
print("Total aggregated records:",
      daily_summary["RecordCount"].sum())

billed_match = np.isclose(
    daily_summary["BilledCost"].sum(),
    df["BilledCost"].sum(),
    rtol=0,
    atol=1e-9
)

effective_match = np.isclose(
    daily_summary["EffectiveCost"].sum(),
    df["EffectiveCost"].sum(),
    rtol=0,
    atol=1e-9
)

records_match = (
    daily_summary["RecordCount"].sum() == len(df)
)

print("\nBilled cost reconciliation:", billed_match)
print("Effective cost reconciliation:", effective_match)
print("Record count reconciliation:", records_match)

if billed_match and effective_match and records_match:
    print("PASS: Daily dashboard trends preserve totals.")
else:
    raise ValueError("Daily trend reconciliation failed.")

print("\nFINAL DASHBOARD READINESS VALIDATION: PASS")