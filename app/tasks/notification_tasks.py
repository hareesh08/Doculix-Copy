"""
Notification tasks for sending emails asynchronously.
Implements retry logic and error handling for email delivery.
"""
import logging
import asyncio
from typing import Optional
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.celery_app import celery_app, BaseTask
from app.core.config import settings
from app.models.job import Job
from app.models.user import User
from app.services.email_service import email_service

logger = logging.getLogger(__name__)

# Create synchronous database engine for Celery tasks
# Handle different database types
db_url = settings.DATABASE_URL.replace("postgresql+asyncpg://", "postgresql://")

# SQLite doesn't support pool_size and max_overflow
if "sqlite" in db_url:
    sync_engine = create_engine(db_url, pool_pre_ping=True)
else:
    sync_engine = create_engine(
        db_url,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10
    )


def get_sync_db() -> Session:
    """Get synchronous database session for Celery tasks"""
    return Session(sync_engine)


@celery_app.task(
    bind=True,
    base=BaseTask,
    name="app.tasks.notification_tasks.send_job_completion_email",
    max_retries=3,
    default_retry_delay=60  # Retry after 60 seconds
)
def send_job_completion_email(
    self,
    job_id: int,
    user_email: str,
    job_name: str,
    status: str,
    download_links: Optional[dict] = None
) -> dict:
    """
    Send email notification when job completes.
    Implements retry logic with max 3 retries.
    
    Args:
        job_id: ID of the completed job
        user_email: Email address to send notification to
        job_name: Name of the job
        status: Job status (completed/failed)
        download_links: Optional dict with download URLs
        
    Returns:
        dict with send result
    """
    db = get_sync_db()
    
    try:
        logger.info(f"Sending job completion email for job {job_id} to {user_email}")
        
        # Create email content
        html_body, text_body = email_service.create_job_completion_email(
            job_name=job_name,
            status=status,
            download_links=download_links or {}
        )
        
        # Send email (run async function in sync context)
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            success = loop.run_until_complete(
                email_service.send_email(
                    db=db,
                    to_email=user_email,
                    subject=f"Job '{job_name}' - {status.upper()}",
                    html_body=html_body,
                    text_body=text_body
                )
            )
        finally:
            loop.close()
        
        if success:
            logger.info(f"Successfully sent job completion email for job {job_id}")
            return {
                "success": True,
                "job_id": job_id,
                "email": user_email
            }
        else:
            # Email sending failed (likely SMTP not configured)
            # Don't retry if SMTP is not configured
            logger.warning(f"Email not sent for job {job_id} (SMTP not configured or failed)")
            return {
                "success": False,
                "job_id": job_id,
                "email": user_email,
                "error": "SMTP not configured or email sending failed"
            }
    
    except Exception as e:
        logger.error(f"Error sending job completion email for job {job_id}: {e}", exc_info=True)
        
        # Retry on transient errors
        try:
            # Check if this is a retryable error
            if "connection" in str(e).lower() or "timeout" in str(e).lower():
                logger.info(f"Retrying email send for job {job_id} (attempt {self.request.retries + 1}/3)")
                raise self.retry(exc=e)
            else:
                # Non-retryable error, log and return failure
                logger.error(f"Non-retryable error sending email for job {job_id}: {e}")
                return {
                    "success": False,
                    "job_id": job_id,
                    "email": user_email,
                    "error": str(e)
                }
        except self.MaxRetriesExceededError:
            logger.error(f"Max retries exceeded for job {job_id} email notification")
            return {
                "success": False,
                "job_id": job_id,
                "email": user_email,
                "error": "Max retries exceeded"
            }
    
    finally:
        db.close()


def trigger_job_completion_email(job_id: int) -> None:
    """
    Helper function to trigger job completion email.
    Called from job processing task.
    
    Args:
        job_id: ID of the completed job
    """
    db = get_sync_db()
    
    try:
        # Get job and user details
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            logger.error(f"Job {job_id} not found for email notification")
            return
        
        user = db.query(User).filter(User.id == job.user_id).first()
        if not user:
            logger.error(f"User {job.user_id} not found for job {job_id} email notification")
            return
        
        # Prepare download links if job completed successfully
        download_links = None
        if job.status.value == "completed":
            # Construct download URLs
            # Note: These should be actual URLs accessible by the user
            base_url = settings.API_V1_STR
            download_links = {
                "excel": f"{base_url}/jobs/{job_id}/export?format=excel",
                "csv": f"{base_url}/jobs/{job_id}/export?format=csv"
            }
        
        # Enqueue email task
        send_job_completion_email.delay(
            job_id=job_id,
            user_email=user.email,
            job_name=job.job_name,
            status=job.status.value,
            download_links=download_links
        )
        
        logger.info(f"Enqueued job completion email for job {job_id}")
        
    except Exception as e:
        logger.error(f"Failed to trigger job completion email for job {job_id}: {e}", exc_info=True)
        # Don't raise - email failure should not affect job processing
    
    finally:
        db.close()
