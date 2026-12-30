"""Dataset profiling and report retrieval endpoints."""

from typing import Annotated

from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app import storage
from app.profiling import DatasetError, DatasetTooLargeError, build_report, load_dataset
from app.profiling.loader import validate_upload
from app.schemas import Report

router = APIRouter(prefix="/datasets", tags=["datasets"])


@router.post("/profile", summary="Profile a dataset")
def profile_dataset(file: Annotated[UploadFile, File()]) -> Report:
    """Analyse an uploaded CSV or JSON dataset and store the resulting report."""
    # Deliberately not async: FastAPI runs it in a worker thread, so a long
    # profile does not hold up other requests.
    try:
        # Check the declared size before reading, so oversized uploads are
        # rejected without pulling the whole body into memory.
        validate_upload(file.filename or "", file.size)
        content = file.file.read()
        df = load_dataset(file.filename or "", content)
    except DatasetTooLargeError as exc:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE, detail=str(exc)
        ) from exc
    except DatasetError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    report = build_report(file.filename or "", df)
    storage.save_report(report.model_dump())
    return report


@router.get("/{dataset_id}", summary="Fetch a stored report")
def get_dataset(dataset_id: str) -> Report:
    """Return a previously generated report by its ID."""
    report = storage.get_report(dataset_id)
    if report is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No report found with id {dataset_id!r}.",
        )
    return Report.model_validate(report)
