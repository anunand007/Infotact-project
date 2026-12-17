from pathlib import Path

import pandas as pd

# Get the project folder
project_folder = Path(__file__).resolve().parent.parent

# Dataset location
file_path = project_folder / "data" / "focus_sample_10000.csv"

# Load the dataset
df = pd.read_csv(file_path)

# Display basic information
print("DATASET LOADED SUCCESSFULLY")

print("\nFirst 5 rows:")
print(df.head())
print("\nDataset shape:")
print(df.shape)

print("\nColumn names:")
print(df.columns.tolist())

print("\nDataset information:")
df.info()
# Check missing values

print("\nMissing values in each column:")

missing_values = df.isnull().sum()

for column, count in missing_values.items():
    print(f"{column}: {count}")

print("\nTotal missing values:")
print(missing_values.sum())

# Identify completely empty columns

empty_columns = df.columns[df.isnull().all()].tolist()

print("\nCompletely empty columns:")
print(empty_columns)

# Identify columns with more than 50% missing values

missing_percentage = (df.isnull().sum() / len(df)) * 100

high_missing_columns = missing_percentage[missing_percentage > 50]

print("\nColumns with more than 50% missing values:")
print(high_missing_columns)

# Check available values in high-missing columns

columns_to_check = [
    "CommitmentDiscountCategory",
    "CommitmentDiscountName",
    "ResourceName",
    "ResourceType",
    "AvailabilityZone"
]

print("\nAvailable values in selected columns:")

for column in columns_to_check:
    print(f"\n{column}:")
    print("Unique values:", df[column].nunique())
    print("Sample values:")
    print(df[column].dropna().unique()[:10])

# Create a cleaned copy of the dataset

df_clean = df.drop(columns=empty_columns)

print("\nOriginal dataset shape:", df.shape)
print("Cleaned dataset shape:", df_clean.shape)

print("\nRemaining columns:")
print(df_clean.columns.tolist())

# Separate numerical and categorical columns

numerical_columns = df_clean.select_dtypes(
    include=["number"]
).columns.tolist()

categorical_columns = df_clean.select_dtypes(
    exclude=["number"]
).columns.tolist()

print("\nNumerical columns:")
print(numerical_columns)

print("\nCategorical columns:")
print(categorical_columns)

# Check missing values in numerical columns

print("\nMissing values in numerical columns:")
print(df_clean[numerical_columns].isnull().sum())

# Check missing values in categorical columns

print("\nMissing values in categorical columns:")
print(df_clean[categorical_columns].isnull().sum())

# Handle selected categorical missing values

columns_to_fill = [
    "BillingAccountName",
    "ConsumedUnit",
    "PublisherName",
    "RegionName",
    "ResourceName",
    "ResourceType"
]

for column in columns_to_fill:
    df_clean[column] = df_clean[column].fillna("Unknown")

print("\nMissing values after categorical treatment:")

print(df_clean[columns_to_fill].isnull().sum())
# Investigate numerical missing values

print("\nNumerical missing value analysis:")

for column in numerical_columns:
    missing = df_clean[column].isnull().sum()

    if missing > 0:
        print(f"\nColumn: {column}")
        print("Missing values:", missing)
        print("Mean:", df_clean[column].mean())
        print("Median:", df_clean[column].median())
        print("Minimum:", df_clean[column].min())
        print("Maximum:", df_clean[column].max())

# Inspect rows with missing numerical values

columns_to_inspect = [
    "ConsumedQuantity",
    "ContractedCost",
    "ContractedUnitPrice",
    "ListCost",
    "ListUnitPrice",
    "PricingQuantity"
]

related_columns = [
    "ChargeCategory",
    "ChargeDescription",
    "ChargeFrequency",
    "ConsumedUnit",
    "PricingCategory",
    "ServiceName"
]

print("\nInspecting records with missing numerical values:")

for column in columns_to_inspect:
    missing_rows = df_clean[df_clean[column].isnull()]

    if not missing_rows.empty:
        print(f"\nMissing values in {column}:")
        print(missing_rows[related_columns].head(5).to_string(index=False))

# Analyze missing numerical values by charge category

print("\nMissing numerical values by ChargeCategory:")

for column in columns_to_inspect:

    print(f"\n{column}:")

    missing_by_category = (
        df_clean[df_clean[column].isnull()]
        ["ChargeCategory"]
        .value_counts(dropna=False)
    )

    print(missing_by_category)

# Create missing-value indicators for numerical columns

for column in columns_to_inspect:
    df_clean[column + "_was_missing"] = df_clean[column].isnull().astype(int)

print("\nMissing-value indicator columns created:")

for column in columns_to_inspect:
    indicator = column + "_was_missing"
    print(f"{indicator}: {df_clean[indicator].sum()}")

print("\nUpdated cleaned dataset shape:")
print(df_clean.shape)

# Save the intermediate cleaned dataset

output_folder = project_folder / "data" / "processed"

output_folder.mkdir(parents=True, exist_ok=True)

