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

print("SERVICE-WISE DATA QUALITY VALIDATION")
print("-----------------------------------")

print("Dataset shape:", df.shape)
print("Unique providers:", df["ProviderName"].nunique())
print("Unique services:", df["ServiceName"].nunique())
print("Missing service names:", df["ServiceName"].isna().sum())

# Service-wise record distribution

print("\nSERVICE-WISE RECORD DISTRIBUTION")
print("--------------------------------")

service_counts = (
    df.groupby(["ProviderName", "ServiceName"])
    .size()
    .reset_index(name="RecordCount")
    .sort_values("RecordCount", ascending=False)
)

print("\nTop 10 services by record count:")
print(service_counts.head(10).to_string(index=False))

print("\nTotal provider-service combinations:",
      len(service_counts))

print("Total service records:",
      service_counts["RecordCount"].sum())

print("\nServices per provider:")
print(df.groupby("ProviderName")["ServiceName"].nunique())

# Validate record count
if service_counts["RecordCount"].sum() == len(df):
    print("\nPASS: All service records accounted for.")
else:
    raise ValueError("Service record count mismatch.")

# Service-wise missing value analysis

print("\nSERVICE-WISE MISSING VALUE ANALYSIS")
print("-----------------------------------")

financial_columns = [
    "BilledCost",
    "EffectiveCost",
    "ContractedCost",
    "ListCost",
    "ContractedUnitPrice",
    "ListUnitPrice",
    "ConsumedQuantity",
    "PricingQuantity"
]

missing_summary = (
    df.groupby(["ProviderName", "ServiceName"])[financial_columns]
    .agg(lambda x: x.isna().sum())
)

missing_summary["TotalMissing"] = missing_summary.sum(axis=1)

affected_services = missing_summary[
    missing_summary["TotalMissing"] > 0
].sort_values("TotalMissing", ascending=False)

print("\nMissing values by column:")
print(df[financial_columns].isna().sum())

print("\nServices with missing values:",
      len(affected_services))

print("\nTop 10 affected services:")
print(affected_services["TotalMissing"].head(10))

print("\nTotal missing values:",
      missing_summary["TotalMissing"].sum())

if missing_summary["TotalMissing"].sum() == (
    df[financial_columns].isna().sum().sum()
):
    print("\nPASS: Missing value counts are consistent.")
else:
    raise ValueError("Missing value count mismatch.")

# Service-wise billing cost classification

print("\nSERVICE-WISE BILLING COST ANALYSIS")
print("----------------------------------")

cost_summary = df.groupby(
    ["ProviderName", "ServiceName"]
).agg(
    NegativeCost=("BilledCost", lambda x: (x < 0).sum()),
    ZeroCost=("BilledCost", lambda x: (x == 0).sum()),
    PositiveCost=("BilledCost", lambda x: (x > 0).sum()),
    MissingCost=("BilledCost", lambda x: x.isna().sum())
)

print("\nTop 10 services with negative costs:")
print(
    cost_summary[cost_summary["NegativeCost"] > 0]
    .sort_values("NegativeCost", ascending=False)
    ["NegativeCost"].head(10)
)

print("\nTop 10 services with zero costs:")
print(
    cost_summary[cost_summary["ZeroCost"] > 0]
    .sort_values("ZeroCost", ascending=False)
    ["ZeroCost"].head(10)
)

print("\nTotal billing cost classification:")
print(cost_summary.sum())

expected_counts = pd.Series({
    "NegativeCost": (df["BilledCost"] < 0).sum(),
    "ZeroCost": (df["BilledCost"] == 0).sum(),
    "PositiveCost": (df["BilledCost"] > 0).sum(),
    "MissingCost": df["BilledCost"].isna().sum()
})

if cost_summary.sum().equals(expected_counts):
    print("\nPASS: Billing cost classification is consistent.")
else:
    raise ValueError("Billing cost classification mismatch.")

# Service-wise financial aggregation validation

print("\nSERVICE-WISE FINANCIAL VALIDATION")
print("---------------------------------")

service_financial = df.groupby(
    ["ProviderName", "ServiceName"]
).agg(
    TotalBilledCost=("BilledCost", "sum"),
    RecordCount=("BilledCost", "size")
)

print("\nTop 10 services by net billed cost:")
print(
    service_financial.sort_values(
        "TotalBilledCost", ascending=False
    ).head(10)
)

original_total = df["BilledCost"].sum()

service_total = service_financial[
    "TotalBilledCost"
].sum()

record_count = service_financial[
    "RecordCount"
].sum()

print("\nOriginal billed cost:", original_total)
print("Service aggregated cost:", service_total)
print("Total aggregated records:", record_count)

if (
    np.isclose(
        original_total,
        service_total,
        rtol=1e-10,
        atol=1e-8
    )
    and record_count == len(df)
    and df["BilledCost"].isna().sum() == 0
):
    print("\nPASS: Service financial aggregation is consistent.")
else:
    raise ValueError("Service financial validation failed.")