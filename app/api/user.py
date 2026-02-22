"""
User API endpoints for profile and workspace management.
"""
import logging
import os
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_db, get_current_user
from app.core.security import hash_password, verify_password
from app.crud.user import get_user_by_email, update_user_email
from app.models.user import User
from app.schemas.user import (
    UserResponse,
    UserProfile,
    UserProfileUpdate,
    UserProfileResponse,
)
from app.schemas.credit import (
    CreditBalanceResponse,
    CreditHistoryResponse,
    CreditTransactionResponse,
)
from app.schemas.workspace import (
    WorkspaceFileResponse,
    WorkspaceListResponse,
    WorkspaceDeleteResponse,
)
from app.services.credit_service import CreditService
from app.services.workspace_service import WorkspaceService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/user", tags=["User"])


def _get_client_ip(request: Request) -> str:
    """Extract client IP address from request."""
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def _calculate_storage_metrics(user: User) -> dict:
    """Calculate storage metrics for user."""
    storage_limit_mb = user.workspace_storage_limit / (1024 * 1024)
    storage_used_mb = user.workspace_storage_used / (1024 * 1024)
    storage_available_mb = storage_limit_mb - storage_used_mb
    storage_usage_percent = (user.workspace_storage_used / user.workspace_storage_limit * 100) if user.workspace_storage_limit > 0 else 0
    
    return {
        "workspace_storage_limit_mb": round(storage_limit_mb, 2),
        "workspace_storage_used_mb": round(storage_used_mb, 2),
        "workspace_storage_available_mb": round(storage_available_mb, 2),
        "storage_usage_percent": round(storage_usage_percent, 2)
    }


@router.get(
    "/profile",
    response_model=UserProfile,
    summary="Get user profile",
    description="Get the current user's profile information including storage metrics"
)
async def get_profile(
    request: Request,
    current_user: User = Depends(get_current_user)
) -> UserProfile:
    """
    Get current user's profile.
    
    Returns user information including:
    - Basic info (id, email, role)
    - Credit balance
    - Storage usage and limits
    - Account timestamps
    """
    client_ip = _get_client_ip(request)
    logger.info(f"Profile accessed for user: {current_user.email} (ID: {current_user.id}) from IP: {client_ip}")
    
    storage_metrics = _calculate_storage_metrics(current_user)
    
    return UserProfile(
        id=current_user.id,
        email=current_user.email,
        role=current_user.role,
        credits=current_user.credits,
        workspace_storage_limit=current_user.workspace_storage_limit,
        workspace_storage_used=current_user.workspace_storage_used,
        workspace_storage_limit_mb=storage_metrics["workspace_storage_limit_mb"],
        workspace_storage_used_mb=storage_metrics["workspace_storage_used_mb"],
        workspace_storage_available_mb=storage_metrics["workspace_storage_available_mb"],
        storage_usage_percent=storage_metrics["storage_usage_percent"],
        created_at=current_user.created_at,
        updated_at=current_user.updated_at
    )


@router.put(
    "/profile",
    response_model=UserProfileResponse,
    summary="Update user profile",
    description="Update the current user's profile information"
)
async def update_profile(
    request: Request,
    profile_data: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> UserProfileResponse:
    """
    Update current user's profile.
    
    Supports updating:
    - Email address (must be unique)
    - Password (requires current password verification)
    """
    client_ip = _get_client_ip(request)
    logger.info(f"Profile update requested for user: {current_user.email} (ID: {current_user.id}) from IP: {client_ip}")
    
    updated = False
    
    # Update email if provided
    if profile_data.email and profile_data.email != current_user.email:
        # Check if email is already taken
        existing_user = await get_user_by_email(db, profile_data.email)
        if existing_user:
            logger.warning(f"Profile update failed - email already in use: {profile_data.email}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email address is already in use"
            )
        
        # Update email
        current_user.email = profile_data.email
        updated = True
        logger.info(f"Email updated for user ID {current_user.id} to {profile_data.email}")
    
    # Update password if provided
    if profile_data.new_password:
        # Verify current password
        if not profile_data.current_password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is required to change password"
            )
        
        if not verify_password(profile_data.current_password, current_user.password_hash):
            logger.warning(f"Password update failed - invalid current password for user: {current_user.email}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is incorrect"
            )
        
        # Update password
        current_user.password_hash = hash_password(profile_data.new_password)
        updated = True
        logger.info(f"Password updated for user: {current_user.email} (ID: {current_user.id})")
    
    if updated:
        await db.commit()
        await db.refresh(current_user)
    
    return UserProfileResponse(
        message="Profile updated successfully" if updated else "No changes made",
        user=UserResponse.model_validate(current_user)
    )


