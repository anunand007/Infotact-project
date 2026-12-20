"""
FinOpsFlow - Exploratory Data Analysis (EDA)
Branch: intern-sanjeev
Dataset: focus_cleaned_intermediate.csv (prepared by intern-anunand)

Usage:
    python EDA.py

Generates console summary tables and saves charts to ./eda_outputs/
"""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # Safe non-interactive backend; saves charts to disk
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


# Configuration & Data Loading

sns.set_theme(style="whitegrid", palette="Set2")
plt.rcParams["figure.figsize"] = (10, 5)

SCRIPT_DIR = Path(__file__).resolve().parent
CANDIDATE_PATHS = [
    SCRIPT_DIR / "data" / "processed" / "focus_cleaned_intermediate.csv",
    SCRIPT_DIR / "focus_cleaned_intermediate.csv",
]
DATA_PATH = next((p for p in CANDIDATE_PATHS if p.exists()), None)
if DATA_PATH is None:
    raise FileNotFoundError(
        "Could not find focus_cleaned_intermediate.csv in data/processed/ or next to EDA.py"
    )

OUTPUT_DIR = SCRIPT_DIR / "eda_outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA_PATH)

DATE_COLS = [
    "BillingPeriodStart",
    "BillingPeriodEnd",
    "ChargePeriodStart",
    "ChargePeriodEnd",
]
for col in DATE_COLS:
    if col in df.columns:
        df[col] = pd.to_datetime(df[col], errors="coerce")

FINANCIAL_COLS = ["BilledCost", "EffectiveCost", "ContractedCost", "ListCost"]


# 1. Dataset Overview & Verification Against Cleaning Report

print("=" * 70)
print("1. DATASET OVERVIEW")
print("=" * 70)
print(f"Loaded from        : {DATA_PATH}")
print(f"Shape              : {df.shape[0]:,} rows x {df.shape[1]} columns")
print(f"Duplicate rows     : {df.duplicated().sum()}")
print(f"Duplicate IDs      : {df['Id'].duplicated().sum()}")
print(f"Total missing vals : {int(df.isnull().sum().sum()):,}")
print(f"Cols with missing  : {int((df.isnull().sum() > 0).sum())}")
print(f"Unique currencies  : {df['BillingCurrency'].unique().tolist()}")
print(f"Unique ResourceIds : {df['ResourceId'].nunique():,} (missing: {df['ResourceId'].isna().sum():,})")
print(f"Unique Services    : {df['ServiceName'].nunique()}")
print(f"Unique Regions     : {df['RegionName'].nunique()}")
print(f"Unique SubAccounts : {df['SubAccountName'].nunique()}")

# 2. Missing Values Summary & Visualization

print("\n" + "=" * 70)
print("2. MISSING VALUES SUMMARY")
print("=" * 70)
missing = df.isnull().sum()
missing_df = pd.DataFrame(
    {
        "MissingCount": missing[missing > 0],
        "MissingPct": (missing[missing > 0] / len(df) * 100).round(2),
    }
).sort_values("MissingPct", ascending=False)
print(missing_df.to_string())

fig, ax = plt.subplots(figsize=(10, 6))
sns.barplot(x=missing_df["MissingPct"], y=missing_df.index, hue=missing_df.index, legend=False, ax=ax, palette="rocket")
ax.set_title("Missing Values Percentage by Column")
ax.set_xlabel("Missing (%)")
ax.set_ylabel("Column")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "01_missing_values.png", dpi=150)
plt.close()

# Missingness indicator columns created during cleaning
indicator_cols = [c for c in df.columns if c.endswith("_was_missing")]
if indicator_cols:
    print("\nMissingness indicator totals:")
    print(df[indicator_cols].sum().to_string())

# ---------------------------------------------------------------------------
# 3. Financial Cost Distribution & Anomalies
# ---------------------------------------------------------------------------
print("\n" + "=" * 70)
print("3. FINANCIAL SUMMARY (USD)")
print("=" * 70)
fin_summary = pd.DataFrame(
    {
        col: {
            "count": df[col].count(),
            "missing": df[col].isna().sum(),
            "negative": (df[col] < 0).sum(),
            "zero": (df[col] == 0).sum(),
            "positive": (df[col] > 0).sum(),
            "sum": round(df[col].sum(), 4),
            "mean": round(df[col].mean(), 6),
            "median": round(df[col].median(), 6),
            "min": round(df[col].min(), 4),
            "max": round(df[col].max(), 4),
        }
        for col in FINANCIAL_COLS
    }
).T
print(fin_summary.to_string())

