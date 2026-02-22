"""
CRUD operations for Job model
"""
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from sqlalchemy.orm import selectinload
from app.models.job import Job, JobStatus
from app.models.file import File
from app.models.extracted_data import ExtractedData


async def create(
    db: AsyncSession,
    user_id: int,
    job_name: str
) -> Job:
    """Create a new job"""
    job = Job(
        user_id=user_id,
        job_name=job_name,
        status=JobStatus.CREATED,
        total_files=0,
        processed_files=0
    )
    db.add(job)
    await db.commit()
    await db.refresh(job)
    return job


async def get_by_id(
    db: AsyncSession,
    job_id: int,
    user_id: Optional[int] = None
) -> Optional[Job]:
    """
    Get job by ID with optional user authorization check.
    If user_id is provided, only return job if it belongs to that user.
    """
    query = select(Job).where(Job.id == job_id)
    
    if user_id is not None:
        query = query.where(Job.user_id == user_id)
    
    result = await db.execute(query)
    return result.scalar_one_or_none()


async def get_by_id_with_files(
    db: AsyncSession,
    job_id: int,
    user_id: Optional[int] = None
) -> Optional[Job]:
    """
    Get job by ID with files and extracted data loaded.
    If user_id is provided, only return job if it belongs to that user.
    """
    query = (
        select(Job)
        .options(
            selectinload(Job.files).selectinload(File.extracted_data)
        )
        .where(Job.id == job_id)
    )
    
    if user_id is not None:
        query = query.where(Job.user_id == user_id)
    
    result = await db.execute(query)
    return result.scalar_one_or_none()


async def get_user_jobs(
    db: AsyncSession,
    user_id: int,
    skip: int = 0,
    limit: int = 100
) -> List[Job]:
    """Get all jobs for a user"""
    query = (
        select(Job)
        .where(Job.user_id == user_id)
        .order_by(Job.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(query)
    return list(result.scalars().all())


async def update_status(
    db: AsyncSession,
    job_id: int,
    status: JobStatus
) -> Optional[Job]:
    """Update job status"""
    stmt = (
        update(Job)
        .where(Job.id == job_id)
        .values(status=status)
        .returning(Job)
    )
    result = await db.execute(stmt)
    await db.commit()
    return result.scalar_one_or_none()


async def update_progress(
    db: AsyncSession,
    job_id: int,
    processed_files: int,
    eta: Optional[int] = None
) -> Optional[Job]:
    """Update job progress"""
    values = {"processed_files": processed_files}
    if eta is not None:
        values["eta"] = eta
    
    stmt = (
        update(Job)
        .where(Job.id == job_id)
        .values(**values)
        .returning(Job)
    )
    result = await db.execute(stmt)
    await db.commit()
    return result.scalar_one_or_none()


async def update_keywords(
    db: AsyncSession,
    job_id: int,
    keywords: List[str]
) -> Optional[Job]:
    """Update job keywords"""
    stmt = (
        update(Job)
        .where(Job.id == job_id)
        .values(keywords=keywords)
        .returning(Job)
    )
    result = await db.execute(stmt)
    await db.commit()
    return result.scalar_one_or_none()


async def update_regex_patterns(
    db: AsyncSession,
    job_id: int,
    regex_patterns: dict
) -> Optional[Job]:
    """Update job regex patterns"""
    stmt = (
        update(Job)
        .where(Job.id == job_id)
        .values(regex_patterns=regex_patterns)
        .returning(Job)
    )
    result = await db.execute(stmt)
    await db.commit()
    return result.scalar_one_or_none()


async def update_total_files(
    db: AsyncSession,
    job_id: int,
    total_files: int
) -> Optional[Job]:
    """Update total files count"""
    stmt = (
        update(Job)
        .where(Job.id == job_id)
        .values(total_files=total_files)
        .returning(Job)
    )
    result = await db.execute(stmt)
    await db.commit()
    return result.scalar_one_or_none()


async def delete_job(
    db: AsyncSession,
    job_id: int,
    user_id: Optional[int] = None
) -> bool:
    """
    Delete job with cascade deletion of files and extracted data.
    If user_id is provided, only delete if job belongs to that user.
    """
    query = delete(Job).where(Job.id == job_id)
    
    if user_id is not None:
        query = query.where(Job.user_id == user_id)
    
    result = await db.execute(query)
    await db.commit()
    return result.rowcount > 0


# Synchronous versions for Celery tasks

from sqlalchemy.orm import Session as SyncSession


def get_by_id_sync(db: SyncSession, job_id: int) -> Optional[Job]:
    """
    Get job by ID (synchronous version for Celery tasks).
    
    Args:
        db: Synchronous database session
        job_id: ID of the job
        
    Returns:
        Job instance or None
    """
    result = db.execute(select(Job).where(Job.id == job_id))
    return result.scalar_one_or_none()
