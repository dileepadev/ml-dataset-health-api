# Documentation

Documentation for **ML Dataset Health API** — a lightweight FastAPI service that profiles CSV and JSON datasets and reports data quality and ML readiness.

>[!Note]
> This documentation describes the intended behaviour of the `v0.1.0` release. The service is not implemented yet — progress is tracked in [TODO.md](../TODO.md) and issue [#1](https://github.com/dileepadev/ml-dataset-health-api/issues/1).

## Contents

| Document | What it covers |
| --- | --- |
| [Getting Started](getting-started.md) | Installing dependencies, running the service, and sending a first request. |
| [API Reference](api-reference.md) | The three endpoints, their request and response shapes, and error codes. |
| [Profiling and Health Score](profiling.md) | Which checks run, how the health score is calculated, and how readiness is derived. |
| [Architecture](architecture.md) | The request pipeline, project layout, and design decisions. |

## Quick links

- [README](../README.md) — project overview
- [TODO](../TODO.md) — release plan
- Swagger UI — `http://127.0.0.1:8000/docs` once the service is running
