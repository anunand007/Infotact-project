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
- Provider aggregation preserved financial totals.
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


## 21. Service-wise Data Quality and Financial Validation

### Objective

To evaluate service-level data quality, record distribution,
billing cost classification and financial aggregation consistency.

### Service Distribution

| Provider | Number of Services |
|----------|-------------------|
| AWS | 37 |
| Microsoft | 18 |
| Oracle | 8 |
| Total | 63 |

### Data Quality Validation

- Total records: 10000
- Total columns: 49
- Missing service names: 0
- Missing values across eight selected financial and quantity columns: 193
- Service-level record count consistency: PASS
- Missing value count consistency: PASS

### Billing Cost Classification

| Cost Category | Records | Percentage |
|---------------|---------|------------|
| Negative | 193 | 1.93% |
| Zero | 3189 | 31.89% |
| Positive | 6618 | 66.18% |
| Missing | 0 | 0% |

Billing cost classification consistency: PASS

### Financial Aggregation Validation

- Original billed cost: USD 151.430091
- Service aggregated billed cost: USD 151.430091
- Total aggregated records: 10000
- Financial consistency: PASS

### Key Findings

- All records contain non-missing service names.
- Grouping by provider and service preserved all records.
- Missing value counts remained consistent after grouping.
- Negative and zero-cost transactions were retained.
- Service-level aggregation preserved the original financial total.

### Recommendations

- Use provider and service names together during aggregation.
- Consider service-level missing values during model development.
- Do not automatically classify negative or zero costs as anomalies.
- Consider service-level cost distributions during dashboard development.

### Limitations

- Missing value analysis covers eight selected columns.
- Missing value counts represent cells rather than unique records.
- Financial aggregation consistency does not independently verify
  the accuracy of individual billing transactions.

### Validation Script

src/validate_service_quality.py

### Conclusion

Service-wise data quality and financial aggregation validation
were completed successfully. All 10000 billing records were
preserved, and financial consistency was maintained without
unnecessary modification of the original data.


## 22. Missing-Value Indicator Integrity Validation

### Objective

To verify the validity, accuracy and consistency of the six
missing-value indicator columns created during preprocessing.

### Indicator Validation Results

| Original Column | Actual Missing | Flagged Missing | Mismatches |
|-----------------|----------------|-----------------|------------|
| ConsumedQuantity | 36 | 36 | 0 |
| ContractedCost | 68 | 68 | 0 |
| ContractedUnitPrice | 72 | 72 | 0 |
| ListCost | 1 | 1 | 0 |
| ListUnitPrice | 12 | 12 | 0 |
| PricingQuantity | 4 | 4 | 0 |
| Total | 193 | 193 | 0 |

### Binary Indicator Validation

- Total indicator columns: 6
- Indicator data type: int64
- Valid indicator values: 0 and 1
- Invalid indicator values: 0
- Missing indicator values: 0
- Total indicator cells validated: 60000
- Binary indicator validation: PASS

### Row-Level Consistency

- Total mismatches: 0
- Indicator consistency: 100%
- Row-level consistency validation: PASS

### Missing Count Reconciliation

- Total actual missing values: 193
- Total flagged missing values: 193
- Records with missing values: 106
- Records without missing values: 9894
- Affected records percentage: 1.06%
- Unaffected records percentage: 98.94%
- Missing count reconciliation: PASS

### Key Findings

- All six indicators contain valid binary values.
- Every indicator correctly identifies the corresponding
  missing value in the cleaned dataset.
- Missing-value counts match the indicator totals.
- Some records contain multiple missing financial or
  quantity values.
- No indicator corrections were required.

### Recommendations

- Retain missing-value indicators for downstream analysis.
- Consider missing-value patterns during feature selection.
- Avoid unnecessary replacement of missing financial values.
- Preserve the distinction between missing and zero values.

### Limitations

- Validation covers only the six selected indicator columns.
- Unaffected records may contain missing values in other columns.
- Validation establishes internal consistency of the cleaned
  dataset rather than independent comparison with the raw dataset.

### Validation Script

src/validate_missing_indicators.py

### Conclusion

All missing-value indicators successfully passed binary,
row-level consistency and missing count reconciliation checks.
The indicators reliably represent missing values in their
corresponding cleaned dataset columns and can support
subsequent analytical tasks.


## 23. Financial Data Consistency Validation

### Objective
Validate financial data quality and verify that preprocessing
preserved the original financial values.

### Financial Column Validation
Six financial columns were evaluated:
- BilledCost
- EffectiveCost
- ContractedCost
- ListCost
- ContractedUnitPrice
- ListUnitPrice

All six columns have float64 data types.
A total of 153 missing financial cells were identified.
No infinite financial values were detected.
Missing values were preserved rather than replaced.

### Billing Currency Validation
- Total records: 10,000
- Billing currency: USD
- Unique currencies: 1
- Missing currency values: 0

No currency conversion was required.

### Financial Cost Comparison
BilledCost and EffectiveCost were compared:
- Matching records: 3,700 (37%)
- Different records: 6,300 (63%)
- Total net difference: 50.06820153443 USD

These differences were retained because differences between
billing and effective costs are not necessarily data errors.

### Raw vs Cleaned Financial Reconciliation
- Financial columns compared: 6
- Financial cells compared: 60,000
- Total mismatches: 0
- Numerical tolerance: 1e-9
- Missing values included in comparison: Yes

The comparison assumes that the original row order
was preserved during preprocessing.

### Final Conclusion
Financial consistency validation passed.
The six selected financial columns retain their original
values within the specified numerical tolerance.
The results support downstream financial analysis,
anomaly detection, forecasting and dashboard development.

Validation script: src/validate_financial_consistency.py