print("\nBilledCost by ChargeCategory:")
print(
    df.groupby("ChargeCategory")["BilledCost"]
    .agg(["count", "sum", "mean", "min", "max"])
    .sort_values("count", ascending=False)
    .to_string()
)

# Negative usage breakdown
neg_usage = df[(df["ChargeCategory"] == "Usage") & (df["BilledCost"] < 0)]
print(f"\nNegative Usage records (BilledCost < 0): {len(neg_usage)}")
print("By Provider:\n", neg_usage["ProviderName"].value_counts().to_string())
print("Top 10 Services:\n", neg_usage["ServiceName"].value_counts().head(10).to_string())

# Zero-cost breakdown
zero_billed = df[df["BilledCost"] == 0]
print(f"\nZero BilledCost records: {len(zero_billed)} ({len(zero_billed)/len(df)*100:.2f}%)")
print(zero_billed.groupby(["ProviderName", "ChargeCategory"]).size().to_string())

# Discount / variance check (ListCost vs BilledCost)
valid_list = df["ListCost"].notna() & (df["ListCost"] > 0)
df["CostVariance"] = df["ListCost"] - df["BilledCost"]
print(f"\nTotal ListCost - BilledCost (all non-null): {df['CostVariance'].sum():.4f} USD")

# Plot: BilledCost distribution (log-scaled positive values) & Cost by sign
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
pos_billed = df.loc[df["BilledCost"] > 0, "BilledCost"]
sns.histplot(np.log10(pos_billed), bins=40, kde=True, ax=axes[0], color="steelblue")
axes[0].set_title("Distribution of Positive BilledCost (log10 USD)")
axes[0].set_xlabel("log10(BilledCost)")

sign_counts = pd.Series(
    {
        "Negative (< 0)": (df["BilledCost"] < 0).sum(),
        "Zero (= 0)": (df["BilledCost"] == 0).sum(),
        "Positive (> 0)": (df["BilledCost"] > 0).sum(),
    }
)
sns.barplot(x=sign_counts.index, y=sign_counts.values, hue=sign_counts.index, legend=False, ax=axes[1], palette="coolwarm")
axes[1].set_title("BilledCost Record Counts by Sign")
axes[1].set_ylabel("Number of Records")
for i, v in enumerate(sign_counts.values):
    axes[1].text(i, v + 80, f"{v:,}", ha="center", fontweight="bold")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "02_billed_cost_distribution.png", dpi=150)
plt.close()

 
# 4. Cloud Provider & Cost Comparison

print("\n" + "=" * 70)
print("4. PROVIDER-LEVEL ANALYSIS")
print("=" * 70)
provider_summary = df.groupby("ProviderName").agg(
    Records=("Id", "count"),
    BilledCost_Sum=("BilledCost", "sum"),
    EffectiveCost_Sum=("EffectiveCost", "sum"),
    ContractedCost_Sum=("ContractedCost", "sum"),
    ListCost_Sum=("ListCost", "sum"),
    Zero_EffectiveCost=("EffectiveCost", lambda s: (s == 0).sum()),
    Missing_ContractedCost=("ContractedCost", lambda s: s.isna().sum()),
)
print(provider_summary.round(4).to_string())

fig, axes = plt.subplots(1, 2, figsize=(12, 5))
sns.barplot(x=provider_summary.index, y=provider_summary["Records"], hue=provider_summary.index, legend=False, ax=axes[0])
axes[0].set_title("Record Count by Cloud Provider")
axes[0].set_ylabel("Records")
for i, v in enumerate(provider_summary["Records"]):
    axes[0].text(i, v + 120, f"{v:,}", ha="center", fontweight="bold")

