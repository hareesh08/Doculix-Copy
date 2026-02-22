from celery import Celery, Task
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

# Create Celery app
celery_app = Celery(
    "ocr_processing",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

# Celery configuration
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,  # 1 hour hard limit
    task_soft_time_limit=3300,  # 55 minutes soft limit
    worker_prefetch_multiplier=1,  # Process one task at a time
    worker_max_tasks_per_child=50,  # Restart worker after 50 tasks
    task_acks_late=True,  # Acknowledge task after completion
    task_reject_on_worker_lost=True,
    broker_connection_retry_on_startup=True,
)

# Task routes configuration
celery_app.conf.task_routes = {
    "app.tasks.ocr_tasks.*": {"queue": "ocr"},
    "app.tasks.export_tasks.*": {"queue": "export"},
    "app.tasks.notification_tasks.*": {"queue": "notifications"},
}


class BaseTask(Task):
    """Base task class with error handling and retry logic"""
    
    autoretry_for = (Exception,)
    retry_kwargs = {"max_retries": 3}
    retry_backoff = True
    retry_backoff_max = 600  # 10 minutes
    retry_jitter = True
    
    def on_failure(self, exc, task_id, args, kwargs, einfo):
        """Log task failure"""
        logger.error(
            f"Task {self.name} failed: {exc}",
            extra={
                "task_id": task_id,
                "args": args,
                "kwargs": kwargs,
                "exception": str(exc),
                "traceback": str(einfo),
            }
        )
    
    def on_retry(self, exc, task_id, args, kwargs, einfo):
        """Log task retry"""
        logger.warning(
            f"Task {self.name} retrying: {exc}",
            extra={
                "task_id": task_id,
                "args": args,
                "kwargs": kwargs,
                "exception": str(exc),
            }
        )
    
    def on_success(self, retval, task_id, args, kwargs):
        """Log task success"""
        logger.info(
            f"Task {self.name} completed successfully",
            extra={
                "task_id": task_id,
                "args": args,
                "kwargs": kwargs,
            }
        )


# Set default task base class
celery_app.Task = BaseTask
