# API Reference

Base URL (local): `http://127.0.0.1:8000`

All responses are JSON. Interactive documentation is generated automatically by FastAPI at `/docs`.

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/health` | Service liveness check. |
| `POST` | `/datasets/profile` | Upload a dataset and generate a health report. |
| `GET` | `/datasets/{id}` | Retrieve a previously generated report. |

## `GET /health`

Returns service status. Takes no parameters.

### Health response `200 OK`

```json
{
  "status": "ok",
  "version": "0.1.0"
}
```

## `POST /datasets/profile`

Accepts a dataset file, profiles it, and returns a health report. The report is stored and can be retrieved later by its `id`.

### Request

`multipart/form-data` with a single field:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `file` | file | yes | A `.csv` or `.json` dataset. |

Constraints:

- Supported extensions: `.csv`, `.json`
- Maximum upload size: 50 MB (configurable in `app/config.py`)
- JSON must be an array of objects, or an object of column arrays

### Example

```bash
curl -X POST http://127.0.0.1:8000/datasets/profile \
  -F "file=@samples/customers.csv"
```

### Profile response `200 OK`

```json
{
  "id": "b0a1f2c3-4d5e-6f70-8a9b-0c1d2e3f4a5b",
  "filename": "customers.csv",
  "created_at": "2026-08-21T10:32:11Z",
  "rows": 12450,
  "columns": 18,
  "health_score": 87,
  "ml_readiness": "needs_minor_cleanup",
  "duplicate_rows": 224,
  "column_profiles": [
    {
      "name": "age",
      "dtype": "int64",
      "missing_count": 523,
      "missing_percentage": 4.2,
      "unique_count": 71,
      "outlier_count": 38,
      "stats": {
        "min": 18,
        "max": 94,
        "mean": 41.7,
        "median": 40.0,
        "std": 13.2
      }
    },
    {
      "name": "email",
      "dtype": "object",
      "missing_count": 0,
      "missing_percentage": 0.0,
      "unique_count": 12226,
      "outlier_count": null,
      "stats": null
    }
  ],
  "correlations": [
    {
      "column_a": "income",
      "column_b": "credit_limit",
      "correlation": 0.97
    }
  ],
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

### Field notes

- `outlier_count` and `stats` are `null` for non-numeric columns.
- `correlations` lists only pairs at or above the high-correlation threshold (`|r| >= 0.95`).
- `issue` values are drawn from the fixed set in [Profiling and Health Score](profiling.md#issue-types).

### Profile errors

| Status | Condition |
| --- | --- |
| `400 Bad Request` | Unsupported extension, empty file, or unparseable content. |
| `413 Payload Too Large` | Upload exceeds the configured size limit. |
| `422 Unprocessable Entity` | The `file` field is missing from the request. |

## `GET /datasets/{id}`

Returns a stored report.

### Path parameters

| Name | Type | Description |
| --- | --- | --- |
| `id` | string | The `id` returned by `POST /datasets/profile`. |

### Stored report response `200 OK`

Identical in shape to the profile response above.

### Stored report errors

| Status | Condition |
| --- | --- |
| `404 Not Found` | No report exists with that ID. |

## Error format

Errors use a single consistent shape:

```json
{
  "detail": "Unsupported file type: .xlsx. Expected .csv or .json."
}
```
