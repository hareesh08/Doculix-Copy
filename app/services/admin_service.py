"""
Admin service for dashboard metrics and monitoring.
"""
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
import psutil
import logging

from app.models.job import Job, JobStatus
from app.models.api_key import APIKey, APIProvider
from app.crud import credit_transaction, billing_record, api_key as api_key_crud
from app.celery_app import celery_app

logger = logging.getLogger(__name__)


class AdminService:
    """Service for admin dashboard and monitoring operations"""
    
    @staticmethod
    async def get_dashboard_metrics(
        db: AsyncSession,
        billing_period_days: int = 30
    ) -> Dict[str, Any]:
        """
        Get comprehensive dashboard metrics.
        
        Args:
            db: Database session
            billing_period_days: Number of days for billing period (default: 30)
            
        Returns:
            Dictionary containing dashboard metrics
        """
        # Calculate billing period dates
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=billing_period_days)
        
        # Get all metrics
        active_jobs = await AdminService.get_active_jobs_count(db)
        queue_status = await AdminService.get_queue_status()
        resource_usage = await AdminService.get_resource_usage()
        credits_consumed = await AdminService.calculate_credits_consumed(
            db, start_date, end_date
        )
        revenue = await AdminService.calculate_revenue(db, start_date, end_date)
        
        return {
            "active_jobs": active_jobs,
            "queue_status": queue_status,
            "resource_usage": resource_usage,
            "total_credits_consumed": credits_consumed,
            "total_revenue": float(revenue),
            "billing_period_days": billing_period_days,
            "billing_period_start": start_date.isoformat(),
            "billing_period_end": end_date.isoformat()
        }
    
    @staticmethod
    async def get_active_jobs_count(db: AsyncSession) -> int:
        """
        Get count of jobs with status="processing".
        
        Args:
            db: Database session
            
        Returns:
            Count of active jobs
        """
        result = await db.execute(
            select(func.count(Job.id)).where(Job.status == JobStatus.PROCESSING)
        )
        return result.scalar() or 0
    
    @staticmethod
    async def get_queue_status() -> Dict[str, Any]:
        """
        Get Celery queue status using inspect.
        
        Returns:
            Dictionary with pending_jobs and active_workers counts
        """
        try:
            # Get Celery inspector
            inspector = celery_app.control.inspect()
            
            # Get active tasks across all workers
            active_tasks = inspector.active()
            active_count = 0
            if active_tasks:
                for worker_tasks in active_tasks.values():
                    active_count += len(worker_tasks)
            
            # Get reserved (pending) tasks
            reserved_tasks = inspector.reserved()
            reserved_count = 0
            if reserved_tasks:
                for worker_tasks in reserved_tasks.values():
                    reserved_count += len(worker_tasks)
            
            # Get scheduled tasks
            scheduled_tasks = inspector.scheduled()
            scheduled_count = 0
            if scheduled_tasks:
                for worker_tasks in scheduled_tasks.values():
                    scheduled_count += len(worker_tasks)
            
            # Total pending = reserved + scheduled
            pending_jobs = reserved_count + scheduled_count
            
            # Get active workers
            stats = inspector.stats()
            active_workers = len(stats) if stats else 0
            
            return {
                "pending_jobs": pending_jobs,
                "active_workers": active_workers,
                "active_tasks": active_count
            }
        except Exception as e:
            logger.error(f"Failed to get queue status: {e}")
            return {
                "pending_jobs": 0,
                "active_workers": 0,
                "active_tasks": 0,
                "error": "Failed to connect to Celery workers"
            }
    
    @staticmethod
    async def get_resource_usage() -> Dict[str, float]:
        """
        Get current system resource usage using psutil.
        
        Returns:
            Dictionary with CPU%, memory%, and disk% usage
        """
        try:
            # Get CPU usage (average over 1 second)
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Get memory usage
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            
            # Get disk usage for current directory
            disk = psutil.disk_usage('.')
            disk_percent = disk.percent
            
            # Log warning if any resource exceeds 80%
            if cpu_percent > 80:
                logger.warning(f"High CPU usage: {cpu_percent}%")
            if memory_percent > 80:
                logger.warning(f"High memory usage: {memory_percent}%")
            if disk_percent > 80:
                logger.warning(f"High disk usage: {disk_percent}%")
            
            return {
                "cpu_percent": round(cpu_percent, 2),
                "memory_percent": round(memory_percent, 2),
                "disk_percent": round(disk_percent, 2)
            }
        except Exception as e:
            logger.error(f"Failed to get resource usage: {e}")
            return {
                "cpu_percent": 0.0,
                "memory_percent": 0.0,
                "disk_percent": 0.0,
                "error": "Failed to retrieve resource metrics"
            }
    
    @staticmethod
    async def calculate_credits_consumed(
        db: AsyncSession,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> int:
        """
        Calculate total credits consumed (sum of negative transactions) in a period.
        
        Args:
            db: Database session
            start_date: Optional start date for filtering
            end_date: Optional end date for filtering
            
        Returns:
            Total credits consumed (absolute value)
        """
        return await credit_transaction.get_total_credits_consumed(
            db=db,
            start_date=start_date,
            end_date=end_date
        )
    
    @staticmethod
    async def calculate_revenue(
        db: AsyncSession,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Decimal:
        """
        Calculate total revenue from completed billing records in a period.
        
        Args:
            db: Database session
            start_date: Optional start date for filtering
            end_date: Optional end date for filtering
            
        Returns:
            Total revenue as Decimal
        """
        return await billing_record.calculate_total_revenue(
            db=db,
            start_date=start_date,
            end_date=end_date
        )
    
    # API Key Management Methods
    
    @staticmethod
    async def add_api_key(
        db: AsyncSession,
        name: str,
        provider: APIProvider,
        api_key: str,
        endpoint_url: Optional[str] = None
    ) -> APIKey:
        """
        Add a new API key with validation.
        
        Args:
            db: Database session
            name: Name/description of the API key
            provider: Provider type (openai, anthropic, custom)
            api_key: The actual API key
            endpoint_url: Custom endpoint URL (for custom providers)
            
        Returns:
            Created APIKey instance
            
        Raises:
            ValueError: If API key validation fails
        """
        # Validate the API key before storing
        is_valid = await api_key_crud.validate_api_key(
            provider=provider,
            api_key=api_key,
            endpoint_url=endpoint_url
        )
        
        if not is_valid:
            raise ValueError(f"Failed to validate {provider} API key")
        
        # Create the API key with encryption
        return await api_key_crud.create(
            db=db,
            name=name,
            provider=provider,
            api_key=api_key,
            endpoint_url=endpoint_url,
            is_active=True
        )
    
    @staticmethod
    async def list_api_keys(db: AsyncSession) -> List[Dict[str, Any]]:
        """
        List all API keys without exposing encrypted key values.
        
        Args:
            db: Database session
            
        Returns:
            List of API key information (without encrypted keys)
        """
        keys = await api_key_crud.get_all(db)
        
        return [
            {
                "id": key.id,
                "name": key.name,
                "provider": key.provider.value,
                "endpoint_url": key.endpoint_url,
                "is_active": key.is_active,
                "created_at": key.created_at.isoformat()
            }
            for key in keys
        ]
    
    @staticmethod
    async def delete_api_key(db: AsyncSession, key_id: int) -> bool:
        """
        Delete an API key.
        
        Args:
            db: Database session
            key_id: ID of the API key to delete
            
        Returns:
            True if deleted, False if not found
        """
        return await api_key_crud.delete(db=db, api_key_id=key_id)
