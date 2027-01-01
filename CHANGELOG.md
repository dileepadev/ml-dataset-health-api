# Changelog

All notable changes to this project are documented in this file.

Changes are organized into the following categories:

- **Added:** New features or functionality introduced to the project.
- **Changed:** Modifications to existing functionality that do not add new features.
- **Fixed:** Bug fixes that resolve issues or correct unintended behavior.
- **Removed:** Features or components that have been removed from the project.

## [Unreleased]

- Changes for the next release are available in development branches.

## [v0.1.1] - 2027-01-01

Security updates for the locked packages. The service works as in v0.1.0.

**Changed:**

- Update certifi to 2026.11.20, dnspython to 2.9.2 and urllib3 to 2.8.1 in `uv.lock`. The old versions had six known security advisories.

**Fixed:**

- The checklist links in the pull request template open from a pull request.

## [v0.1.0] - 2026-12-31

The first release: upload a CSV or JSON dataset and get a data quality and ML readiness report.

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
- Test suite of 84 tests covering the profiling functions, scoring, storage, and all three endpoints.
- CI that runs lint, formatting, tests and Markdown lint on every pull request, and profiles a sample dataset against a running service.

**Fixed:**

Problems found while preparing the release.

- JSON uploads with arrays or objects inside a cell failed with a `500`. Those values are now profiled as text.
- JSON that is nested too deeply, holds an integer too long to convert, or has a column name that is not valid Unicode now gets a `400` instead of a `500`.
- A dataset with no rows scored 100 and was called `ready`. It is now refused.
- CSV rows longer than the header shifted every column by one or more places. They are now refused.
- Infinite values gave `null` statistics and no issue. They now count as missing.
- A column correlated with several others got a recommendation for only one of the pairs.
- Profiling a dataset held up every other request until it finished.
- SQLite connections were left open after use.

<!-- e.g., -->
<!-- Unreleased -->
<!-- v2.0.0 -->
<!-- v0.1.1 -->
<!-- v0.1.0 -->
<!-- v0.0.1 -->

[Unreleased]: https://github.com/dileepadev/ml-dataset-health-api/branches
[v0.1.1]: https://github.com/dileepadev/ml-dataset-health-api/releases/tag/v0.1.1
[v0.1.0]: https://github.com/dileepadev/ml-dataset-health-api/releases/tag/v0.1.0
