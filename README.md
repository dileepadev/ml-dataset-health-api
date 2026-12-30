# ML Dataset Health API

[![CI](https://github.com/dileepadev/ml-dataset-health-api/actions/workflows/ci.yml/badge.svg)](https://github.com/dileepadev/ml-dataset-health-api/actions/workflows/ci.yml)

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

## Quickstart

```bash
uv sync
uv run fastapi dev app/main.py
```

The service starts at `http://127.0.0.1:8000`, with the API reference at `/docs`.

Profile one of the bundled sample datasets:

```bash
curl -X POST http://127.0.0.1:8000/datasets/profile \
  -F "file=@samples/customers.csv"
```

See [Getting Started](docs/getting-started.md) for the full walkthrough.

## Example

Real output for [`samples/customers.csv`](samples/customers.csv), abbreviated — the full
response also carries per-column profiles, correlations, and a report `id`:

```json
{
  "rows": 509,
  "columns": 8,
  "health_score": 82,
  "ml_readiness": "needs_minor_cleanup",
  "issues": [
    {
      "column": "signup_source",
      "issue": "constant_column",
      "percentage": 100.0
    },
    {
      "column": "income",
      "issue": "high_correlation",
      "percentage": 99.7
    },
    {
      "column": "age",
      "issue": "missing_values",
      "percentage": 4.1
    }
  ],
  "recommendations": [
    "Drop signup_source - it has a single value",
    "Consider dropping income or credit_limit - correlation 0.9969",
    "Handle missing values in age"
  ]
}
```

`samples/customers.csv` is seeded with known problems: a constant column, a redundant
correlated pair, missing values in `age`, and duplicate rows. See
[Profiling and Health Score](docs/profiling.md) for how those become a score of 82.

## API

```text
POST /datasets/profile
GET  /datasets/{id}
GET  /health
```

Interactive API documentation is served at `/docs` by [Scalar](https://github.com/scalar/scalar), rendered from the OpenAPI schema at `/openapi.json`. Visiting `/` links through to it.

## Documentation

Full documentation lives in [docs/](docs/):

| Document | What it covers |
| --- | --- |
| [Getting Started](docs/getting-started.md) | Installing, running the service, and sending a first request. |
| [API Reference](docs/api-reference.md) | The three endpoints, request and response shapes, and error codes. |
| [Profiling and Health Score](docs/profiling.md) | Which checks run and how the score is calculated. |
| [Architecture](docs/architecture.md) | The pipeline, project layout, and design decisions. |

## Tech Stack

* **Python**
* **uv**
* **FastAPI**
* **Scalar**
* **Pydantic**
* **Pandas**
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