cost_melt = provider_summary[["BilledCost_Sum", "EffectiveCost_Sum", "ListCost_Sum"]].reset_index().melt(
    id_vars="ProviderName", var_name="CostType", value_name="USD"
)
sns.barplot(data=cost_melt, x="ProviderName", y="USD", hue="CostType", ax=axes[1])
axes[1].set_title("Total Cost Metrics by Provider (USD)")
axes[1].set_ylabel("Total Cost (USD)")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "03_provider_comparison.png", dpi=150)
plt.close()


# 5. Service Category, Top Services & Regional Analysis

print("\n" + "=" * 70)
print("5. SERVICE CATEGORY & TOP SERVICES")
print("=" * 70)
svc_cat = df.groupby("ServiceCategory", dropna=False).agg(
    Records=("Id", "count"),
    TotalBilled=("BilledCost", "sum"),
).sort_values("TotalBilled", ascending=False)
print(svc_cat.round(4).to_string())

# Flag label inconsistency spotted in ServiceCategory
if "Other" in df["ServiceCategory"].values and "Others" in df["ServiceCategory"].values:
    print("\n[DATA QUALITY NOTE] Both 'Other' and 'Others' exist in ServiceCategory:")
    print(df[df["ServiceCategory"] == "Others"][["ProviderName", "ServiceName", "ServiceCategory", "BilledCost"]].to_string(index=False))

top_services = (
    df.groupby(["ServiceName", "ProviderName"])["BilledCost"]
    .agg(Records="count", TotalBilled="sum")
    .sort_values("TotalBilled", ascending=False)
    .head(15)
)
print("\nTop 15 Services by Total BilledCost:")
print(top_services.round(4).to_string())

fig, axes = plt.subplots(1, 2, figsize=(14, 6))
top_svc_plot = df.groupby("ServiceName")["BilledCost"].sum().sort_values(ascending=False).head(10)
sns.barplot(x=top_svc_plot.values, y=top_svc_plot.index, hue=top_svc_plot.index, legend=False, ax=axes[0], palette="viridis")
axes[0].set_title("Top 10 Services by Total BilledCost (USD)")
axes[0].set_xlabel("Total BilledCost (USD)")

top_reg_plot = df.groupby("RegionName")["BilledCost"].sum().sort_values(ascending=False).head(10)
sns.barplot(x=top_reg_plot.values, y=top_reg_plot.index, hue=top_reg_plot.index, legend=False, ax=axes[1], palette="magma")
axes[1].set_title("Top 10 Regions by Total BilledCost (USD)")
axes[1].set_xlabel("Total BilledCost (USD)")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "04_top_services_and_regions.png", dpi=150)
plt.close()

# Top SubAccounts
print("\nTop 10 SubAccounts by Total BilledCost:")
print(
    df.groupby("SubAccountName")["BilledCost"]
    .agg(Records="count", TotalBilled="sum")
    .sort_values("TotalBilled", ascending=False)
    .head(10)
    .round(4)
    .to_string()
)

# 6. Time-Series Spend Analysis (Daily ChargePeriodStart)

print("\n" + "=" * 70)
print("6. TIME-SERIES ANALYSIS")
print("=" * 70)
print(f"ChargePeriodStart range: {df['ChargePeriodStart'].min()} to {df['ChargePeriodStart'].max()}")
print(f"ChargePeriodEnd   range: {df['ChargePeriodEnd'].min()} to {df['ChargePeriodEnd'].max()}")

df["ChargeDate"] = df["ChargePeriodStart"].dt.date
daily_spend = (
    df.groupby("ChargeDate")
    .agg(Records=("Id", "count"), BilledCost=("BilledCost", "sum"), EffectiveCost=("EffectiveCost", "sum"))
    .sort_index()
)
print("\nPeak 5 Days by BilledCost:")
print(daily_spend.sort_values("BilledCost", ascending=False).head(5).round(4).to_string())

fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(daily_spend.index, daily_spend["BilledCost"], marker="o", label="BilledCost", linewidth=2)
ax.plot(daily_spend.index, daily_spend["EffectiveCost"], marker="s", label="EffectiveCost", linewidth=1.8, linestyle="--")
ax.set_title("Daily Cloud Spend Trend (ChargePeriodStart)")
ax.set_xlabel("Date")
ax.set_ylabel("Total Cost (USD)")
ax.legend()
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "05_daily_spend_trend.png", dpi=150)
plt.close()


