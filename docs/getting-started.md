# Getting Started

## Requirements

- Python 3.11 or newer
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

The service starts at `http://127.0.0.1:8000`, and interactive Swagger UI is served at `http://127.0.0.1:8000/docs`.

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

## Running tests

```bash
uv run pytest
```

## Adding dependencies

```bash
uv add <package>          # runtime dependency
uv add --dev <package>    # development dependency
```

Both commands update `pyproject.toml` and `uv.lock`. Commit the lockfile so environments stay reproducible.
