# Data Loading, Cleaning and Preprocessing Report

## 1. Project Information
Project Name: FinOpsFlow – Cloud Cost Intelligence and Unit Economics Engine

Dataset: FOCUS Sample Dataset

Original Dataset Size: 10,000 rows and 44 columns

## 2. Data Loading

- Loaded the FOCUS dataset using Pandas.
- Checked dataset shape, column names and data types.
- Examined the first few records.

## 3. Missing Value Analysis

- Identified missing values in all columns.
- Calculated missing value percentages.
- Removed ChargeClass because it contained 100% missing values.
- Retained other high-missing-value columns because they may contain useful billing information.

## 4. Missing Value Treatment

- Filled selected categorical columns with "Unknown".
- Created missing-value indicator columns for numerical fields.
- Preserved remaining numerical missing values instead of blindly replacing them with zero or mean values.

## 5. Duplicate Check

- Checked for duplicate rows.
- Checked ResourceId values for repetition.
- No duplicate rows were identified.
- Repeated ResourceIds were retained because multiple billing records may belong to the same resource. 


## 6. Date Preprocessing

- Converted billing and charge period columns into datetime format.
- Checked for missing dates.
- Validated billing and charge period consistency.
- No invalid date periods were identified.

## 7. Text Cleaning

- Removed leading and trailing whitespace from text columns.
- Verified that no unwanted leading or trailing spaces remained.

## 8. Categorical Data Analysis

- Examined unique values in important categorical columns.
- Reviewed provider names, publisher names, service categories and charge categories.
- Preserved valid provider-specific service names and category labels.

## 9. Final Dataset Validation
Original dataset shape: 10,000 rows × 44 columns

Cleaned dataset shape: 10,000 rows × 49 columns

Duplicate rows: 0

ChargeClass removed: Yes

Columns containing missing values: 20

Total remaining missing values: 63,320

## 10. Output
Processed dataset:
data/processed/focus_cleaned_intermediate.csv

The processed dataset was saved and validated successfully.

## 11. Conclusion
The FOCUS dataset has undergone data loading, missing-value analysis, cleaning, date conversion, text cleaning, duplicate checking and preprocessing validation.

The processed dataset is ready for further exploratory data analysis and integration with the next stages of the FinOpsFlow project.

## 12. Financial Data Quality Analysis

- Checked negative values in BilledCost, EffectiveCost, ContractedCost and ListCost.
- Identified negative values in all four financial columns.
- Investigated negative Usage records.
- Found 149 negative Usage records, all belonging to Microsoft.
- Storage Accounts had the highest number of negative Usage records (96), followed by Azure Machine Learning (27).
- Negative values were preserved because they may represent valid billing adjustments, credits or other billing corrections.
- No negative financial values were automatically removed or replaced.

### Conclusion

Negative financial values require business-context investigation before treatment. They should be preserved until their meaning is confirmed.

## 13. Zero-Cost Financial Analysis

Zero-cost records were investigated using the `BilledCost` column.

**Findings:**
- Total zero-cost records: 3,189 (31.89% of the dataset).
- Usage records: 3,185.
- Tax records: 4.

**Zero-cost records by provider:**
- AWS: 3,159.
- Microsoft: 16.
- Oracle: 14.

**Interpretation:**

Most zero-cost records belong to AWS and are classified as Usage. These records may represent free-tier usage, promotional credits, or other billing scenarios.

**Treatment:**

Zero-cost records were retained. No records were deleted or modified because zero-cost billing entries may be valid.

## 14. Final Preprocessing Validation

The saved cleaned dataset was checked to confirm that preprocessing was completed successfully.

**Dataset details:**
- Total records: 10,000
- Total columns: 49
- Duplicate rows: 0
- Total remaining missing values: 63,320

**ResourceId validation:**
- Unique ResourceIds: 6,252
- Missing ResourceIds: 868
- Repeated ResourceIds were retained because multiple billing records may belong to the same resource.

**Date validation:**
- BillingPeriodStart: 0 missing values
- BillingPeriodEnd: 0 missing values
- ChargePeriodStart: 0 missing values
- ChargePeriodEnd: 0 missing values

**Conclusion:**

The cleaned dataset was saved and successfully reloaded for validation. No duplicate rows were found. Remaining missing values and repeated ResourceIds were preserved where they may have valid business meaning.

The processed dataset is ready for the next stages of the FinOpsFlow project, subject to team integration and review.

## 15. Dataset Handover and Team Integration

- The cleaned dataset was uploaded to Google Drive for team access.
- Team members confirmed that they successfully downloaded and opened the dataset.
- The dataset contains 10,000 records and 49 columns.
- The cleaned dataset was handed over for Exploratory Data Analysis (EDA) and subsequent project stages.
- The data preprocessing documentation and usage guide are available in the project repository.

