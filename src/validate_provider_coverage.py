from pathlib import Path
import pandas as pd

# Load cleaned dataset
project_folder = Path(__file__).resolve().parent.parent

file_path = (
    project_folder / "data" / "processed"
    / "focus_cleaned_intermediate.csv"
)

df = pd.read_csv(file_path)

# Convert timestamps
df["ChargePeriodStart"] = pd.to_datetime(
    df["ChargePeriodStart"],
    errors="coerce"
)

# Validate required fields
if df["ChargePeriodStart"].isna().any():
    raise ValueError("Missing or invalid timestamps detected.")

if df["ProviderName"].isna().any():
    raise ValueError("Missing provider names detected.")

# Extract dates and hours
df["Date"] = df["ChargePeriodStart"].dt.normalize()
df["Hour"] = df["ChargePeriodStart"].dt.floor("h")

# Define overall observation period
expected_dates = pd.date_range(
    start=df["Date"].min(),
    end=df["Date"].max(),
    freq="D"
)

expected_hours = pd.date_range(
    start=df["Hour"].min(),
    end=df["Hour"].max(),
    freq="h"
)

print("\nPROVIDER-WISE COVERAGE VALIDATION")
print("-----------------------------------")

# Analyse each cloud provider
for provider, group in df.groupby("ProviderName"):

    available_dates = group["Date"].nunique()
    available_hours = group["Hour"].nunique()

    missing_dates = expected_dates.difference(
        group["Date"].unique()
    )

    missing_hours = expected_hours.difference(
        group["Hour"].unique()
    )

    daily_coverage = (
        available_dates / len(expected_dates)
    ) * 100

    hourly_coverage = (
        available_hours / len(expected_hours)
    ) * 100

    print("\nProvider:", provider)
    print("Total records:", len(group))
    print("Available days:", available_dates)
    print("Missing days:", len(missing_dates))
    print("Daily coverage (%):", round(daily_coverage, 2))

    print("Available hours:", available_hours)
    print("Missing hours:", len(missing_hours))
    print("Hourly coverage (%):", round(hourly_coverage, 2))

    if len(missing_dates) > 0:
        print("Missing dates:")
        print(missing_dates.strftime("%Y-%m-%d").tolist())

    print("-----------------------------------")

    # --------------------------------
# PROVIDER FINANCIAL VALIDATION
# --------------------------------

import numpy as np

print("\nPROVIDER FINANCIAL VALIDATION")
print("--------------------------------")

# Aggregate financial information
provider_summary = df.groupby("ProviderName").agg(
    TotalBilledCost=("BilledCost", "sum"),
    RecordCount=("BilledCost", "size"),
    MissingCost=("BilledCost", lambda x: x.isna().sum())
)

print("\nProvider financial summary:")
print(provider_summary.to_string())

# Compare financial totals
original_total = df["BilledCost"].sum()

provider_total = provider_summary[
    "TotalBilledCost"
].sum()

total_records = provider_summary[
    "RecordCount"
].sum()

missing_cost = provider_summary[
    "MissingCost"
].sum()

print("\nOriginal billed cost:", original_total)
print("Provider aggregated cost:", provider_total)
print("Total aggregated records:", total_records)
print("Missing billing costs:", missing_cost)

# Validate consistency
if (
    np.isclose(
        original_total,
        provider_total,
        rtol=1e-10,
        atol=1e-8
    )
    and total_records == len(df)
    and missing_cost == 0
):
    print("\nPASS: Provider aggregation is consistent.")
else:
    raise ValueError(
        "Provider aggregation validation failed."
    )