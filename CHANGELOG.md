# Changelog

All notable changes to this project are documented in this file.

Changes are organized into the following categories:

- **Added:** New features or functionality introduced to the project.
- **Changed:** Modifications to existing functionality that do not add new features.
- **Fixed:** Bug fixes that resolve issues or correct unintended behavior.
- **Removed:** Features or components that have been removed from the project.

## [Unreleased]

- Changes for the next release are available in development branches.

## [v0.1.0]

**Added:**

- FastAPI service exposing `POST /datasets/profile`, `GET /datasets/{id}`, and `GET /health`.
- CSV and JSON dataset ingestion via file upload, with validation for extension, size, and parseability.
- Dataset profiling: row and column counts, per-column data types, missing values, duplicate rows, and unique counts.
- Statistical analysis of numeric columns: min, max, mean, median, and standard deviation.
- Outlier detection using the interquartile range method.
- Feature correlation analysis with high-correlation pairs flagged at `|r| >= 0.95`.
- Data quality checks for constant columns, mixed value types, and duplicate values in identifier-like columns.
- Weighted dataset health score from 0 to 100, with an ML readiness band and plain-language recommendations.
- SQLite persistence for generated reports, retrievable by ID.
- Configuration through `MDH_`-prefixed environment variables.
- Interactive API reference rendered by Scalar at `/docs`, with a root route at `/` linking to it.
- Sample datasets under `samples/` and a documentation set under `docs/`.
- Test suite of 63 tests covering the profiling functions, scoring, and all three endpoints.

<!-- e.g., -->
<!-- Unreleased -->
<!-- v2.0.0 -->
<!-- v1.1.0 -->
<!-- v1.0.0 -->
<!-- v0.0.1 -->

[Unreleased]: https://github.com/dileepadev/ml-dataset-health-api/branches
[v0.1.0]: https://github.com/dileepadev/ml-dataset-health-api/releases/tag/v0.1.0
