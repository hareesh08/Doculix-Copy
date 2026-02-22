"""
CRUD operations for File model
"""
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from sqlalchemy.orm import selectinload
from app.models.file import File, FileStatus, FileType


async def create(
    db: AsyncSession,
    job_id: int,
    filename: str,
    file_path: str,
    file_type: FileType,
    page_count: int = 1,
    credits_cost: int = 1
) -> File:
    """Create a new file record"""
    file = File(
        job_id=job_id,
        filename=filename,
        file_path=file_path,
        file_type=file_type,
        page_count=page_count,
        credits_cost=credits_cost,
        status=FileStatus.UPLOADED
    )
    db.add(file)
    await db.commit()
    await db.refresh(file)
    return file


async def get_by_id(
    db: AsyncSession,
    file_id: int
) -> Optional[File]:
    """Get file by ID"""
    query = select(File).where(File.id == file_id)
    result = await db.execute(query)
    return result.scalar_one_or_none()


async def get_by_job(
    db: AsyncSession,
    job_id: int
) -> List[File]:
    """Get all files for a job"""
    query = (
        select(File)
        .where(File.job_id == job_id)
        .order_by(File.id)
    )
    result = await db.execute(query)
    return list(result.scalars().all())


async def get_by_job_with_extracted_data(
    db: AsyncSession,
    job_id: int
) -> List[File]:
    """Get all files for a job with extracted data loaded"""
    query = (
        select(File)
        .options(selectinload(File.extracted_data))
        .where(File.job_id == job_id)
        .order_by(File.id)
    )
    result = await db.execute(query)
    return list(result.scalars().all())


async def update_status(
    db: AsyncSession,
    file_id: int,
    status: FileStatus,
    error_message: Optional[str] = None
) -> Optional[File]:
    """Update file status"""
    values = {"status": status}
    if error_message is not None:
        values["error_message"] = error_message
    
    stmt = (
        update(File)
        .where(File.id == file_id)
        .values(**values)
        .returning(File)
    )
    result = await db.execute(stmt)
    await db.commit()
    return result.scalar_one_or_none()


async def count_by_job(
    db: AsyncSession,
    job_id: int
) -> int:
    """Count files for a job"""
    query = select(File).where(File.job_id == job_id)
    result = await db.execute(query)
    return len(list(result.scalars().all()))
