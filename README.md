# ML Dataset Health API

> A lightweight FastAPI service for profiling datasets and detecting ML data quality issues.

**Repository:** `ml-dataset-health-api`

## Overview

**ML Dataset Health API** is a developer-focused API that analyzes CSV and JSON datasets and generates a machine-readable **data quality and ML readiness report**.

It helps identify common data problems before a dataset enters an ML/AI pipeline.

## Features

* 📊 Dataset profiling
* 🔍 Missing value detection
* ♻️ Duplicate row detection
* 🔢 Data type analysis
* 📈 Statistical analysis
* ⚠️ Outlier detection
* 🔗 Feature correlation analysis
* 🧹 Data quality checks
* 💯 Dataset health score
* 🤖 ML readiness insights

## Architecture

```text
Dataset
   ↓
FastAPI
   ↓
Data Profiler
   ↓
Quality Checks
   ↓
Health Scoring
   ↓
ML Readiness Report
```

## Example

Upload a dataset:

```http
POST /datasets/profile
```

Example response:

```json
{
  "rows": 12450,
  "columns": 18,
  "health_score": 87,
  "issues": [
    {
      "column": "age",
      "issue": "missing_values",
      "percentage": 4.2
    },
    {
      "column": "email",
      "issue": "duplicate_values",
      "percentage": 1.8
    }
  ],
  "recommendations": [
    "Handle missing values in age",
    "Investigate duplicate emails"
  ]
}
```

## API

```text
POST /datasets/profile
GET  /datasets/{id}
GET  /health
```

Interactive API documentation is available through FastAPI's built-in Swagger UI.

## Tech Stack

* **Python**
* **uv**
* **FastAPI**
* **Pydantic**
* **Pandas / Polars**
* **NumPy**
* **SQLite**
* **pytest**

## Project Goals

This project focuses on practical AI/ML engineering fundamentals:

* Data validation
* Dataset profiling
* Feature analysis
* Data quality assessment
* ML readiness
* API design
* Automated quality scoring

## Future Improvements

* Dataset drift detection
* Train/test leakage detection
* Feature distribution comparison
* Dataset version comparison
* ML readiness scoring
* Data profiling dashboard
* Great Expectations integration
* Automated profiling reports

## License

MIT
