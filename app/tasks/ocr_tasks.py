"""
OCR processing tasks for asynchronous job execution.
Implements the main job processing orchestrator and file processing logic.
"""
import logging
import time
from typing import Dict, List, Optional
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.celery_app import celery_app, BaseTask
from app.core.config import settings
from app.models.job import Job, JobStatus
from app.models.file import File, FileStatus
from app.models.extracted_data import ExtractedData, ExtractionMethod
from app.models.credit_transaction import CreditTransaction, TransactionType
from app.models.api_key import APIKey
from app.models.user import User
from app.services.ocr_service import get_ocr_service, OCRError
from app.services.extraction_service import extraction_service

logger = logging.getLogger(__name__)

# Create synchronous database engine for Celery tasks
sync_engine = create_engine(
    settings.DATABASE_URL.replace("postgresql+asyncpg://", "postgresql://"),
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10
)


def get_sync_db() -> Session:
    """Get synchronous database session for Celery tasks"""
    return Session(sync_engine)


@celery_app.task(bind=True, base=BaseTask, name="app.tasks.ocr_tasks.process_job")
def process_job(self, job_id: int) -> dict:
    """
    Main orchestrator task for processing a job.
    Processes all files in the job sequentially.
    
    Args:
        job_id: ID of the job to process
        
    Returns:
        dict with processing results
    """
    db = get_sync_db()
    start_time = time.time()
    
    try:
        logger.info(f"Starting job processing for job_id={job_id}")
        
        # Get job
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            logger.error(f"Job {job_id} not found")
            return {"success": False, "error": "Job not found"}
        
        # Update job status to processing
        job.status = JobStatus.PROCESSING
        job.processed_files = 0
        db.commit()
        
        # Get all files for the job (ordered by ID for sequential processing)
        files = db.query(File).filter(File.job_id == job_id).order_by(File.id).all()
        
        if not files:
            logger.warning(f"No files found for job {job_id}")
            job.status = JobStatus.FAILED
            db.commit()
            return {"success": False, "error": "No files to process"}
        
        # Get keywords
        keywords = job.keywords or []
        if not keywords:
            logger.warning(f"No keywords set for job {job_id}")
            job.status = JobStatus.FAILED
            db.commit()
            return {"success": False, "error": "No extraction keywords set"}
        
        # Get regex patterns (optional)
        regex_patterns = job.regex_patterns or None
        
        # Get API keys for LLM extraction
        api_keys = db.query(APIKey).filter(APIKey.is_active == True).all()
        
        api_key_list = []
        for key in api_keys:
            from app.core.security import decrypt_secret
            api_key_list.append({
                "provider": key.provider,
                "api_key": decrypt_secret(key.api_key_encrypted),
                "endpoint_url": key.endpoint_url,
                "is_active": key.is_active
            })
        
        # Process each file sequentially
        total_files = len(files)
        processed_count = 0
        failed_count = 0
        processing_times = []
        
        for file in files:
            file_start_time = time.time()
            
            try:
                logger.info(f"Processing file {file.id}: {file.filename}")
                
                # Process single file
                result = process_single_file(
                    db=db,
                    file_id=file.id,
                    keywords=keywords,
                    regex_patterns=regex_patterns,
                    api_keys=api_key_list
                )
                
                if result["success"]:
                    processed_count += 1
                else:
                    failed_count += 1
                
                # Track processing time
                file_processing_time = time.time() - file_start_time
                processing_times.append(file_processing_time)
                
                # Update progress
                job.processed_files = processed_count + failed_count
                
                # Calculate ETA based on average processing time
                if processing_times:
                    avg_time = sum(processing_times) / len(processing_times)
                    remaining_files = total_files - (processed_count + failed_count)
                    eta_seconds = int(avg_time * remaining_files)
                    job.eta = eta_seconds
                
                db.commit()
                
                logger.info(
                    f"File {file.id} processed: success={result['success']}, "
                    f"time={file_processing_time:.2f}s, progress={job.processed_files}/{total_files}"
                )
                
            except Exception as e:
                logger.error(f"Error processing file {file.id}: {e}", exc_info=True)
                failed_count += 1
                
                # Mark file as failed
                file.status = FileStatus.FAILED
                file.error_message = str(e)
                
                # Update progress
                job.processed_files = processed_count + failed_count
                db.commit()
                
                # Continue processing remaining files (error isolation)
                continue
        
        # All files processed - update job status
        total_time = time.time() - start_time
        
        if failed_count == total_files:
            # All files failed
            job.status = JobStatus.FAILED
            job.eta = None
            logger.error(f"Job {job_id} failed: all {total_files} files failed")
        elif failed_count > 0:
            # Some files failed but some succeeded
            job.status = JobStatus.COMPLETED
            job.eta = None
            logger.warning(
                f"Job {job_id} completed with errors: "
                f"{processed_count} succeeded, {failed_count} failed"
            )
        else:
            # All files succeeded
            job.status = JobStatus.COMPLETED
            job.eta = None
            logger.info(f"Job {job_id} completed successfully: {processed_count} files processed")
        
        db.commit()
        
        # Deduct credits on job completion
        try:
            # Calculate total credits from all files
            total_credits = sum(f.credits_cost for f in files)
            
            # Get user and deduct credits
            user = db.query(User).filter(User.id == job.user_id).first()
            if user:
                # Deduct credits
                user.credits -= total_credits
                
                # Create transaction record
                transaction = CreditTransaction(
                    user_id=job.user_id,
                    job_id=job_id,
                    amount=-total_credits,
                    transaction_type=TransactionType.DEDUCTION,
                    balance_after=user.credits,
                    description=f"Job {job.job_name} processing"
                )
                db.add(transaction)
                db.commit()
                
                logger.info(f"Deducted {total_credits} credits from user {job.user_id} for job {job_id}")
        except Exception as e:
            logger.error(f"Failed to deduct credits for job {job_id}: {e}", exc_info=True)
            # Don't fail the job if credit deduction fails
        
        # Trigger export generation on job completion
        if job.status == JobStatus.COMPLETED:
            try:
                from app.tasks.export_tasks import generate_exports
                generate_exports.delay(job_id, job.user_id)
                logger.info(f"Triggered export generation for job {job_id}")
            except Exception as e:
                logger.error(f"Failed to trigger export generation for job {job_id}: {e}", exc_info=True)
                # Don't fail the job if export trigger fails
        
        # Trigger email notification on job completion (success or failure)
        if job.status in [JobStatus.COMPLETED, JobStatus.FAILED]:
            try:
                from app.tasks.notification_tasks import trigger_job_completion_email
                trigger_job_completion_email(job_id)
                logger.info(f"Triggered email notification for job {job_id}")
            except Exception as e:
                logger.error(f"Failed to trigger email notification for job {job_id}: {e}", exc_info=True)
                # Don't fail the job if email trigger fails
        
        return {
            "success": True,
            "job_id": job_id,
            "processed_files": processed_count,
            "failed_files": failed_count,
            "total_files": total_files,
            "total_time_seconds": total_time
        }
        
    except Exception as e:
        logger.error(f"Fatal error processing job {job_id}: {e}", exc_info=True)
        
        # Update job status to failed
        try:
            job = db.query(Job).filter(Job.id == job_id).first()
            if job:
                job.status = JobStatus.FAILED
                job.eta = None
                db.commit()
        except Exception as update_error:
            logger.error(f"Failed to update job status: {update_error}")
        
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