output_file = output_folder / "focus_cleaned_intermediate.csv"

df_clean.to_csv(output_file, index=False)

print("\nCleaned dataset saved successfully!")
print("Saved location:", output_file)

# Check duplicate records

duplicate_count = df_clean.duplicated().sum()

print("\nDuplicate record analysis:")
print("Total duplicate rows:", duplicate_count)

# Display duplicate records if found

if duplicate_count > 0:
    print("\nSample duplicate records:")
    print(df_clean[df_clean.duplicated()].head())
else:
    print("\nNo duplicate records found.")

# Check duplicate billing IDs

duplicate_ids = df_clean["Id"].duplicated().sum()

print("\nDuplicate billing ID analysis:")
print("Total duplicate IDs:", duplicate_ids)

if duplicate_ids > 0:
    print("\nSample duplicate IDs:")
    print(df_clean[df_clean["Id"].duplicated(keep=False)]["Id"].head(10))
else:
    print("\nAll billing IDs are unique.")
# Check data types

print("\nData type analysis:")
print(df_clean.dtypes)

# Check date columns

date_columns = [
    "BillingPeriodStart",
    "BillingPeriodEnd",
    "ChargePeriodStart",
    "ChargePeriodEnd"
]

print("\nDate column data types:")

for column in date_columns:
    print(column, ":", df_clean[column].dtype)

# Inspect date column formats

date_columns = [
    "BillingPeriodStart",
    "BillingPeriodEnd",
    "ChargePeriodStart",
    "ChargePeriodEnd"
]

print("\nDate format investigation:")

for column in date_columns:
    print(f"\n{column}:")
    print(df_clean[column].head(5).to_list())

# Convert date columns to datetime format

date_columns = [
    "BillingPeriodStart",
    "BillingPeriodEnd",
    "ChargePeriodStart",
    "ChargePeriodEnd"
]

for column in date_columns:
    df_clean[column] = pd.to_datetime(
        df_clean[column],
        errors="coerce"
    )

print("\nDate conversion results:")

for column in date_columns:
    print(f"{column}: {df_clean[column].dtype}")

print("\nMissing dates after conversion:")

for column in date_columns:
    print(column, ":", df_clean[column].isnull().sum())

# Check date consistency

print("\nDate consistency analysis:")

invalid_billing_dates = (
    df_clean["BillingPeriodEnd"] <
    df_clean["BillingPeriodStart"]
).sum()

invalid_charge_dates = (
    df_clean["ChargePeriodEnd"] <
    df_clean["ChargePeriodStart"]
).sum()

print("Invalid billing periods:", invalid_billing_dates)
print("Invalid charge periods:", invalid_charge_dates)
# Check text columns for extra spaces and blank values

text_columns = df_clean.select_dtypes(include=["object", "str"]).columns
print("\nText cleaning analysis:")

for column in text_columns:
    extra_spaces = (
        df_clean[column].dropna()
        .astype(str)
        .str.strip()
        .ne(df_clean[column].dropna().astype(str))
        .sum()
    )

    blank_values = (
        df_clean[column].astype("string").str.strip().eq("").sum()
    )

    if extra_spaces > 0 or blank_values > 0:
        print(
            column,
            "| Extra spaces:", extra_spaces,
            "| Blank values:", blank_values
        )

print("\nText cleaning check completed.")
# Check and remove unwanted spaces in text columns

text_columns = df_clean.select_dtypes(include=["object", "str"]).columns

for column in text_columns:
    df_clean[column] = df_clean[column].str.strip()

print("\nUnwanted spaces removed from text columns.")
# Check duplicate column names

duplicate_columns = df_clean.columns[df_clean.columns.duplicated()].tolist()

print("\nDuplicate column names:")
print(duplicate_columns)

print("Total duplicate columns:", len(duplicate_columns))
# Check unique values in important categorical columns

columns_to_check = [
    "ProviderName",
    "PublisherName",
    "ServiceCategory",
    "PricingCategory",
    "ChargeCategory",
    "BillingCurrency"
]

print("\nCategorical value consistency check:")

for column in columns_to_check:
    print(f"\n{column}:")
    print(df_clean[column].value_counts().head(15))
    # Investigate Other and Others in ServiceCategory

print("\nRecords with ServiceCategory as Other or Others:")

print(
    df_clean[
        df_clean["ServiceCategory"].isin(["Other", "Others"])
    ][["ServiceCategory", "ServiceName", "ProviderName"]]
)
# Inspect the single Others record

others_record = df_clean[
    df_clean["ServiceCategory"] == "Others"
]

print("\nExact record with ServiceCategory = Others:")

print(
    others_record[
        ["ServiceCategory", "ServiceName", "ProviderName", "PublisherName"]
    ].to_string(index=False)
)
# Check unique service names

print("\nTotal unique service names:")
print(df_clean["ServiceName"].nunique())

print("\nService names by provider:")

