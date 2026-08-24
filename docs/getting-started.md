# Getting Started

## Requirements

- Python 3.14 or newer (pinned in `.python-version`; `uv` will fetch it if missing)
- [uv](https://docs.astral.sh/uv/) for dependency and environment management

## Installation

Clone the repository and sync the environment:

```bash
git clone https://github.com/dileepadev/ml-dataset-health-api.git
cd ml-dataset-health-api
uv sync
```

`uv sync` creates a `.venv/` and installs everything from the lockfile. There is no need to activate the virtual environment — prefix commands with `uv run`.

## Running the service

Start the development server with auto-reload:

```bash
uv run fastapi dev app/main.py
```

The service starts at `http://127.0.0.1:8000`, and the interactive API reference is served at `http://127.0.0.1:8000/docs`. Opening `http://127.0.0.1:8000/` links straight to it.

For a production-style run without reload:

```bash
uv run fastapi run app/main.py
```

## First request

Check that the service is up:

```bash
curl http://127.0.0.1:8000/health
```

```json
{
  "status": "ok",
  "version": "0.1.0"
}
```

Profile a dataset by uploading a CSV or JSON file:

```bash
curl -X POST http://127.0.0.1:8000/datasets/profile \
  -F "file=@samples/customers.csv"
```

The response contains the full report, including an `id` you can use to fetch it again later:

```bash
curl http://127.0.0.1:8000/datasets/{id}
```

See the [API Reference](api-reference.md) for the complete response shape.

## Sample datasets

The repository ships three datasets under [`samples/`](../samples/) for trying the service out:

| File | What it demonstrates |
| --- | --- |
| `clean.csv` | 200 rows with no seeded problems — scores 100. |
| `customers.csv` | 509 rows with missing values, duplicate rows, a constant column, and a correlated pair — scores 82. |
| `products.json` | A five-row JSON example used throughout the [API Reference](api-reference.md). |

## Running tests

```bash
uv run pytest
```

Lint and format with ruff:

```bash
uv run ruff check .
uv run ruff format .
```

## Adding dependencies

```bash
uv add <package>          # runtime dependency
uv add --dev <package>    # development dependency
```

Both commands update `pyproject.toml` and `uv.lock`. Commit the lockfile so environments stay reproducible.
