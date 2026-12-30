# Architecture

## Pipeline

A profile request flows through a single linear pipeline. Each stage takes the previous stage's output and adds to the report.

```text
Upload (CSV / JSON)
   ↓
Loader          — validate, parse into a DataFrame
   ↓
Profiler        — shape, dtypes, missing, duplicates, stats, outliers, correlation
   ↓
Checks          — turn profiler output into issue records
   ↓
Scoring         — weighted health score + ML readiness band + recommendations
   ↓
Storage         — persist the report to SQLite, return it with an id
```

Every stage is a plain function operating on plain data. There is no background processing and no queue — a request is profiled synchronously and the report is returned in the same response.

## Project layout

```text
ml-dataset-health-api/
├── app/
│   ├── main.py            # FastAPI app, router wiring, startup
│   ├── config.py          # settings: size limit, extensions, database path
│   ├── schemas.py         # Pydantic request/response models
│   ├── storage.py         # SQLite persistence
│   ├── routers/
│   │   ├── docs.py        # GET /, GET /docs
│   │   ├── health.py      # GET /health
│   │   └── datasets.py    # POST /datasets/profile, GET /datasets/{id}
│   └── profiling/
│       ├── loader.py      # file validation and DataFrame loading
│       ├── profiler.py    # per-column and dataset-level metrics
│       ├── checks.py      # metrics → issue records
│       └── scoring.py     # health score, readiness band, recommendations
├── docs/
├── samples/               # example datasets used by tests and the docs
└── tests/
```

The `profiling/` package has no FastAPI imports. It takes a DataFrame and returns dictionaries, which keeps the analysis logic testable without spinning up the app.

## Design decisions

**pandas over Polars.** The README lists both. `v0.1.0` uses pandas 3 — it is the more familiar option and the datasets in scope fit comfortably in memory. Polars becomes worth revisiting if large-file performance becomes a real constraint.

pandas 3 matters here for one reason: text columns now get the `str` dtype instead of `object`. A column left as `object` therefore already signals inconsistent content, which is what the mixed-type check keys off.

**Standard-library `sqlite3`.** Reports are written once and read by ID. That does not justify an ORM, so persistence is a single table and a few parameterised queries.

**Synchronous profiling.** Profiling a file that fits in memory takes well under a second. Adding a job queue would cost more complexity than it saves, so the request waits until the report is ready. The endpoint runs in a worker thread, so other requests are answered in the meantime. The upload size limit exists to keep that assumption true.

**Scalar for the API reference.** FastAPI's built-in Swagger UI and ReDoc routes are disabled (`docs_url=None`, `redoc_url=None`) and `/docs` is served by [Scalar](https://github.com/scalar/scalar) instead, from the same `/openapi.json` schema FastAPI already generates. The schema stays the single source of truth, so the swap is presentation-only. The documentation routes live in their own router with `include_in_schema=False`, which keeps them out of the schema they render.

**Reports stored as JSON.** The report is a nested document that is always read whole. It is stored as a JSON blob alongside its ID and metadata rather than being normalised across tables.

## Storage schema

```sql
CREATE TABLE IF NOT EXISTS reports (
    id           TEXT PRIMARY KEY,
    filename     TEXT NOT NULL,
    created_at   TEXT NOT NULL,
    rows         INTEGER NOT NULL,
    columns      INTEGER NOT NULL,
    health_score INTEGER NOT NULL,
    report       TEXT NOT NULL
);
```

`report` holds the serialised report. The remaining columns are duplicated out of it so reports can be listed or filtered later without parsing every blob.

## Error handling

The loader raises plain domain exceptions — `DatasetError` and its subclass `DatasetTooLargeError` — rather than `HTTPException`. That keeps the profiling package free of FastAPI imports and testable on its own.

The router owns the translation to HTTP:

| Exception | Status |
| --- | --- |
| `DatasetTooLargeError` | `413 Content Too Large` |
| `DatasetError` | `400 Bad Request` |

Upload size is checked from the declared `UploadFile.size` *before* the body is read, so an oversized file is rejected without pulling it into memory. The full mapping between failure and status code is in the [API Reference](api-reference.md).
