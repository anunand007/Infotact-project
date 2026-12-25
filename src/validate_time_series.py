from pathlib import Path
import pandas as pd

# Load cleaned dataset
project_folder = Path(__file__).resolve().parent.parent

file_path = (
    project_folder / "data" / "processed"
    / "focus_cleaned_intermediate.csv"
)

df = pd.read_csv(file_path)

# Convert charge period to datetime
df["ChargePeriodStart"] = pd.to_datetime(
    df["ChargePeriodStart"],
    errors="coerce"
)

# Date coverage analysis
print("\nTIME SERIES DATA VALIDATION")
print("---------------------------")

print("Total records:", len(df))

print("Missing or invalid dates:",
      df["ChargePeriodStart"].isna().sum())

print("Start date:", df["ChargePeriodStart"].min())
print("End date:", df["ChargePeriodStart"].max())

# Extract calendar dates
df["Date"] = df["ChargePeriodStart"].dt.normalize()

print("Unique dates:", df["Date"].nunique())

# Check missing calendar dates
expected_dates = pd.date_range(
    start=df["Date"].min(),
    end=df["Date"].max(),
    freq="D"
)

missing_dates = expected_dates.difference(
    df["Date"].dropna().unique()
)

print("Expected calendar days:", len(expected_dates))
print("Missing calendar days:", len(missing_dates))

if len(missing_dates) > 0:
    print("\nMissing dates:")
    print(missing_dates)
else:
    print("\nNo missing calendar dates found.")

# --------------------------------
# DAILY COST AGGREGATION VALIDATION
# --------------------------------

import numpy as np

print("\nDAILY COST AGGREGATION VALIDATION")
print("---------------------------------")

# Aggregate daily billing data
daily_summary = df.groupby("Date").agg(
    TotalBilledCost=("BilledCost", "sum"),
    RecordCount=("BilledCost", "size"),
    MissingCost=("BilledCost", lambda x: x.isna().sum())
)

print("\nDaily billing summary:")
print(daily_summary)

# Validate financial totals
original_total = df["BilledCost"].sum()
aggregated_total = daily_summary["TotalBilledCost"].sum()

print("\nOriginal total billed cost:", original_total)
print("Aggregated total billed cost:", aggregated_total)

print("\nTotal aggregated records:",
      daily_summary["RecordCount"].sum())

print("Missing billing costs:",
      df["BilledCost"].isna().sum())

# Check aggregation consistency
if (
    np.isclose(original_total, aggregated_total,
               rtol=1e-10, atol=1e-8)
    and daily_summary["RecordCount"].sum() == len(df)
    and df["BilledCost"].isna().sum() == 0
):
    print("\nPASS: Daily aggregation is consistent.")
else:
    print("\nFAIL: Aggregation discrepancy detected.")

# Daily record coverage
print("\nMinimum records per day:",
      daily_summary["RecordCount"].min())

print("Maximum records per day:",
      daily_summary["RecordCount"].max())

print("Average records per day:",
      daily_summary["RecordCount"].mean())

# --------------------------------
# HOURLY DATA COVERAGE VALIDATION
# --------------------------------

print("\nHOURLY DATA COVERAGE VALIDATION")
print("--------------------------------")

# Extract hourly timestamps
df["Hour"] = df["ChargePeriodStart"].dt.floor("h")

# Generate expected hourly intervals
expected_hours = pd.date_range(
    start=df["Hour"].min(),
    end=df["Hour"].max(),
    freq="h"
)

# Identify missing hourly intervals
available_hours = df["Hour"].dropna().unique()

missing_hours = expected_hours.difference(
    available_hours
)

# Calculate hourly coverage
coverage = (
    len(available_hours) / len(expected_hours)
) * 100

print("Expected hourly intervals:", len(expected_hours))
print("Available hourly intervals:", len(available_hours))
print("Missing hourly intervals:", len(missing_hours))
print("Hourly coverage percentage:", round(coverage, 2))

if len(missing_hours) > 0:
    print("\nFirst 10 missing hourly intervals:")
    print(missing_hours[:10])
else:
    print("\nNo missing hourly intervals found.")

# Hourly billing aggregation
hourly_summary = df.groupby("Hour").agg(
    TotalBilledCost=("BilledCost", "sum"),
    RecordCount=("BilledCost", "size")
)

print("\nHOURLY BILLING SUMMARY")
print("----------------------")

print("Minimum records per observed hour:",
      hourly_summary["RecordCount"].min())

print("Maximum records per observed hour:",
      hourly_summary["RecordCount"].max())

print("Average records per observed hour:",
      hourly_summary["RecordCount"].mean())

# Validate hourly aggregation
hourly_total = hourly_summary["TotalBilledCost"].sum()

print("\nOriginal billed cost:", original_total)
print("Hourly aggregated cost:", hourly_total)

if (
    np.isclose(original_total, hourly_total,
               rtol=1e-10, atol=1e-8)
    and hourly_summary["RecordCount"].sum() == len(df)
    and df["BilledCost"].isna().sum() == 0
):
    print("PASS: Hourly aggregation is consistent.")
else:
    print("FAIL: Hourly aggregation discrepancy.")