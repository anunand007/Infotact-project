# Cleaned Dataset Usage Guide

## Dataset Information

- File: `focus_cleaned_intermediate.csv`
- Records: 10,000
- Columns: 49
- Format: CSV

## Dataset Location
Place the downloaded CSV file inside the project's `data/processed/` folder.

## Loading the Dataset in Python

```python
import pandas as pd

df = pd.read_csv("data/processed/focus_cleaned_intermediate.csv")

print(df.head())
print(df.shape)
print(df.info())
```

## Important Notes

- The dataset has already undergone data cleaning and preprocessing.
- The completely empty `ChargeClass` column was removed.
- Date columns were converted and validated during preprocessing.
- Missing values that may have business meaning were preserved.
- Negative and zero-cost financial records were retained for further analysis.
- Repeated ResourceIds do not necessarily represent duplicate billing transactions.

The dataset is ready for exploratory data analysis and subsequent project stages.
