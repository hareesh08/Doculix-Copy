"""
Admin API endpoints for dashboard and monitoring.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any, List
from pydantic import BaseModel, Field

from app.core.deps import get_db, get_current_admin
from app.models.user import User
from app.models.api_key import APIProvider
from app.services.admin_service import AdminService

router = APIRouter(prefix="/admin", tags=["admin"])


# Response Models
class QueueStatus(BaseModel):
    """Queue status information"""
    pending_jobs: int = Field(..., description="Number of pending jobs in queue")
    active_workers: int = Field(..., description="Number of active Celery workers")
    active_tasks: int = Field(..., description="Number of currently executing tasks")
    error: str | None = Field(None, description="Error message if queue status unavailable")


class ResourceUsage(BaseModel):
    """System resource usage metrics"""
    cpu_percent: float = Field(..., description="CPU usage percentage")
    memory_percent: float = Field(..., description="Memory usage percentage")
    disk_percent: float = Field(..., description="Disk usage percentage")
    error: str | None = Field(None, description="Error message if metrics unavailable")


class DashboardResponse(BaseModel):
    """Dashboard metrics response"""
    active_jobs: int = Field(..., description="Count of jobs with status='processing'")
    queue_status: QueueStatus = Field(..., description="Celery queue status")
    resource_usage: ResourceUsage = Field(..., description="System resource usage")
    total_credits_consumed: int = Field(..., description="Total credits consumed in billing period")
    total_revenue: float = Field(..., description="Total revenue in billing period")
    billing_period_days: int = Field(..., description="Number of days in billing period")
    billing_period_start: str = Field(..., description="Start of billing period (ISO format)")
    billing_period_end: str = Field(..., description="End of billing period (ISO format)")


@router.get(
    "/dashboard",
    response_model=DashboardResponse,
    summary="Get dashboard metrics",
    description="Get comprehensive dashboard metrics including active jobs, queue status, resource usage, credits consumed, and revenue"
)
async def get_dashboard(
    billing_period_days: int = 30,
    db: AsyncSession = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> DashboardResponse:
    """
    Get dashboard metrics for admin monitoring.
    
    Args:
        billing_period_days: Number of days for billing period (default: 30)
        db: Database session
        current_admin: Current authenticated admin user
        
    Returns:
        Dashboard metrics including:
        - active_jobs: Count of jobs currently processing
        - queue_status: Celery queue information
        - resource_usage: System resource metrics
        - total_credits_consumed: Credits consumed in billing period
        - total_revenue: Revenue from completed billing records
    """
    try:
        metrics = await AdminService.get_dashboard_metrics(
            db=db,
            billing_period_days=billing_period_days
        )
        
        return DashboardResponse(
            active_jobs=metrics["active_jobs"],
            queue_status=QueueStatus(**metrics["queue_status"]),
            resource_usage=ResourceUsage(**metrics["resource_usage"]),
            total_credits_consumed=metrics["total_credits_consumed"],
            total_revenue=metrics["total_revenue"],
            billing_period_days=metrics["billing_period_days"],
            billing_period_start=metrics["billing_period_start"],
            billing_period_end=metrics["billing_period_end"]
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve dashboard metrics: {str(e)}"
        )


@router.get(
    "/resource-usage",
    response_model=ResourceUsage,
    summary="Get resource usage",
    description="Get current system resource usage (CPU, memory, disk)"
)
async def get_resource_usage(
    current_admin: User = Depends(get_current_admin)
) -> ResourceUsage:
    """
    Get current system resource usage metrics.
    
    Args:
        current_admin: Current authenticated admin user
        
    Returns:
        Resource usage metrics:
        - cpu_percent: CPU usage percentage
        - memory_percent: Memory usage percentage
        - disk_percent: Disk usage percentage
    """
    try:
        usage = await AdminService.get_resource_usage()
        return ResourceUsage(**usage)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve resource usage: {str(e)}"
        )


# API Key Management Endpoints

class APIKeyResponse(BaseModel):
    """API key information response (without encrypted key)"""
    id: int = Field(..., description="API key ID")
    name: str = Field(..., description="API key name/description")
    provider: str = Field(..., description="Provider type (openai, anthropic, custom)")
    endpoint_url: str | None = Field(None, description="Custom endpoint URL")
    is_active: bool = Field(..., description="Whether the key is active")
    created_at: str = Field(..., description="Creation timestamp (ISO format)")


class AddAPIKeyRequest(BaseModel):
    """Request to add a new API key"""
    name: str = Field(..., description="Name/description of the API key", min_length=1)
    provider: APIProvider = Field(..., description="Provider type")
    api_key: str = Field(..., description="The actual API key", min_length=1)
    endpoint_url: str | None = Field(None, description="Custom endpoint URL (required for custom provider)")


@router.get(
    "/api-keys",
    response_model=List[APIKeyResponse],
    summary="List API keys",
    description="Get all API keys without exposing encrypted key values"
)
async def list_api_keys(
    db: AsyncSession = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> List[APIKeyResponse]:
    """
    List all API keys.
    
    Returns API key information without exposing the encrypted key values.
    
    Args:
        db: Database session
        current_admin: Current authenticated admin user
        
    Returns:
        List of API keys with id, name, provider, endpoint_url, is_active, created_at
    """
    try:
        keys = await AdminService.list_api_keys(db=db)
        return [APIKeyResponse(**key) for key in keys]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve API keys: {str(e)}"
        )


@router.post(
    "/api-keys",
    response_model=APIKeyResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add API key",
    description="Add and validate a new API key for LLM services"
)
async def add_api_key(
    request: AddAPIKeyRequest,
    db: AsyncSession = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> APIKeyResponse:
    """
    Add a new API key with validation.
    
    The system will validate the API key by making a test request to the provider
    before storing it. The key will be encrypted using AES-256 before storage.
    
    Args:
        request: API key details
        db: Database session
        current_admin: Current authenticated admin user
        
    Returns:
        Created API key information (without encrypted key value)
        
    Raises:
        HTTPException: If validation fails or key creation fails
    """
    try:
        # Validate custom provider has endpoint_url
        if request.provider == APIProvider.CUSTOM and not request.endpoint_url:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="endpoint_url is required for custom provider"
            )
        
        # Add and validate the API key
        api_key = await AdminService.add_api_key(
            db=db,
            name=request.name,
            provider=request.provider,
            api_key=request.api_key,
            endpoint_url=request.endpoint_url
        )
        
        return APIKeyResponse(
            id=api_key.id,
            name=api_key.name,
            provider=api_key.provider.value,
            endpoint_url=api_key.endpoint_url,
            is_active=api_key.is_active,
            created_at=api_key.created_at.isoformat()
        )
    
    except ValueError as e:
        # Validation failed
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to add API key: {str(e)}"
        )


@router.delete(
    "/api-keys/{key_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete API key",
    description="Delete an API key by ID"
)
async def delete_api_key(
    key_id: int,
    db: AsyncSession = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> None:
    """
    Delete an API key.
    
    Args:
        key_id: ID of the API key to delete
        db: Database session
        current_admin: Current authenticated admin user
        
    Raises:
        HTTPException: If key not found or deletion fails
    """
    try:
        deleted = await AdminService.delete_api_key(db=db, key_id=key_id)
        
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"API key with id {key_id} not found"
            )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete API key: {str(e)}"
        )