# 7. Resource Tagging & Allocation Coverage (Key for FinOpsFlow)

print("\n" + "=" * 70)
print("7. RESOURCE TAGGING & ALLOCATION COVERAGE")
print("=" * 70)
df["IsTagged"] = df["Tags"].notna()
tag_cov = df.groupby(["ProviderName", "IsTagged"]).agg(Records=("Id", "count"), TotalBilled=("BilledCost", "sum"))
print(tag_cov.round(4).to_string())

def parse_tags(val):
    if pd.isna(val):
        return {}
    try:
        parsed = json.loads(val)
        return parsed if isinstance(parsed, dict) else {}
    except Exception:
        return {}

parsed_tags = df["Tags"].apply(parse_tags)
# Collect key casing/whitespace variants
all_keys = {}
for d in parsed_tags:
    for k in d.keys():
        all_keys[k] = all_keys.get(k, 0) + 1
print("\nTop 15 Raw Tag Keys (notice case/whitespace inconsistency like env/ENV/environment):")
print(pd.Series(all_keys).sort_values(ascending=False).head(15).to_string())

# Extract normalized environment tag
def get_env(d):
    for k, v in d.items():
        if k.strip().lower() in ("environment", "env"):
            return str(v).strip().lower()
    return "Untagged/No Env"

df["Environment"] = parsed_tags.apply(get_env)
env_summary = df.groupby("Environment").agg(Records=("Id", "count"), TotalBilled=("BilledCost", "sum")).sort_values("TotalBilled", ascending=False)
print("\nSpend by Normalized Environment Tag:")
print(env_summary.round(4).to_string())

print(f"\nResourceName == 'Unknown': {(df['ResourceName'] == 'Unknown').sum():,} ({(df['ResourceName'] == 'Unknown').mean()*100:.1f}%)")
print(f"ResourceType == 'Unknown': {(df['ResourceType'] == 'Unknown').sum():,} ({(df['ResourceType'] == 'Unknown').mean()*100:.1f}%)")

fig, axes = plt.subplots(1, 2, figsize=(12, 5))
tag_pct = df.groupby("ProviderName")["IsTagged"].mean() * 100
sns.barplot(x=tag_pct.index, y=tag_pct.values, hue=tag_pct.index, legend=False, ax=axes[0], palette="Set1")
axes[0].set_title("Tag Coverage by Provider (%)")
axes[0].set_ylabel("Tagged Records (%)")
axes[0].set_ylim(0, 105)
for i, v in enumerate(tag_pct.values):
    axes[0].text(i, v + 2, f"{v:.1f}%", ha="center", fontweight="bold")

top_env = env_summary.head(8)
sns.barplot(x=top_env["TotalBilled"], y=top_env.index, hue=top_env.index, legend=False, ax=axes[1], palette="crest")
axes[1].set_title("Total BilledCost by Environment Tag (USD)")
axes[1].set_xlabel("Total BilledCost (USD)")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "06_tagging_and_environment.png", dpi=150)
plt.close()


# 8. Correlation Matrix (Numerical Cost & Quantity Columns)

print("\n" + "=" * 70)
print("8. CORRELATION MATRIX (FINANCIAL & QUANTITY COLUMNS)")
print("=" * 70)
corr_cols = [
    "BilledCost",
    "EffectiveCost",
    "ContractedCost",
    "ListCost",
    "ConsumedQuantity",
    "PricingQuantity",
    "ListUnitPrice",
    "ContractedUnitPrice",
]
corr = df[corr_cols].corr()
print(corr.round(3).to_string())

fig, ax = plt.subplots(figsize=(9, 7))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0, square=True, ax=ax)
ax.set_title("Correlation Matrix: Cost & Usage Metrics")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "07_correlation_heatmap.png", dpi=150)
plt.close()

print("\n" + "=" * 70)
print(f"EDA COMPLETE - 7 charts saved to: {OUTPUT_DIR}")
print("=" * 70)
