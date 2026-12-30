# TODO

This file tracks tasks, improvements, and features planned for upcoming updates or releases of this repository.  

>[!Note]
> This list is **not exhaustive** and may change over time. Items are not necessarily in priority order.

## Upcoming Tasks

### v0.1.0 — Initial release

Tracked in [#1](https://github.com/dileepadev/ml-dataset-health-api/issues/1). The goal is a working API that accepts a CSV or JSON dataset and returns a data quality and ML readiness report, as described in the [README](README.md).

#### 1. Project setup

- [x] Task 1: Initialize the project with `uv init` and pin the Python version in `.python-version`.
- [x] Task 2: Add runtime dependencies: `fastapi[standard]`, `pydantic`, `pandas`, `numpy`, `python-multipart`.
- [x] Task 3: Add dev dependencies: `pytest`, `httpx`, `ruff`.
- [x] Task 4: Add a Python `.gitignore` (`.venv/`, `__pycache__/`, `*.db`, `.pytest_cache/`).
- [x] Task 5: Create the `app/` package skeleton (`main.py`, `config.py`, `schemas.py`, `storage.py`, `routers/`, `profiling/`).
- [x] Task 6: Add `app/config.py` for settings: max upload size, allowed extensions, SQLite path.

#### 2. API skeleton

- [x] Task 7: Create the FastAPI app with title, description, and version so the OpenAPI schema is populated.
- [x] Task 8: Implement `GET /health` returning service status and version.
- [x] Task 9: Wire routers for `health` and `datasets` under `app/routers/`.
- [x] Task 10: Add consistent JSON error responses (FastAPI's `HTTPException` already emits a uniform `detail` body, so no custom handler was needed).

#### 3. Dataset ingestion

- [x] Task 11: Implement `POST /datasets/profile` accepting a file upload via `UploadFile`.
- [x] Task 12: Detect format (CSV or JSON) from the file extension and content type.
- [x] Task 13: Validate the upload: non-empty, supported extension, within the size limit.
- [x] Task 14: Load the file into a pandas DataFrame with clear errors for malformed input.
- [x] Task 15: Return `400` for unsupported or unparseable files and `413` for oversized uploads.

#### 4. Profiling engine

- [x] Task 16: Compute dataset shape: row count and column count.
- [x] Task 17: Infer and report the data type of each column.
- [x] Task 18: Detect missing values per column with counts and percentages.
- [x] Task 19: Detect fully duplicated rows and report the duplicate percentage.
- [x] Task 20: Compute descriptive statistics for numeric columns (min, max, mean, median, std).
- [x] Task 21: Detect outliers in numeric columns using the IQR method.
- [x] Task 22: Compute the Pearson correlation matrix and flag highly correlated feature pairs.
- [x] Task 23: Flag constant and zero-variance columns.

#### 5. Quality checks, scoring, and ML readiness

- [x] Task 24: Convert profiler output into structured issue records (`column`, `issue`, `percentage`).
- [x] Task 25: Implement the weighted health score (0–100) described in [docs/profiling.md](docs/profiling.md).
- [x] Task 26: Map the health score to an ML readiness band.
- [x] Task 27: Generate human-readable recommendations from the detected issues.

#### 6. Persistence

- [x] Task 28: Create the SQLite schema and initialize it on application startup.
- [x] Task 29: Persist each generated report with a unique dataset ID.
- [x] Task 30: Implement `GET /datasets/{id}` to return a stored report, with `404` when it is missing.

#### 7. Testing

- [x] Task 31: Add sample datasets under `samples/` (one clean, one with known quality issues).
- [x] Task 32: Write unit tests for each profiling function.
- [x] Task 33: Write API tests for all three endpoints using `TestClient`.
- [x] Task 34: Cover edge cases: empty file, single-row dataset, all-null column, non-numeric-only dataset.

#### 8. Documentation and release

- [x] Task 35: Write the documentation set under [docs/](docs/).
- [x] Task 36: Update the README with a quickstart section linking to the docs.
- [x] Task 37: Verify the example response in the README matches the implemented output.
- [x] Task 38: Tag and publish `v0.1.0`.

#### 9. Found while preparing the release

- [x] Stop JSON uploads from failing with a server error ([#2](https://github.com/dileepadev/ml-dataset-health-api/issues/2)).
- [x] Correct reports that were silently wrong ([#3](https://github.com/dileepadev/ml-dataset-health-api/issues/3)).
- [x] Keep answering while a dataset is profiled ([#4](https://github.com/dileepadev/ml-dataset-health-api/issues/4)).
- [x] Add CI ([#5](https://github.com/dileepadev/ml-dataset-health-api/issues/5)).

#### Changes from the original plan

- **Task 3** — `httpx2` replaces `httpx`. Starlette 1.6 deprecates the `httpx` test client.
- **Task 10** — no custom exception handler; `HTTPException` already returns a uniform `{"detail": ...}` body.
- **Task 25** — the scoring model was revised during testing. The originally planned share-of-cells severity scored a visibly broken dataset at 96/100 because single-column problems were diluted across the dataset and structural defects were divided by the column count. Missing values and outliers are now measured on the worst affected column, and structural defects carry a flat per-instance cost. See [docs/profiling.md](docs/profiling.md#health-score).
- **Task 31** — three samples rather than two: `clean.csv`, `customers.csv`, and `products.json` (used as the API reference example).
- **Task 35** — the interactive reference at `/docs` is rendered by [Scalar](https://github.com/scalar/scalar) rather than FastAPI's bundled Swagger UI. FastAPI's `docs_url` and `redoc_url` are disabled and a `docs` router serves `/docs` from the same `/openapi.json` schema, so the swap is presentation-only. The same router adds a root route at `/`, which previously returned a bare `404`.

### Deferred

Items from the README's *Future Improvements* section are out of scope for `v0.1.0`:

- [ ] Task 39: Dataset drift detection.
- [ ] Task 40: Train/test leakage detection.
- [ ] Task 41: Feature distribution comparison.
- [ ] Task 42: Dataset version comparison.
- [ ] Task 43: Data profiling dashboard.
- [ ] Task 44: Great Expectations integration.
- [ ] Task 45: Automated profiling reports.
