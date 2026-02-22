"""
Jobs API endpoints
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_db, get_current_user
from app.models.user import User
from app.models.job import JobStatus
from app.services.job_service import JobService
from app.schemas.job import (
    CreateJobRequest,
    SetKeywordsRequest,
    SetRegexPatternsRequest,
    JobResponse,
    JobDetailResponse,
    JobProgressResponse,
    JobListResponse,
    ExtractedDataResponse,
    ExportLinksResponse
)

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.get("", response_model=JobListResponse)
async def list_jobs(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List all jobs for the current user.
    
    Returns jobs ordered by creation date (newest first).
    """
    jobs = await JobService.get_user_jobs(
        db=db,
        user_id=current_user.id,
        skip=skip,
        limit=limit
    )
    
    return JobListResponse(
        jobs=[JobResponse.model_validate(job) for job in jobs],
        total=len(jobs)
    )


@router.post("", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
async def create_job(
    request: CreateJobRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new job.
    
    The job is created in 'created' status. Files can then be uploaded,
    keywords set, and the job started for processing.
    """
    job = await JobService.create_job(
        db=db,
        user_id=current_user.id,
        job_name=request.job_name
    )
    
    return JobResponse.model_validate(job)


@router.get("/{job_id}", response_model=JobDetailResponse)
async def get_job(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get detailed information about a specific job.
    
    Returns job details including all files and their status.
    """
    job = await JobService.get_job_with_files(
        db=db,
        job_id=job_id,
        user_id=current_user.id
    )
    
    return JobDetailResponse.model_validate(job)


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_job(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a job.
    
    This will cascade delete all associated files and extracted data.
    """
    await JobService.delete_job(
        db=db,
        job_id=job_id,
        user_id=current_user.id
    )
    
    return None


@router.post("/{job_id}/keywords", response_model=JobResponse)
async def set_keywords(
    job_id: int,
    request: SetKeywordsRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Set extraction keywords for a job.
    
    Keywords define which fields to extract from documents.
    Common keywords: invoice_no, date, total, amount, customer_name, etc.
    """
    job = await JobService.set_keywords(
        db=db,
        job_id=job_id,
        user_id=current_user.id,
        keywords=request.keywords
    )
    
    return JobResponse.model_validate(job)


@router.post("/{job_id}/start", response_model=JobResponse)
async def start_job(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Start job processing.
    
    Prerequisites:
    - Job must have files uploaded
    - Job must have keywords set
    - User must have sufficient credits
    
    The job will be enqueued for asynchronous processing.
    Full implementation with credit verification and Celery task enqueueing
    will be completed in Task 12.
    """
    job = await JobService.start_job(
        db=db,
        job_id=job_id,
        user_id=current_user.id
    )
    
    return JobResponse.model_validate(job)


@router.get("/{job_id}/progress", response_model=JobProgressResponse)
async def get_progress(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get job processing progress.
    
    Returns:
    - Current status
    - Number of files processed
    - Total number of files
    - Estimated time to completion (ETA) in seconds
    - Current file being processed (if any)
    """
    progress = await JobService.get_progress(
        db=db,
        job_id=job_id,
        user_id=current_user.id
    )
    
    return progress


@router.get("/{job_id}/results", response_model=List[ExtractedDataResponse])
async def get_results(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get extraction results for a completed job.
    
    Returns all extracted data from all files in the job.
    Each result includes:
    - Extracted fields (key-value pairs)
    - Confidence scores
    - Extraction method (regex or LLM)
    - Page number
    """
    results = await JobService.get_results(
        db=db,
        job_id=job_id,
        user_id=current_user.id
    )
    
    return results


@router.get("/{job_id}/export", response_model=ExportLinksResponse)
async def get_export_links(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get download links for Excel and CSV exports.
    
    Returns URLs for downloading the generated export files.
    Exports are automatically generated when a job completes.
    """
    # Verify job exists and belongs to user
    job = await JobService.get_job(
        db=db,
        job_id=job_id,
        user_id=current_user.id
    )
    
    # Check if job is completed
    if job.status != JobStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Exports are only available for completed jobs"
        )
    
    # Get export URLs
    from app.services.export_service import ExportService
    excel_url, csv_url = ExportService.get_export_urls(job_id, current_user.id)
    
    if not excel_url or not csv_url:
        # Exports not yet generated, trigger generation
        from app.tasks.export_tasks import generate_exports
        generate_exports.delay(job_id, current_user.id)
        
        raise HTTPException(
            status_code=status.HTTP_202_ACCEPTED,
            detail="Exports are being generated. Please try again in a few moments."
        )
    
    return ExportLinksResponse(
        excel_url=excel_url,
        csv_url=csv_url
    )


@router.post("/{job_id}/upload")
async def upload_files(
    job_id: int,
    files: List[UploadFile] = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Upload files to a job.
    
    Accepts multiple files (JPG, PNG, PDF).
    Validates file types, count limits, integrity, and storage quota.
    Calculates credits based on page count (PDF) or image count.
    
    Returns upload summary with credits required.
    """
    result = await JobService.upload_files(
        db=db,
        job_id=job_id,
        user_id=current_user.id,
        files=files
    )
    
    return result



@router.get("/{job_id}/download/excel")
async def download_excel(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Download Excel export file for a job.
    """
    from fastapi.responses import FileResponse
    from pathlib import Path
    from app.services.export_service import ExportService
    
    # Verify job exists and belongs to user
    job = await JobService.get_job(
        db=db,
        job_id=job_id,
        user_id=current_user.id
    )
    
    # Check if job is completed
    if job.status != JobStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Exports are only available for completed jobs"
        )
    
    # Get export path
    excel_path, _ = ExportService.get_export_paths(job_id, current_user.id)
    
    if not excel_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Excel export file not found. Please request export generation first."
        )
    
    return FileResponse(
        path=str(excel_path),
        filename=f"{job.job_name}_export.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )


@router.get("/{job_id}/download/csv")
async def download_csv(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Download CSV export file for a job.
    """
    from fastapi.responses import FileResponse
    from pathlib import Path
    from app.services.export_service import ExportService
    
    # Verify job exists and belongs to user
    job = await JobService.get_job(
        db=db,
        job_id=job_id,
        user_id=current_user.id
    )
    
    # Check if job is completed
    if job.status != JobStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Exports are only available for completed jobs"
        )
    
    # Get export path
    _, csv_path = ExportService.get_export_paths(job_id, current_user.id)
    
    if not csv_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="CSV export file not found. Please request export generation first."
        )
    
    return FileResponse(
        path=str(csv_path),
        filename=f"{job.job_name}_export.csv",
        media_type="text/csv"
    )
