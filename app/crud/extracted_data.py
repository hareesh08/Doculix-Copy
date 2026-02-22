"""
CRUD operations for extracted_data table.
"""
from typing import List, Optional, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.extracted_data import ExtractedData, ExtractionMethod
from app.models.file import File


async def create(
    db: AsyncSession,
    file_id: int,
    page_number: int,
    extracted_fields: Dict[str, str],
    confidence_scores: Dict[str, float],
    extraction_method: ExtractionMethod
) -> ExtractedData:
    """
    Create a new extracted_data record.
    
    Args:
        db: Database session
        file_id: ID of the file
        page_number: Page number in the file
        extracted_fields: Dictionary of extracted field names and values (stored as JSONB)
        confidence_scores: Dictionary of field names and confidence scores (stored as JSONB)
        extraction_method: Method used for extraction (regex or llm)
        
    Returns:
        Created ExtractedData instance
    """
    extracted_data = ExtractedData(
        file_id=file_id,
        page_number=page_number,
        extracted_fields=extracted_fields,
        confidence_scores=confidence_scores,
        extraction_method=extraction_method
    )
    
    db.add(extracted_data)
    await db.commit()
    await db.refresh(extracted_data)
    
    return extracted_data


async def get_by_id(db: AsyncSession, extracted_data_id: int) -> Optional[ExtractedData]:
    """
    Get extracted_data by ID.
    
    Args:
        db: Database session
        extracted_data_id: ID of the extracted_data record
        
    Returns:
        ExtractedData instance or None
    """
    result = await db.execute(
        select(ExtractedData).where(ExtractedData.id == extracted_data_id)
    )
    return result.scalar_one_or_none()


async def get_by_file(db: AsyncSession, file_id: int) -> List[ExtractedData]:
    """
    Get all extracted_data records for a specific file.
    
    Args:
        db: Database session
        file_id: ID of the file
        
    Returns:
        List of ExtractedData instances
    """
    result = await db.execute(
        select(ExtractedData)
        .where(ExtractedData.file_id == file_id)
        .order_by(ExtractedData.page_number)
    )
    return result.scalars().all()


async def get_by_job(db: AsyncSession, job_id: int) -> List[ExtractedData]:
    """
    Get all extracted_data records for all files in a job.
    
    Args:
        db: Database session
        job_id: ID of the job
        
    Returns:
        List of ExtractedData instances with file information
    """
    result = await db.execute(
        select(ExtractedData)
        .join(File, ExtractedData.file_id == File.id)
        .where(File.job_id == job_id)
        .options(selectinload(ExtractedData.file))
        .order_by(File.id, ExtractedData.page_number)
    )
    return result.scalars().all()


async def delete(db: AsyncSession, extracted_data_id: int) -> bool:
    """
    Delete an extracted_data record.
    
    Args:
        db: Database session
        extracted_data_id: ID of the extracted_data record
        
    Returns:
        True if deleted, False if not found
    """
    extracted_data = await get_by_id(db, extracted_data_id)
    if not extracted_data:
        return False
    
    await db.delete(extracted_data)
    await db.commit()
    
    return True


async def delete_by_file(db: AsyncSession, file_id: int) -> int:
    """
    Delete all extracted_data records for a file.
    
    Args:
        db: Database session
        file_id: ID of the file
        
    Returns:
        Number of records deleted
    """
    result = await db.execute(
        select(ExtractedData).where(ExtractedData.file_id == file_id)
    )
    records = result.scalars().all()
    
    count = len(records)
    for record in records:
        await db.delete(record)
    
    await db.commit()
    
    return count


# Synchronous versions for Celery tasks

from sqlalchemy.orm import Session as SyncSession


def get_by_job_sync(db: SyncSession, job_id: int) -> List[ExtractedData]:
    """
    Get all extracted_data records for all files in a job (synchronous version).
    
    Args:
        db: Synchronous database session
        job_id: ID of the job
        
    Returns:
        List of ExtractedData instances with file information
    """
    result = db.execute(
        select(ExtractedData)
        .join(File, ExtractedData.file_id == File.id)
        .where(File.job_id == job_id)
        .options(selectinload(ExtractedData.file))
        .order_by(File.id, ExtractedData.page_number)
    )
    return result.scalars().all()