for provider in df_clean["ProviderName"].unique():
    print(f"\n{provider}:")
    print(
        df_clean.loc[
            df_clean["ProviderName"] == provider,
            "ServiceName"
        ].value_counts().head(15)
    )
    # Verify unwanted spaces have been removed

text_columns = df_clean.select_dtypes(include=["object", "str"]).columns

remaining_spaces = {}

for column in text_columns:
    count = (
        df_clean[column].dropna()
        != df_clean[column].dropna().str.strip()
    ).sum()

    if count > 0:
        remaining_spaces[column] = count

print("\nRemaining unwanted spaces:")
print(remaining_spaces)

print("Text cleaning verification completed.")
# Verify unwanted spaces have been removed

text_columns = df_clean.select_dtypes(include=["object", "str"]).columns

remaining_spaces = {}

for column in text_columns:
    count = (
        df_clean[column].dropna()
        != df_clean[column].dropna().str.strip()
    ).sum()

    if count > 0:
        remaining_spaces[column] = count

print("\nRemaining unwanted spaces:")
print(remaining_spaces)

print("Text cleaning verification completed.")
# Final dataset summary

print("\nFINAL DATASET SUMMARY")

print("Original dataset shape:", df.shape)
print("Cleaned dataset shape:", df_clean.shape)

print("Total rows:", len(df_clean))
print("Total columns:", len(df_clean.columns))

print("\nTotal missing values after cleaning:")
print(df_clean.isnull().sum().sum())
# Verify saved processed dataset

output_file = project_folder / "data" / "processed" / "focus_cleaned_intermediate.csv"

df_clean.to_csv(output_file, index=False)

print("\nProcessed dataset saved successfully!")
print("Saved file:", output_file)
print("Saved dataset shape:", pd.read_csv(output_file).shape)
# --------------------------------
# PREPROCESSING VALIDATION
# --------------------------------

# Load the saved cleaned dataset
df_check = pd.read_csv(output_file)

print("\nPREPROCESSING VALIDATION")
print("------------------------")

# Check dataset shape
print("Dataset shape:", df_check.shape)

# Check duplicate rows
print("Duplicate rows:", df_check.duplicated().sum())

# Check duplicate IDs
print("Duplicate IDs:", df_check["Id"].duplicated().sum())

# Check whether ChargeClass was removed
print("ChargeClass present:", "ChargeClass" in df_check.columns)

# Check missing values
print("Total missing values:", df_check.isnull().sum().sum())
# Missing value validation
print("\nMISSING VALUE VALIDATION")
print("------------------------")

missing_summary = df_check.isnull().sum()

missing_summary = missing_summary[missing_summary > 0]

print("Columns with missing values:")
print(missing_summary)

print("\nTotal columns with missing values:")
print(len(missing_summary))

# --------------------------------
# FINANCIAL DATA QUALITY CHECK
# --------------------------------

financial_columns = [
    "BilledCost",
    "EffectiveCost",
    "ContractedCost",
    "ListCost"
]

print("\nFINANCIAL DATA QUALITY CHECK")
print("----------------------------")

for column in financial_columns:
    negative_count = (df_clean[column] < 0).sum()

    print(f"\n{column}")
    print("Negative values:", negative_count)

    if negative_count > 0:
        print("\nNegative values by ChargeCategory:")
        print(
            df_clean.loc[
                df_clean[column] < 0
            ].groupby("ChargeCategory").size()
        )
# --------------------------------
# INVESTIGATE NEGATIVE USAGE COSTS
# --------------------------------

negative_usage = df_clean[
    (df_clean["ChargeCategory"] == "Usage") &
    (df_clean["BilledCost"] < 0)
]

print("\nNEGATIVE USAGE RECORDS")
print("----------------------")

print("Total negative Usage records:", len(negative_usage))

print("\nSample negative Usage records:")

print(
    negative_usage[
        [
            "ProviderName",
            "ServiceName",
            "ChargeDescription",
            "BilledCost",
            "EffectiveCost",
            "ContractedCost",
            "ListCost"
        ]
    ].head(10)
)
# --------------------------------
# NEGATIVE USAGE COST ANALYSIS
# --------------------------------

print("\nNEGATIVE USAGE BY PROVIDER")
print("--------------------------")

print(negative_usage["ProviderName"].value_counts())

print("\nTOP SERVICES WITH NEGATIVE USAGE COSTS")

print(
    negative_usage["ServiceName"].value_counts().head(10)
)

print("\nNEGATIVE USAGE COST SUMMARY")

print(
    negative_usage[
        ["BilledCost", "EffectiveCost", "ContractedCost", "ListCost"]
    ].describe()
)
# --------------------------------
# ZERO COST ANALYSIS
# --------------------------------

zero_cost = df_clean[df_clean["BilledCost"] == 0]

print("\nZERO COST ANALYSIS")
print("------------------")

print("Total zero-cost records:", len(zero_cost))

print("\nZero-cost records by ChargeCategory:")
print(zero_cost["ChargeCategory"].value_counts())

print("\nZero-cost records by ProviderName:")
print(zero_cost["ProviderName"].value_counts())