"""
Job service for managing job lifecycle
"""
import os
import logging
from typing import List, Optional
from pathlib import Path
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status, UploadFile
from PyPDF2 import PdfReader
from PIL import Image
from app.crud import job as job_crud
from app.crud import file as file_crud
from app.crud import system_config as system_config_crud
from app.models.job import Job, JobStatus
from app.models.file import File, FileType
from app.schemas.job import JobProgressResponse, ExtractedDataResponse
from app.services.workspace_service import WorkspaceService
from app.core.config import settings

logger = logging.getLogger(__name__)


class JobService:
    """Service for job management operations"""
    
    @staticmethod
    async def create_job(
        db: AsyncSession,
        user_id: int,
        job_name: str
    ) -> Job:
        """Create a new job"""
        job = await job_crud.create(
            db=db,
            user_id=user_id,
            job_name=job_name
        )
        return job
    
    @staticmethod
    async def get_job(
        db: AsyncSession,
        job_id: int,
        user_id: int
    ) -> Job:
        """Get job by ID with authorization check"""
        job = await job_crud.get_by_id(db=db, job_id=job_id, user_id=user_id)
        if not job:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job not found"
            )
        return job
    
    @staticmethod
    async def get_job_with_files(
        db: AsyncSession,
        job_id: int,
        user_id: int
    ) -> Job:
        """Get job with files and extracted data"""
        job = await job_crud.get_by_id_with_files(
            db=db,
            job_id=job_id,
            user_id=user_id
        )
        if not job:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job not found"
            )
        return job
    
    @staticmethod
    async def get_user_jobs(
        db: AsyncSession,
        user_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[Job]:
        """Get all jobs for a user"""
        jobs = await job_crud.get_user_jobs(
            db=db,
            user_id=user_id,
            skip=skip,
            limit=limit
        )
        return jobs
    
    @staticmethod
    async def set_keywords(
        db: AsyncSession,
        job_id: int,
        user_id: int,
        keywords: List[str]
    ) -> Job:
        """Set extraction keywords for a job"""
        # Verify job exists and belongs to user
        job = await JobService.get_job(db=db, job_id=job_id, user_id=user_id)
        
        # Update keywords
        updated_job = await job_crud.update_keywords(
            db=db,
            job_id=job_id,
            keywords=keywords
        )
        
        if not updated_job:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update keywords"
            )
        
        return updated_job
    
    @staticmethod
    async def set_regex_patterns(
        db: AsyncSession,
        job_id: int,
        user_id: int,
        regex_patterns: dict
    ) -> Job:
        """Set regex patterns for extraction"""
        # Verify job exists and belongs to user
        job = await JobService.get_job(db=db, job_id=job_id, user_id=user_id)
        
        # Update regex patterns
        updated_job = await job_crud.update_regex_patterns(
            db=db,
            job_id=job_id,
            regex_patterns=regex_patterns
        )
        
        if not updated_job:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update regex patterns"
            )
        
        return updated_job
    
    @staticmethod
    async def calculate_credits(
        files: List[File]
    ) -> int:
        """
        Calculate total credits required for a list of files.
        1 credit per page for PDFs, 1 credit per image.
        """
        total_credits = 0
        for file in files:
            if file.file_type == FileType.PDF:
                total_credits += file.page_count
            else:  # JPG or PNG
                total_credits += 1
        return total_credits
    
    @staticmethod
    async def start_job(
        db: AsyncSession,
        job_id: int,
        user_id: int
    ) -> Job:
        """
        Start job processing.
        Verifies credits and enqueues Celery task for asynchronous processing.
        """
        # Verify job exists and belongs to user
        job = await JobService.get_job(db=db, job_id=job_id, user_id=user_id)
        
        # Verify job has files
        if job.total_files == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot start job with no files"
            )
        
        # Verify job has keywords
        if not job.keywords or len(job.keywords) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot start job without extraction keywords"
            )
        
        # Verify job is in correct status
        if job.status not in [JobStatus.CREATED, JobStatus.READY]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot start job with status {job.status}"
            )
        
        # Get all files to calculate required credits
        files = await file_crud.get_by_job(db=db, job_id=job_id)
        required_credits = await JobService.calculate_credits(files)
        
        # Verify user has sufficient credits
        from app.services.credit_service import CreditService
        has_credits = await CreditService.check_sufficient_credits(
            db=db,
            user_id=user_id,
            required_credits=required_credits
        )
        
        if not has_credits:
            from app.crud.user import get_user_by_id
            user = await get_user_by_id(db, user_id)
            current_balance = user.credits if user else 0
            
            raise HTTPException(
                status_code=status.HTTP_402_PAYMENT_REQUIRED,
                detail=f"Insufficient credits. Required: {required_credits}, Available: {current_balance}"
            )
        
        # Update status to ready (will be changed to processing when Celery task starts)
        updated_job = await job_crud.update_status(
            db=db,
            job_id=job_id,
            status=JobStatus.READY
        )
        
        if not updated_job:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update job status"
            )
        
        # Enqueue Celery task for asynchronous processing
        from app.tasks.ocr_tasks import process_job
        task = process_job.delay(job_id)
        
        logger.info(
            f"Job {job_id} enqueued for processing. "
            f"Task ID: {task.id}, Required credits: {required_credits}"
        )
        
        return updated_job
    
    @staticmethod
    async def get_progress(
        db: AsyncSession,
        job_id: int,
        user_id: int
    ) -> JobProgressResponse:
        """Get job progress"""
        job = await JobService.get_job(db=db, job_id=job_id, user_id=user_id)
        
        # Get current file being processed (if any)
        current_file = None
        if job.status == JobStatus.PROCESSING:
            files = await file_crud.get_by_job(db=db, job_id=job_id)
            # Find first file that's processing
            for file in files:
                if file.status == "processing":
                    current_file = file.filename
                    break
        
        return JobProgressResponse(
            status=job.status,
            processed_files=job.processed_files,
            total_files=job.total_files,
            eta=job.eta,
            current_file=current_file
        )
    
    @staticmethod
    async def get_results(
        db: AsyncSession,
        job_id: int,
        user_id: int
    ) -> List[ExtractedDataResponse]:
        """Get extraction results for a job"""
        # Verify job exists and belongs to user
        job = await JobService.get_job_with_files(
            db=db,
            job_id=job_id,
            user_id=user_id
        )
        
        # Collect all extracted data from all files
        results = []
        for file in job.files:
            for extracted_data in file.extracted_data:
                results.append(ExtractedDataResponse(
                    id=extracted_data.id,
                    file_id=extracted_data.file_id,
                    page_number=extracted_data.page_number,
                    extracted_fields=extracted_data.extracted_fields,
                    confidence_scores=extracted_data.confidence_scores,
                    extraction_method=extracted_data.extraction_method.value,
                    created_at=extracted_data.created_at
                ))
        
        return results
    
    @staticmethod
    async def delete_job(
        db: AsyncSession,
        job_id: int,
        user_id: int
    ) -> bool:
        """Delete job with cascade deletion"""
        # Verify job exists and belongs to user
        await JobService.get_job(db=db, job_id=job_id, user_id=user_id)
        
        # Delete job (cascade will handle files and extracted data)
        deleted = await job_crud.delete_job(
            db=db,
            job_id=job_id,
            user_id=user_id
        )
        
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to delete job"
            )
        
        return True
    
    @staticmethod
    async def upload_files(
        db: AsyncSession,
        job_id: int,
        user_id: int,
        files: List[UploadFile]
    ) -> dict:
        """
        Upload files to a job with validation and storage.
        
        Validates:
        - File types (JPG, PNG, PDF only)
        - File count (max_files_per_job from system_config)
        - File integrity (corrupted files rejected)
        - Workspace storage quota
        
        Returns:
            dict with upload summary
        """
        # Verify job exists and belongs to user
        job = await JobService.get_job(db=db, job_id=job_id, user_id=user_id)
        
        # Verify job is in correct status
        if job.status not in [JobStatus.CREATED, JobStatus.UPLOADING]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot upload files to job with status {job.status}"
            )
        
        # Get max files per job from system config
        max_files_str = await system_config_crud.get_config_value(
            db, "max_files_per_job", default="250"
        )
        max_files_per_job = int(max_files_str)
        
        # Check file count limit
        current_file_count = await file_crud.count_by_job(db, job_id)
        if current_file_count + len(files) > max_files_per_job:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot upload {len(files)} files. Job already has {current_file_count} files. Maximum is {max_files_per_job} files per job."
            )
        
        # Update job status to uploading
        if job.status == JobStatus.CREATED:
            await job_crud.update_status(db, job_id, JobStatus.UPLOADING)
        
        uploaded_files = []
        total_credits = 0
        total_size = 0
        errors = []
        
        for upload_file in files:
            try:
                # Validate file type
                file_ext = Path(upload_file.filename).suffix.lower().lstrip('.')
                if file_ext not in ['jpg', 'jpeg', 'png', 'pdf']:
                    errors.append(f"{upload_file.filename}: Invalid file type. Only JPG, PNG, and PDF are allowed.")
                    continue
                
                # Normalize jpeg to jpg
                if file_ext == 'jpeg':
                    file_ext = 'jpg'
                
                file_type = FileType(file_ext)
                
                # Read file content for validation and storage
                content = await upload_file.read()
                file_size = len(content)
                total_size += file_size
                
                # Reset file pointer for reuse
                await upload_file.seek(0)
                
                # Validate file integrity and get page count
                page_count = 1
                try:
                    if file_type == FileType.PDF:
                        # Validate PDF and get page count
                        page_count = await JobService._validate_and_count_pdf_pages(content)
                    else:
                        # Validate image
                        await JobService._validate_image(content)
                except Exception as e:
                    errors.append(f"{upload_file.filename}: Corrupted or invalid file - {str(e)}")
                    continue
                
                # Calculate credits for this file
                credits_cost = page_count if file_type == FileType.PDF else 1
                total_credits += credits_cost
                
                # Check workspace storage quota before storing
                from app.crud.user import get_user_by_id
                user = await get_user_by_id(db, user_id)
                if not user:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail="User not found"
                    )
                
                available_space = user.workspace_storage_limit - user.workspace_storage_used
                if file_size > available_space:
                    errors.append(
                        f"{upload_file.filename}: Storage quota exceeded. "
                        f"Need {file_size} bytes, but only {available_space} bytes available."
                    )
                    continue
                
                # Store file in workspace
                file_path = WorkspaceService.get_file_path(user_id, f"job_{job_id}_{upload_file.filename}")
                
                # Save file to disk
                with open(file_path, "wb") as f:
                    f.write(content)
                
                # Update workspace storage
                await WorkspaceService.update_storage_used(db, user_id, file_size)
                
                # Create file record in database
                file_record = await file_crud.create(
                    db=db,
                    job_id=job_id,
                    filename=upload_file.filename,
                    file_path=file_path,
                    file_type=file_type,
                    page_count=page_count,
                    credits_cost=credits_cost
                )
                
                uploaded_files.append({
                    "filename": upload_file.filename,
                    "file_type": file_type.value,
                    "page_count": page_count,
                    "credits_cost": credits_cost,
                    "file_id": file_record.id
                })
                
                logger.info(
                    f"Uploaded file {upload_file.filename} to job {job_id}: "
                    f"{page_count} pages, {credits_cost} credits, {file_size} bytes"
                )
                
            except HTTPException:
                raise
            except Exception as e:
                logger.error(f"Error uploading file {upload_file.filename}: {e}")
                errors.append(f"{upload_file.filename}: Upload failed - {str(e)}")
        
        # Update job total_files count
        new_total = current_file_count + len(uploaded_files)
        await job_crud.update_total_files(db, job_id, new_total)
        
        # Update job status to ready if files were uploaded
        if len(uploaded_files) > 0:
            await job_crud.update_status(db, job_id, JobStatus.READY)
        
        return {
            "message": f"Successfully uploaded {len(uploaded_files)} of {len(files)} files",
            "uploaded_files": uploaded_files,
            "total_credits_required": total_credits,
            "total_size_bytes": total_size,
            "errors": errors if errors else None
        }
    
    @staticmethod
    async def _validate_and_count_pdf_pages(content: bytes) -> int:
        """
        Validate PDF file and count pages.
        
        Args:
            content: PDF file content as bytes
            
        Returns:
            Number of pages in PDF
            
        Raises:
            ValueError: If PDF is corrupted or invalid
        """
        try:
            # Write to temporary file for PyPDF2
            import tempfile
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                tmp_file.write(content)
                tmp_path = tmp_file.name
            
            try:
                reader = PdfReader(tmp_path)
                page_count = len(reader.pages)
                
                if page_count == 0:
                    raise ValueError("PDF has 0 pages")
                
                return page_count
            finally:
                # Clean up temp file
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)
                    
        except Exception as e:
            raise ValueError(f"Invalid or corrupted PDF: {str(e)}")
    
    @staticmethod
    async def _validate_image(content: bytes) -> None:
        """
        Validate image file.
        
        Args:
            content: Image file content as bytes
            
        Raises:
            ValueError: If image is corrupted or invalid
        """
        try:
            from io import BytesIO
            image = Image.open(BytesIO(content))
            # Verify image by loading it
            image.verify()
        except Exception as e:
            raise ValueError(f"Invalid or corrupted image: {str(e)}")