The dataset handover was completed successfully.

## 16. Preprocessing Pipeline Reproducibility Check

- Re-executed the data-cleaning script using `python src/data_cleaning.py`.
- Confirmed that the preprocessing pipeline executed successfully without errors.
- Verified that the zero-cost analysis produced the expected results.
- Confirmed 3,189 zero-cost records:
  - Usage: 3,185
  - Tax: 4
- Provider-level results:
  - AWS: 3,159
  - Microsoft: 16
  - Oracle: 14

The successful execution confirms that the preprocessing script can reproduce the previously validated analysis results.

## 17. Post-EDA Data Consistency Validation

### Objective

To verify the consistency of the cleaned dataset against the billing cost distribution results obtained during Exploratory Data Analysis (EDA).

### Validation Method

An independent Python validation script (`src/validate_eda_consistency.py`) was developed to compare the actual billing cost record counts with the expected EDA results.

### Validation Results

| Category | Expected | Actual | Status |
|----------|----------|--------|--------|
| Negative BilledCost | 193 | 193 | PASS |
| Zero BilledCost | 3,189 | 3,189 | PASS |
| Positive BilledCost | 6,618 | 6,618 | PASS |
| Total Records | 10,000 | 10,000 | PASS |
| Missing BilledCost | 0 | 0 | PASS |

### Findings

- All billing cost category counts matched the EDA results.
- No missing values were identified in the BilledCost column.
- Negative and zero-cost records remained consistent with previous preprocessing findings.
- No additional preprocessing modifications were required for the validated billing cost categories.

### Conclusion

The cleaned dataset passed the post-EDA billing cost consistency checks. The validated results support subsequent anomaly detection, forecasting and dashboard integration.

The validation script can be rerun to detect changes in the expected billing cost distribution for the current sample dataset.

## 18. Time-Series Data Readiness Validation

### Objective

To evaluate the temporal completeness and financial aggregation consistency of the cleaned dataset before anomaly detection and forecasting.

### Validation Method

A dedicated Python script (`src/validate_time_series.py`) was developed to validate date coverage, identify missing calendar dates, aggregate daily billing costs and verify financial consistency.

The `ChargePeriodStart` column was used as the primary time reference.

### Date Coverage Validation

| Parameter | Result |
|-----------|--------|
| Total Records | 10,000 |
| Start Date | 2024-09-01 |
| End Date | 2024-09-30 |
| Unique Calendar Days | 30 |
| Expected Calendar Days | 30 |
| Missing Calendar Days | 0 |
| Missing or Invalid Dates | 0 |

### Daily Cost Aggregation Validation

| Parameter | Result |
|-----------|--------|
| Original Total Billed Cost | USD 151.430091 |
| Aggregated Total Billed Cost | USD 151.430091 |
| Total Aggregated Records | 10,000 |
| Missing Billing Costs | 0 |
| Minimum Records per Day | 249 |
| Maximum Records per Day | 447 |
| Average Records per Day | 333.33 |
| Aggregation Consistency | PASS |

### Key Findings

- All 30 calendar days were represented in the dataset.
- No missing or invalid charge period start dates were detected.
- Daily aggregation preserved the original financial total within floating-point precision tolerance.
- All 10,000 billing records were accounted for during aggregation.
- Six days recorded negative net billing costs.
- The highest daily billed cost was approximately USD 25.76 on September 18, 2024.
- The lowest daily billed cost was approximately USD -24.36 on September 27, 2024.
- Negative billing values were retained for further business-level investigation.

### Limitations

- The dataset contains only one month of historical billing data.
- Long-term forecasting and monthly seasonal pattern analysis are limited by the available historical coverage.
- Complete calendar-day coverage does not guarantee complete hourly coverage.
- Extreme daily billing values require further investigation before being classified as anomalies.

### Conclusion

The cleaned dataset passed the calendar coverage and daily financial aggregation consistency checks. It is suitable for preliminary time-series analysis, anomaly detection and exploratory short-term forecasting, subject to the identified limitations.

No additional preprocessing corrections were required based on these validation results.

## 19. Hourly Data Coverage and Aggregation Validation

### Objective

To evaluate the hourly temporal coverage and financial aggregation consistency of the cleaned cloud billing dataset for anomaly detection and short-term forecasting.

### Validation Method

The existing `src/validate_time_series.py` script was extended to perform hourly interval validation and billing cost aggregation.

The `ChargePeriodStart` column was converted into hourly timestamps using the pandas datetime floor operation. Expected hourly intervals were generated and compared against observed hourly intervals to identify potential gaps.

### Hourly Coverage Results