def process_single_file(
    db: Session,
    file_id: int,
    keywords: List[str],
    regex_patterns: Optional[Dict[str, List[str]]],
    api_keys: List[Dict]
) -> dict:
    """
    Process a single file: OCR → regex → LLM → store.
    
    Args:
        db: Database session
        file_id: ID of the file to process
        keywords: List of extraction keywords
        regex_patterns: Optional dict mapping field names to regex patterns
        api_keys: List of available API keys for LLM
        
    Returns:
        dict with processing result
    """
    try:
        # Get file
        file = db.query(File).filter(File.id == file_id).first()
        if not file:
            return {"success": False, "error": "File not found"}
        
        # Update file status to processing
        file.status = FileStatus.PROCESSING
        db.commit()
        
        # Step 1: Extract text using OCR
        logger.info(f"Extracting text from file {file_id}: {file.filename}")
        ocr_service = get_ocr_service()
        
        try:
            if file.file_type.value == "pdf":
                extracted_text = ocr_service.extract_text_from_pdf(file.file_path)
            else:  # jpg or png
                extracted_text = ocr_service.extract_text_from_image(file.file_path)
            
            if not extracted_text:
                raise OCRError("No text extracted from file")
            
            logger.info(f"Extracted {len(extracted_text)} characters from file {file_id}")
            
        except Exception as e:
            logger.error(f"OCR failed for file {file_id}: {e}")
            file.status = FileStatus.FAILED
            file.error_message = f"OCR extraction failed: {str(e)}"
            db.commit()
            return {"success": False, "error": str(e)}
        
        # Step 2: Apply regex extraction
        logger.info(f"Applying regex extraction for file {file_id}")
        regex_fields, regex_scores = extraction_service.apply_regex_extraction(
            extracted_text, keywords, regex_patterns
        )
        
        logger.info(f"Regex extracted {len(regex_fields)} fields from file {file_id}: {list(regex_fields.keys())}")
        
        # Step 3: Identify missing fields and use LLM
        missing_fields = [k for k in keywords if k not in regex_fields]
        llm_fields = {}
        llm_scores = {}
        
        if missing_fields and api_keys:
            logger.info(f"Using LLM to extract {len(missing_fields)} missing fields from file {file_id}")
            
            try:
                # Note: extraction_service methods are async, but we're in sync context
                # We need to run them in an event loop
                import asyncio
                
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                
                try:
                    llm_fields, llm_scores = loop.run_until_complete(
                        extraction_service.extract_with_llm(
                            extracted_text, keywords, missing_fields, api_keys
                        )
                    )
                    logger.info(f"LLM extracted {len(llm_fields)} fields from file {file_id}: {list(llm_fields.keys())}")
                finally:
                    loop.close()
                    
            except Exception as e:
                logger.warning(f"LLM extraction failed for file {file_id}: {e}")
                # Continue without LLM results
        
        # Step 4: Combine results
        all_fields = {**regex_fields, **llm_fields}
        all_scores = extraction_service.calculate_confidence_scores(
            regex_fields, regex_scores, llm_fields, llm_scores
        )
        
        # Determine extraction method
        if llm_fields:
            extraction_method = ExtractionMethod.LLM
        else:
            extraction_method = ExtractionMethod.REGEX
        
        # Step 5: Store extracted data
        # For PDFs, we store one record per page (simplified: store as single record)
        # In production, you might want to split by page
        logger.info(f"Storing extracted data for file {file_id}")
        
        extracted_data = ExtractedData(
            file_id=file_id,
            page_number=1,  # Simplified: treat as single page
            extracted_fields=all_fields,
            confidence_scores=all_scores,
            extraction_method=extraction_method
        )
        db.add(extracted_data)
        
        # Update file status to completed
        file.status = FileStatus.COMPLETED
        file.error_message = None
        db.commit()
        
        logger.info(f"Successfully processed file {file_id}: extracted {len(all_fields)} fields")
        
        return {
            "success": True,
            "file_id": file_id,
            "extracted_fields_count": len(all_fields),
            "extraction_method": extraction_method.value
        }
        
    except Exception as e:
        logger.error(f"Error processing file {file_id}: {e}", exc_info=True)
        
        # Update file status to failed
        try:
            file = db.query(File).filter(File.id == file_id).first()
            if file:
                file.status = FileStatus.FAILED
                file.error_message = str(e)
                db.commit()
        except Exception as update_error:
            logger.error(f"Failed to update file status: {update_error}")
        
        return {"success": False, "error": str(e)}
