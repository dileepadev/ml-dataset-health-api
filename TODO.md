# TODO

This file tracks tasks, improvements, and features planned for upcoming updates or releases of this repository.  

>[!Note]
> This list is **not exhaustive** and may change over time. Items are not necessarily in priority order.

## Upcoming Tasks

### v0.1.0 — Initial release

Tracked in [#1](https://github.com/dileepadev/ml-dataset-health-api/issues/1). The goal is a working API that accepts a CSV or JSON dataset and returns a data quality and ML readiness report, as described in the [README](README.md).

#### 1. Project setup

- [ ] Task 1: Initialize the project with `uv init` and pin the Python version in `.python-version`.
- [ ] Task 2: Add runtime dependencies: `fastapi[standard]`, `pydantic`, `pandas`, `numpy`, `python-multipart`.
- [ ] Task 3: Add dev dependencies: `pytest`, `httpx`, `ruff`.
- [ ] Task 4: Add a Python `.gitignore` (`.venv/`, `__pycache__/`, `*.db`, `.pytest_cache/`).
- [ ] Task 5: Create the `app/` package skeleton (`main.py`, `config.py`, `schemas.py`, `storage.py`, `routers/`, `profiling/`).
- [ ] Task 6: Add `app/config.py` for settings: max upload size, allowed extensions, SQLite path.

#### 2. API skeleton

- [ ] Task 7: Create the FastAPI app with title, description, and version so Swagger UI is populated.
- [ ] Task 8: Implement `GET /health` returning service status and version.
- [ ] Task 9: Wire routers for `health` and `datasets` under `app/routers/`.
- [ ] Task 10: Add consistent JSON error responses via an exception handler.

#### 3. Dataset ingestion

- [ ] Task 11: Implement `POST /datasets/profile` accepting a file upload via `UploadFile`.
- [ ] Task 12: Detect format (CSV or JSON) from the file extension and content type.
- [ ] Task 13: Validate the upload: non-empty, supported extension, within the size limit.
- [ ] Task 14: Load the file into a pandas DataFrame with clear errors for malformed input.
- [ ] Task 15: Return `400` for unsupported or unparseable files and `413` for oversized uploads.

#### 4. Profiling engine

- [ ] Task 16: Compute dataset shape: row count and column count.
- [ ] Task 17: Infer and report the data type of each column.
- [ ] Task 18: Detect missing values per column with counts and percentages.
- [ ] Task 19: Detect fully duplicated rows and report the duplicate percentage.
- [ ] Task 20: Compute descriptive statistics for numeric columns (min, max, mean, median, std).
- [ ] Task 21: Detect outliers in numeric columns using the IQR method.
- [ ] Task 22: Compute the Pearson correlation matrix and flag highly correlated feature pairs.
- [ ] Task 23: Flag constant and zero-variance columns.

#### 5. Quality checks, scoring, and ML readiness

- [ ] Task 24: Convert profiler output into structured issue records (`column`, `issue`, `percentage`).
- [ ] Task 25: Implement the weighted health score (0–100) described in [docs/profiling.md](docs/profiling.md).
- [ ] Task 26: Map the health score to an ML readiness band.
- [ ] Task 27: Generate human-readable recommendations from the detected issues.

#### 6. Persistence

- [ ] Task 28: Create the SQLite schema and initialize it on application startup.
- [ ] Task 29: Persist each generated report with a unique dataset ID.
- [ ] Task 30: Implement `GET /datasets/{id}` to return a stored report, with `404` when it is missing.

#### 7. Testing

- [ ] Task 31: Add sample datasets under `samples/` (one clean, one with known quality issues).
- [ ] Task 32: Write unit tests for each profiling function.
- [ ] Task 33: Write API tests for all three endpoints using `TestClient`.
- [ ] Task 34: Cover edge cases: empty file, single-row dataset, all-null column, non-numeric-only dataset.

#### 8. Documentation and release

- [x] Task 35: Write the documentation set under [docs/](docs/).
- [ ] Task 36: Update the README with a quickstart section linking to the docs.
- [ ] Task 37: Verify the example response in the README matches the implemented output.
- [ ] Task 38: Tag and publish `v0.1.0`.

### Deferred

Items from the README's *Future Improvements* section are out of scope for `v0.1.0`:

- [ ] Task 39: Dataset drift detection.
- [ ] Task 40: Train/test leakage detection.
- [ ] Task 41: Feature distribution comparison.
- [ ] Task 42: Dataset version comparison.
- [ ] Task 43: Data profiling dashboard.
- [ ] Task 44: Great Expectations integration.
- [ ] Task 45: Automated profiling reports.