| Parameter | Result |
|-----------|--------|
| Total Records | 10,000 |
| Expected Hourly Intervals | 720 |
| Available Hourly Intervals | 720 |
| Missing Hourly Intervals | 0 |
| Hourly Coverage | 100% |
| Minimum Records per Hour | 2 |
| Maximum Records per Hour | 51 |
| Average Records per Hour | 13.89 |

### Financial Aggregation Validation

| Parameter | Result |
|-----------|--------|
| Original Total Billed Cost | USD 151.430091 |
| Hourly Aggregated Billed Cost | USD 151.430091 |
| Financial Consistency | PASS |
| Record Count Consistency | PASS |

### Key Findings

- All 720 expected hourly intervals were represented in the dataset.
- No missing hourly intervals were detected.
- Each observed hour contained between 2 and 51 billing records.
- Hourly aggregation preserved the original total billed cost.
- All 10,000 billing records were accounted for during aggregation.
- No additional preprocessing corrections were required based on these checks.

### Implications for Anomaly Detection and Forecasting

- Hourly aggregation provides 720 time-series observations compared with 30 daily observations.
- Continuous hourly coverage supports exploratory time-series modelling and anomaly detection.
- Hourly analysis may help identify short-term spending fluctuations that are less visible in daily aggregation.

### Limitations

- Historical coverage remains limited to one month.
- Complete hourly coverage does not guarantee complete transaction-level data.
- Overall hourly coverage does not establish continuous coverage for individual providers, services or resources.
- Forecasting accuracy must be evaluated independently using appropriate time-series validation methods.

### Conclusion

The cleaned dataset successfully passed hourly temporal coverage and financial aggregation consistency checks. The dataset supports further hourly anomaly detection and exploratory short-term forecasting, subject to the identified limitations.

## 20. Provider-wise Temporal Coverage and Financial Validation

### Objective

To evaluate the temporal coverage, data availability and financial aggregation consistency of individual cloud providers before anomaly detection and forecasting.

### Validation Method

A dedicated Python script (`src/validate_provider_coverage.py`) was developed to analyse provider-specific daily and hourly data coverage.

The `ChargePeriodStart` column was used to extract calendar dates and hourly timestamps. Each provider's observed intervals were compared against the complete observation period of 30 days and 720 hours.

### Provider-wise Temporal Coverage

| Parameter | AWS | Microsoft | Oracle |
|-----------|-----|-----------|--------|
| Total Records | 9,441 | 491 | 68 |
| Available Days | 30 | 19 | 21 |
| Missing Days | 0 | 11 | 9 |
| Daily Coverage | 100% | 63.33% | 70% |
| Available Hours | 720 | 19 | 49 |
| Missing Hours | 0 | 701 | 671 |
| Hourly Coverage | 100% | 2.64% | 6.81% |

### Financial Aggregation Validation

| Parameter | Result |
|-----------|--------|
| Original Total Billed Cost | USD 151.430091 |
| Provider Aggregated Billed Cost | USD 151.430091 |
| Total Aggregated Records | 10,000 |
| Missing Billing Costs | 0 |
| Financial Consistency | PASS |
| Record Count Consistency | PASS |

### Key Findings

- AWS demonstrated complete daily and hourly temporal coverage.
- Microsoft recorded 19 distinct hourly intervals across 19 calendar days.
- Oracle recorded 49 distinct hourly intervals across 21 calendar days.
- Microsoft and Oracle exhibited sparse temporal coverage compared with AWS.
- Provider-wise financial aggregation preserved the original total billed cost within floating-point precision tolerance.
- All 10,000 billing records were accounted for during aggregation.
- No missing BilledCost values were identified.

### Implications for Anomaly Detection and Forecasting

- AWS provides the strongest temporal coverage for exploratory hourly forecasting and anomaly detection.
- Microsoft and Oracle require additional consideration due to limited hourly observations.
- Provider-specific billing frequencies and timestamp patterns should be investigated before developing individual forecasting models.
- Missing temporal intervals should not automatically be interpreted as zero expenditure or data corruption.

### Limitations

- The dataset represents only one month of historical billing information.
- Complete interval coverage does not guarantee complete transaction-level data.
- Differences in provider-specific billing practices or dataset sampling may influence temporal coverage.
- Financial aggregation consistency does not independently establish the accuracy of individual billing transactions.

### Conclusion

Provider-wise temporal coverage and financial aggregation validation were completed successfully. Financial integrity was preserved during aggregation, while meaningful differences in temporal availability were identified across providers.

The original billing records were retained without unnecessary imputation or deletion. These findings provide guidance for subsequent provider-level anomaly detection and forecasting.

## 20. Provider-wise Temporal Coverage and Financial Validation

### Objective

To evaluate provider-specific temporal coverage and verify
financial consistency after provider-level aggregation.

### Provider-wise Coverage Results

