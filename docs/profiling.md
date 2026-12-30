# Profiling and Health Score

This document describes what the service inspects in a dataset, how those findings become issues, and how the health score and ML readiness band are derived.

## Checks

Every uploaded dataset runs through the same set of checks.

| Check | Applies to | What it reports |
| --- | --- | --- |
| Shape | dataset | Row count and column count. |
| Data types | all columns | The inferred dtype of each column. |
| Missing values | all columns | Null count and percentage per column. Infinite values count as null. |
| Duplicate rows | dataset | Count and percentage of fully duplicated rows. |
| Duplicate values | identifier-like columns | Repeated values where uniqueness is expected. |
| Descriptive statistics | numeric columns | Min, max, mean, median, and standard deviation. |
| Outliers | numeric columns | Values outside the IQR fence. |
| Correlation | numeric columns | Pearson correlation, with highly correlated pairs flagged. |
| Constant columns | all columns | Columns with a single distinct value. |
| Mixed types | object columns | Columns holding more than one Python value type. |

### Missing values

Empty cells and `null` are missing. So are infinite numbers, such as `inf` in a CSV: no model can train on them, and one of them would make the mean and standard deviation of its column meaningless. Every other check works on the values that remain.

### Outlier detection

Outliers are detected with the interquartile range method. For a numeric column, with `Q1` and `Q3` as the first and third quartiles and `IQR = Q3 - Q1`, a value is an outlier when it falls outside:

```text
[ Q1 - 1.5 * IQR , Q3 + 1.5 * IQR ]
```

This method is distribution-free and does not assume normality, which makes it a reasonable default for arbitrary uploaded data.

Two guards prevent false positives: columns with fewer than four values are skipped, and a zero-width IQR reports no outliers. Without the second guard, a column whose middle half is a single repeated value would flag all ordinary variation as outlying.

### Duplicate values

Repeated values are only reported for columns that look like identifiers — non-numeric columns where at least 90% of non-null values are distinct but not all of them are.

The narrow rule is deliberate. Repeats in a low-cardinality column such as `country` are expected rather than defective, and repeated readings in a numeric measurement are not evidence of a data problem. A near-unique column with a handful of repeats is the case actually worth flagging.

### Mixed types

pandas 3 assigns real string columns the `str` dtype, so a column left as `object` already suggests inconsistent content. The check confirms this by inspecting the Python type of every non-null value, and reports the share of values that do not match the column's dominant type.

### High correlation

Numeric column pairs with `|r| >= 0.95` are flagged. Strongly correlated features are usually redundant and can destabilise linear models, so they are worth reviewing before training. Constant columns have no variance, so their correlation is undefined and they are skipped here — the constant-column check covers them instead.

## Issue types

Findings are normalised into issue records with a fixed vocabulary, sorted worst first:

```json
{
  "column": "price",
  "issue": "missing_values",
  "percentage": 20.0
}
```

| `issue` | Meaning | `percentage` carries |
| --- | --- | --- |
| `missing_values` | The column contains nulls. | Share of rows that are null. |
| `duplicate_values` | Repeated values in an identifier-like column. | Share of rows that are repeats. |
| `duplicate_rows` | Fully duplicated rows. `column` is `null`. | Share of rows that are duplicates. |
| `outliers` | Numeric values outside the IQR fence. | Share of rows that are outliers. |
| `constant_column` | The column has only one distinct value. | Always `100.0`. |
| `high_correlation` | The column is highly correlated with another. | Correlation strength, `abs(r) * 100`. |
| `mixed_types` | The column mixes incompatible value types. | Share of off-type values. |

## Health score

The score starts at 100 and subtracts a penalty per category, capped at that category's weight, so the result is always bounded to `0–100`. A dataset with no findings scores 100.

Two kinds of problem are penalised differently.

**Prevalence-scaled.** Missing values, duplicate rows, and outliers affect some rows and not others, so the penalty scales with how widespread they are. Missing values and outliers are measured on the **worst affected column** rather than averaged across every cell — a column that is 90% empty is a serious problem even in a wide dataset, and averaging would hide it.

| Category | Weight | Penalty |
| --- | --- | --- |
| Missing values | 30 | `30 × worst column's missing rate` |
| Duplicate rows | 20 | `20 × duplicated row share` |
| Outliers | 15 | `15 × worst numeric column's outlier rate` |

**Fixed-cost.** A constant column, a redundant correlated pair, or a column with inconsistent types is a structural defect that is either present or not. Charging a share of the column count would let a wide dataset hide any number of them, so each instance costs a flat **8 points**, capped at the category weight.

| Category | Weight (cap) | Penalty |
| --- | --- | --- |
| Constant columns | 15 | `8 per constant column` |
| High correlation | 10 | `8 per flagged pair` |
| Mixed types | 10 | `8 per mixed-type column` |

```text
health_score = round( 100 - Σ penalties )
```

### Worked example

`samples/customers.csv` — 509 rows, 8 columns, seeded with known problems: `age` is 4.1% missing with a 2.66% outlier rate, 1.8% of rows are duplicates, `signup_source` is constant, and `income`/`credit_limit` correlate at 0.997.

```text
missing values   : 30 × 0.041  =  1.23   (age, the worst column)
duplicate rows   : 20 × 0.018  =  0.36
outliers         : 15 × 0.027  =  0.40   (age, the worst column)
constant columns : 8 × 1       =  8.00   (signup_source)
high correlation : 8 × 1       =  8.00   (income / credit_limit)
mixed types      :                0.00
                                 ------
                          total   17.99

health_score = round(100 - 17.99) = 82  →  needs_minor_cleanup
```

The two structural defects dominate: a constant column carries no information and a 0.997 correlation makes one of the two features redundant, regardless of how few cells they touch.

## ML readiness

The score maps to a readiness band returned as `ml_readiness`:

| Score | Band | Interpretation |
| --- | --- | --- |
| 85–100 | `ready` | Suitable for training with no mandatory cleanup. |
| 70–84 | `needs_minor_cleanup` | Usable, but some columns need attention. |
| 50–69 | `needs_work` | Significant quality problems; clean before training. |
| 0–49 | `not_ready` | Too many problems for reliable training. |

## Recommendations

Each issue maps to a plain-language next step, in the same order as the issues:

| Issue | Recommendation |
| --- | --- |
| `missing_values` | `Handle missing values in {column}` |
| `duplicate_values` | `Investigate duplicate {column}` |
| `duplicate_rows` | `Remove {n} duplicate rows` |
| `outliers` | `Review outliers in {column}` |
| `constant_column` | `Drop {column} - it has a single value` |
| `high_correlation` | `Consider dropping {a} or {b} - correlation {r}` |
| `mixed_types` | `Normalise value types in {column}` |

## Tuning

The thresholds live in [`app/config.py`](../app/config.py) and can be overridden with `MDH_`-prefixed environment variables:

| Setting | Default | Environment variable |
| --- | --- | --- |
| `outlier_iqr_multiplier` | `1.5` | `MDH_OUTLIER_IQR_MULTIPLIER` |
| `high_correlation_threshold` | `0.95` | `MDH_HIGH_CORRELATION_THRESHOLD` |
| `identifier_unique_ratio` | `0.9` | `MDH_IDENTIFIER_UNIQUE_RATIO` |

Category weights and the structural cost live in [`app/profiling/scoring.py`](../app/profiling/scoring.py).
