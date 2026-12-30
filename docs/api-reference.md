# API Reference

Base URL (local): `http://127.0.0.1:8000`

All responses are JSON. FastAPI generates the OpenAPI schema at `/openapi.json`, and [Scalar](https://github.com/scalar/scalar) renders it as interactive documentation at `/docs`.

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
- Arrays and objects inside a JSON cell are profiled as text

### Example

```bash
curl -X POST http://127.0.0.1:8000/datasets/profile \
  -F "file=@samples/products.json"
```

### Profile response `200 OK`

The example below is the real response for [`samples/products.json`](../samples/products.json), a five-row dataset with one missing price and one stock outlier.

```json
{
  "id": "b0a1f2c3-4d5e-6f70-8a9b-0c1d2e3f4a5b",
  "filename": "products.json",
  "created_at": "2026-08-21T10:32:11Z",
  "rows": 5,
  "columns": 4,
  "health_score": 91,
  "ml_readiness": "ready",
  "duplicate_rows": 0,
  "column_profiles": [
    {
      "name": "product_id",
      "dtype": "str",
      "missing_count": 0,
      "missing_percentage": 0.0,
      "unique_count": 5,
      "outlier_count": null,
      "stats": null
    },
    {
      "name": "price",
      "dtype": "float64",
      "missing_count": 1,
      "missing_percentage": 20.0,
      "unique_count": 4,
      "outlier_count": 0,
      "stats": {
        "min": 5.5,
        "max": 42.0,
        "mean": 18.685,
        "median": 13.62,
        "std": 16.8315
      }
    },
    {
      "name": "stock",
      "dtype": "int64",
      "missing_count": 0,
      "missing_percentage": 0.0,
      "unique_count": 5,
      "outlier_count": 1,
      "stats": {
        "min": 0.0,
        "max": 340.0,
        "mean": 97.0,
        "median": 17.0,
        "std": 144.3156
      }
    },
    {
      "name": "category",
      "dtype": "str",
      "missing_count": 0,
      "missing_percentage": 0.0,
      "unique_count": 3,
      "outlier_count": null,
      "stats": null
    }
  ],
  "correlations": [],
  "issues": [
    {
      "column": "price",
      "issue": "missing_values",
      "percentage": 20.0
    },
    {
      "column": "stock",
      "issue": "outliers",
      "percentage": 20.0
    }
  ],
  "recommendations": [
    "Handle missing values in price",
    "Review outliers in stock"
  ]
}
```

### Field notes

- `outlier_count` and `stats` are `null` for non-numeric columns. A single statistic is `null` if it is too large for a 64-bit float.
- `missing_count` includes infinite values.
- `dtype` reflects pandas 3 dtypes, so text columns report `str` rather than `object`. A column left as `object` is one holding mixed value types.
- `correlations` lists only pairs at or above the high-correlation threshold (`|r| >= 0.95`), strongest first.
- `issues` are sorted worst first, and `recommendations` follow the same order.
- `issue` values come from the fixed set in [Profiling and Health Score](profiling.md#issue-types). What `percentage` means varies by issue type — see that table.
- `duplicate_rows` counts fully duplicated rows; its entry in `issues` has a `column` of `null`.

### Profile errors

| Status | Condition |
| --- | --- |
| `400 Bad Request` | Unsupported extension, empty file, a dataset with no rows, CSV rows with more values than the header, or unparseable content. JSON that is nested too deeply, or whose column names are not valid Unicode, counts as unparseable. |
| `413 Content Too Large` | Upload exceeds the configured size limit. |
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