| Parameter | AWS | Microsoft | Oracle |
|-----------|-----|-----------|--------|
| Total Records | 9441 | 491 | 68 |
| Available Days | 30 | 19 | 21 |
| Missing Days | 0 | 11 | 9 |
| Daily Coverage | 100% | 63.33% | 70% |
| Available Hours | 720 | 19 | 49 |
| Missing Hours | 0 | 701 | 671 |
| Hourly Coverage | 100% | 2.64% | 6.81% |

### Financial Aggregation Validation

- Original Billed Cost: USD 151.430091
- Aggregated Billed Cost: USD 151.430091
- Total Aggregated Records: 10000
- Missing Billing Costs: 0
- Financial Consistency: PASS
- Record Count Consistency: PASS

### Key Findings

- AWS demonstrated complete daily and hourly coverage.
- Microsoft and Oracle exhibited sparse temporal coverage.
- Provider-wise aggregation preserved financial totals.
- All billing records were accounted for.
- No missing BilledCost values were identified.

### Recommendations

- Consider AWS for exploratory hourly forecasting.
- Investigate provider-specific billing frequencies.
- Avoid automatically replacing missing intervals with zero.
- Consider limited historical data during model development.

### Limitations

- Only one month of historical data is available.
- Complete temporal coverage does not guarantee transaction completeness.

### Validation Script

src/validate_provider_coverage.py

### Conclusion

Provider-wise temporal coverage and financial aggregation
validation were completed successfully. Financial consistency
was maintained, and provider-specific temporal limitations
were identified for downstream analytical tasks.
## 24. Dataset Schema Validation

### Objective
Validate the structure and data types of the cleaned
dataset to ensure compatibility with downstream analysis.

### Dataset Structure Validation
- Expected rows: 10,000
- Actual rows: 10,000
- Expected columns: 49
- Actual columns: 49
- Duplicate column names: 0
- Validation status: PASS

### Required Column Validation
- Expected required columns: 18
- Available required columns: 18
- Missing required columns: 0
- ChargeClass column correctly excluded.
- Validation status: PASS

### Numerical Data Type Validation
Eight selected financial and quantity columns were checked.
- Expected numerical columns: 8
- Valid numerical columns: 8
- Invalid numerical columns: 0
- Validation status: PASS

### Date Column Validation
The following date columns were validated:
- BillingPeriodStart
- BillingPeriodEnd
- ChargePeriodStart
- ChargePeriodEnd

All four columns were successfully converted to datetime.
No missing or invalid dates were detected.
Validation status: PASS

### Missing Indicator Schema Validation
- Expected indicator columns: 6
- Valid indicator columns: 6
- Invalid indicator columns: 0
- All indicators have integer data types.
- All indicators contain only binary values (0 and 1).
- No missing indicator values were detected.
- Validation status: PASS

### Final Conclusion
Dataset schema validation passed successfully.
The cleaned dataset satisfies the selected structural
and data type requirements for downstream analysis,
anomaly detection, forecasting and dashboard development.

The validation is specific to the current sample dataset
and does not certify full FOCUS specification compliance.
No original dataset values were modified.

Validation script: src/validate_dataset_schema.py


## 25. Dashboard Data Readiness Validation

### Objective
Validate the cleaned dataset for dashboard KPI cards,
cost breakdowns, filters and daily trend visualizations.

### Dashboard Column Validation
- Required dashboard columns: 9
- Available dashboard columns: 9
- Missing required columns: 0
- Validation status: PASS

### Dashboard Summary Metrics
- Total billing records: 10,000
- Total billed cost: 151.43009124197 USD
- Total effective cost: 101.36188970754 USD
- Unique cloud providers: 3
- Unique services: 63
- Non-missing service categories: 15

### Dashboard Aggregation Validation
The following grouping dimensions were validated:
- ProviderName: 3 groups
- ServiceName: 63 groups
- ServiceCategory: 16 groups
- RegionName: 53 groups
- ChargeCategory: 4 groups

All five aggregations preserved the total billed cost.
Missing grouping values were included using dropna=False.
ServiceCategory contained one missing record.

### Daily Trend Reconciliation
- Total observed days: 30
- Total aggregated records: 10,000
- Billed cost reconciliation: PASS
- Effective cost reconciliation: PASS
- Record count reconciliation: PASS

### Data Quality Observation
The current dataset reports zero missing RegionName values,
whereas earlier preprocessing results recorded 40.
This discrepancy requires further investigation.

### Final Conclusion
Dashboard data readiness validation passed.
The cleaned dataset supports the tested KPI calculations,
cost aggregations and daily trend visualizations.

Actual dashboard integration has not been tested.
No dataset values were modified during validation.

Validation script: src/validate_dashboard_readiness.py