@router.get(
    "/credits",
    response_model=CreditHistoryResponse,
    summary="Get user credits and transaction history",
    description="Get the current user's credit balance and transaction history"
)
async def get_credits(
    request: Request,
    limit: int = 100,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> CreditHistoryResponse:
    """
    Get current user's credit balance and transaction history.
    
    Returns:
    - Current credit balance
    - List of credit transactions (newest first)
    - Pagination information
    
    Query Parameters:
    - limit: Maximum number of transactions to return (default: 100)
    - offset: Number of transactions to skip (default: 0)
    """
    client_ip = _get_client_ip(request)
    logger.info(f"Credits and history accessed for user: {current_user.email} (ID: {current_user.id}) from IP: {client_ip}")
    
    # Get transaction history
    transactions = await CreditService.get_transaction_history(
        db=db,
        user_id=current_user.id,
        limit=limit,
        offset=offset
    )
    
    # Convert to response models
    transaction_responses = [
        CreditTransactionResponse.model_validate(t) for t in transactions
    ]
    
    return CreditHistoryResponse(
        credits=current_user.credits,
        transactions=transaction_responses,
        total_transactions=len(transaction_responses),
        limit=limit,
        offset=offset
    )


@router.get(
    "/workspace",
    response_model=WorkspaceListResponse,
    summary="List workspace files",
    description="Get the current user's workspace files with storage information"
)
async def get_workspace(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> WorkspaceListResponse:
    """
    Get current user's workspace files and storage information.
    
    Returns:
    - List of all files with filename, size, upload_date, file_type
    - Storage usage and limits
    - Storage warning if usage exceeds 90%
    """
    client_ip = _get_client_ip(request)
    logger.info(f"Workspace files accessed for user: {current_user.email} (ID: {current_user.id}) from IP: {client_ip}")
    
    # Get workspace files
    files = await WorkspaceService.get_workspace_files(db, current_user.id)
    
    # Convert to response models with file sizes
    file_responses = []
    for file in files:
        file_size = WorkspaceService.get_file_size(file.file_path)
        file_responses.append(
            WorkspaceFileResponse(
                id=file.id,
                filename=file.filename,
                file_size=file_size,
                upload_date=file.created_at,
                file_type=file.file_type.value,
                job_id=file.job_id,
                status=file.status.value
            )
        )
    
    # Calculate storage metrics
    storage_metrics = _calculate_storage_metrics(current_user)
    show_warning = storage_metrics["storage_usage_percent"] >= 90
    
    return WorkspaceListResponse(
        files=file_responses,
        total_files=len(file_responses),
        storage_used_bytes=current_user.workspace_storage_used,
        storage_limit_bytes=current_user.workspace_storage_limit,
        storage_used_mb=storage_metrics["workspace_storage_used_mb"],
        storage_limit_mb=storage_metrics["workspace_storage_limit_mb"],
        storage_available_mb=storage_metrics["workspace_storage_available_mb"],
        storage_usage_percent=storage_metrics["storage_usage_percent"],
        show_storage_warning=show_warning,
        message="Storage usage is within limits" if not show_warning else "Warning: You are approaching your storage limit (>90% used)"
    )


@router.delete(
    "/workspace/{file_id}",
    response_model=WorkspaceDeleteResponse,
    summary="Delete workspace file",
    description="Delete a file from the workspace and free up storage"
)
async def delete_workspace_file(
    file_id: int,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> WorkspaceDeleteResponse:
    """
    Delete a file from user's workspace.
    
    This will:
    - Remove the physical file from storage
    - Delete the database record
    - Update workspace_storage_used
    
    Args:
        file_id: ID of the file to delete
        
    Returns:
        Confirmation message with storage freed
    """
    client_ip = _get_client_ip(request)
    logger.info(f"File deletion requested for file_id: {file_id} by user: {current_user.email} (ID: {current_user.id}) from IP: {client_ip}")
    
    # Get file info before deletion to calculate freed storage
    from app.models.file import File
    from app.models.job import Job
    from sqlalchemy import select
    
    result = await db.execute(
        select(File)
        .join(Job)
        .where(File.id == file_id, Job.user_id == current_user.id)
    )
    file = result.scalar_one_or_none()
    
    if not file:
        logger.warning(f"File {file_id} not found or unauthorized for user {current_user.id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found or you don't have permission to delete it"
        )
    
    # Get file size before deletion
    file_size = WorkspaceService.get_file_size(file.file_path)
    
    # Delete the file
    success = await WorkspaceService.delete_file(db, file_id, current_user.id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete file"
        )
    
    storage_freed_mb = file_size / (1024 * 1024)
    
    logger.info(f"File {file_id} deleted successfully, freed {storage_freed_mb:.2f} MB")
    
    return WorkspaceDeleteResponse(
        message="File deleted successfully",
        file_id=file_id,
        storage_freed_bytes=file_size,
        storage_freed_mb=round(storage_freed_mb, 2)
    )


@router.get(
    "/workspace/{file_id}/download",
    summary="Download workspace file",
    description="Download a file from the workspace"
)
async def download_workspace_file(
    file_id: int,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Download a file from user's workspace.
    
    Args:
        file_id: ID of the file to download
        
    Returns:
        File content for download
    """
    client_ip = _get_client_ip(request)
    logger.info(f"File download requested for file_id: {file_id} by user: {current_user.email} (ID: {current_user.id}) from IP: {client_ip}")
    
    # Get file and verify ownership
    from app.models.file import File
    from app.models.job import Job
    from sqlalchemy import select
    
    result = await db.execute(
        select(File)
        .join(Job)
        .where(File.id == file_id, Job.user_id == current_user.id)
    )
    file = result.scalar_one_or_none()
    
    if not file:
        logger.warning(f"File {file_id} not found or unauthorized for user {current_user.id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found or you don't have permission to access it"
        )
    
    # Check if physical file exists
    if not os.path.exists(file.file_path):
        logger.error(f"Physical file not found: {file.file_path}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found on server"
        )
    
    logger.info(f"Serving file {file.filename} to user {current_user.id}")
    
    # Serve the file
    return FileResponse(
        path=file.file_path,
        filename=file.filename,
        media_type="application/octet-stream"
    )
