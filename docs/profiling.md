# Profiling and Health Score

This document describes what the service inspects in a dataset, how those findings become issues, and how the health score and ML readiness band are derived.

## Checks

Every uploaded dataset runs through the same set of checks.

| Check | Applies to | What it reports |
| --- | --- | --- |
| Shape | dataset | Row count and column count. |
| Data types | all columns | The inferred dtype of each column. |
| Missing values | all columns | Null count and percentage per column. |
| Duplicate rows | dataset | Count and percentage of fully duplicated rows. |
| Duplicate values | all columns | Repeated values in columns that look like identifiers. |
| Descriptive statistics | numeric columns | Min, max, mean, median, and standard deviation. |
| Outliers | numeric columns | Values outside the IQR fence (see below). |
| Correlation | numeric columns | Pearson correlation, with highly correlated pairs flagged. |
| Constant columns | all columns | Columns with a single distinct value. |

### Outlier detection

Outliers are detected with the interquartile range method. For a numeric column, with `Q1` and `Q3` as the first and third quartiles and `IQR = Q3 - Q1`, a value is an outlier when it falls outside:

```text
[ Q1 - 1.5 * IQR , Q3 + 1.5 * IQR ]
```

This method is distribution-free and does not assume normality, which makes it a reasonable default for arbitrary uploaded data.

### High correlation

Numeric column pairs with `|r| >= 0.95` are flagged. Strongly correlated features are usually redundant and can destabilise linear models, so they are worth reviewing before training.

## Issue types

Findings are normalised into issue records with a fixed vocabulary:

```json
{
  "column": "age",
  "issue": "missing_values",
  "percentage": 4.2
}
```

| `issue` | Meaning |
| --- | --- |
| `missing_values` | The column contains nulls. |
| `duplicate_values` | The column has repeated values where uniqueness is expected. |
| `duplicate_rows` | The dataset contains fully duplicated rows. `column` is `null`. |
| `outliers` | The numeric column has values outside the IQR fence. |
| `constant_column` | The column has only one distinct value. |
| `high_correlation` | The column is highly correlated with another column. |
| `mixed_types` | The column mixes incompatible value types. |

`percentage` is the share of affected rows for that column, rounded to one decimal place.

## Health score

The score starts at 100 and subtracts a weighted penalty for each category. Each category has a maximum weight, and the penalty applied is that weight scaled by how severe the problem is.

| Category | Max weight | Severity measure |
| --- | --- | --- |
| Missing values | 30 | Share of missing cells across the dataset. |
| Duplicate rows | 20 | Share of rows that are duplicates. |
| Outliers | 15 | Share of numeric cells that are outliers. |
| Constant columns | 15 | Share of columns that are constant. |
| High correlation | 10 | Share of numeric column pairs above the threshold. |
| Mixed types | 10 | Share of columns with inconsistent types. |

```text
health_score = round( 100 - Σ ( weight_i × severity_i ) )
```

Severity is always between 0 and 1, so the score is bounded to `0–100`. A dataset with no findings scores 100.

### Worked example

A dataset with 1.2% missing cells, 1.8% duplicate rows, and 0.3% outliers, and no other findings:

```text
missing    : 30 × 0.012 = 0.36
duplicates : 20 × 0.018 = 0.36
outliers   : 15 × 0.003 = 0.045
                          ------
                    total  0.765

health_score = round(100 - 0.765) = 99
```

Penalties scale with how widespread a problem is, so a handful of nulls in a large dataset barely moves the score, while a column that is half empty moves it substantially.

## ML readiness

The score maps to a readiness band returned as `ml_readiness`:

| Score | Band | Interpretation |
| --- | --- | --- |
| 85–100 | `ready` | Suitable for training with no mandatory cleanup. |
| 70–84 | `needs_minor_cleanup` | Usable, but some columns need attention. |
| 50–69 | `needs_work` | Significant quality problems; clean before training. |
| 0–49 | `not_ready` | Too many problems for reliable training. |

## Recommendations

Each issue maps to a plain-language recommendation, so the report is directly actionable:

| Issue | Recommendation |
| --- | --- |
| `missing_values` | `Handle missing values in {column}` |
| `duplicate_values` | `Investigate duplicate {column}` |
| `duplicate_rows` | `Remove {n} duplicate rows` |
| `outliers` | `Review outliers in {column}` |
| `constant_column` | `Drop {column} — it has a single value` |
| `high_correlation` | `Consider dropping {column_a} or {column_b} — correlation {r}` |
| `mixed_types` | `Normalise value types in {column}` |
