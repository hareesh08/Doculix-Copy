"""
Celery tasks for export generation.
"""
from pathlib import Path
from celery import Task
from sqlalchemy.orm import Session

from app.celery_app import celery_app
from app.core.database import SessionLocal
from app.crud import extracted_data as extracted_data_crud
from app.services.export_service import ExportService
from app.crud import job as job_crud


class ExportTask(Task):
    """Base task with database session management"""
    
    def on_failure(self, exc, task_id, args, kwargs, einfo):
        """Log task failure"""
        print(f"Export task {task_id} failed: {exc}")


def get_sync_db() -> Session:
    """Get synchronous database session for Celery tasks"""
    return SessionLocal()


@celery_app.task(bind=True, base=ExportTask, name="app.tasks.export_tasks.generate_excel_export")
def generate_excel_export(self, job_id: int, user_id: int) -> dict:
    """
    Generate Excel export for a job.
    
    Args:
        job_id: ID of the job
        user_id: ID of the user
        
    Returns:
        Dict with status and file path
    """
    db = get_sync_db()
    
    try:
        # Get extracted data for the job
        extracted_data_list = extracted_data_crud.get_by_job_sync(db, job_id)
        
        # Get job details for naming
        job = job_crud.get_by_id_sync(db, job_id)
        job_name = job.job_name if job else f"Job_{job_id}"
        
        # Get export path
        excel_path, _ = ExportService.get_export_paths(job_id, user_id)
        
        # Generate Excel file
        ExportService.generate_excel(
            extracted_data_list=extracted_data_list,
            output_path=excel_path,
            job_name=job_name
        )
        
        return {
            "status": "success",
            "file_path": str(excel_path),
            "job_id": job_id
        }
        
    except Exception as e:
        print(f"Error generating Excel export for job {job_id}: {e}")
        return {
            "status": "error",
            "error": str(e),
            "job_id": job_id
        }
    finally:
        db.close()


@celery_app.task(bind=True, base=ExportTask, name="app.tasks.export_tasks.generate_csv_export")
def generate_csv_export(self, job_id: int, user_id: int) -> dict:
    """
    Generate CSV export for a job.
    
    Args:
        job_id: ID of the job
        user_id: ID of the user
        
    Returns:
        Dict with status and file path
    """
    db = get_sync_db()
    
    try:
        # Get extracted data for the job
        extracted_data_list = extracted_data_crud.get_by_job_sync(db, job_id)
        
        # Get job details for naming
        job = job_crud.get_by_id_sync(db, job_id)
        job_name = job.job_name if job else f"Job_{job_id}"
        
        # Get export path
        _, csv_path = ExportService.get_export_paths(job_id, user_id)
        
        # Generate CSV file
        ExportService.generate_csv(
            extracted_data_list=extracted_data_list,
            output_path=csv_path,
            job_name=job_name
        )
        
        return {
            "status": "success",
            "file_path": str(csv_path),
            "job_id": job_id
        }
        
    except Exception as e:
        print(f"Error generating CSV export for job {job_id}: {e}")
        return {
            "status": "error",
            "error": str(e),
            "job_id": job_id
        }
    finally:
        db.close()


@celery_app.task(bind=True, base=ExportTask, name="app.tasks.export_tasks.generate_exports")
def generate_exports(self, job_id: int, user_id: int) -> dict:
    """
    Generate both Excel and CSV exports for a job.
    
    This task is triggered automatically when a job completes.
    
    Args:
        job_id: ID of the job
        user_id: ID of the user
        
    Returns:
        Dict with status and file paths
    """
    try:
        # Generate both exports
        excel_result = generate_excel_export(job_id, user_id)
        csv_result = generate_csv_export(job_id, user_id)
        
        return {
            "status": "success",
            "job_id": job_id,
            "excel": excel_result,
            "csv": csv_result
        }
        
    except Exception as e:
        print(f"Error generating exports for job {job_id}: {e}")
        return {
            "status": "error",
            "error": str(e),
            "job_id": job_id
        }
