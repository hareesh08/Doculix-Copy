"""
Workspace service for file storage and management.
"""
import os
import logging
from typing import List, Optional
from pathlib import Path
from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.config import settings
from app.models.file import File, FileType
from app.models.user import User
from app.crud.user import update_user_storage, get_user_by_id

logger = logging.getLogger(__name__)


class WorkspaceService:
    """Service for managing user workspace storage."""
    
    @staticmethod
    def _ensure_directories():
        """Ensure upload and workspace directories exist."""
        Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
        Path(settings.WORKSPACE_DIR).mkdir(parents=True, exist_ok=True)
    
    @staticmethod
    def get_file_path(user_id: int, filename: str) -> str:
        """
        Get the full file path for a user's workspace file.
        
        Args:
            user_id: User ID
            filename: File name
            
        Returns:
            Full file path
        """
        WorkspaceService._ensure_directories()
        user_workspace = Path(settings.WORKSPACE_DIR) / str(user_id)
        user_workspace.mkdir(parents=True, exist_ok=True)
        return str(user_workspace / filename)
    
    @staticmethod
    async def check_storage_quota(
        db: AsyncSession,
        user_id: int,
        file_size: int
    ) -> bool:
        """
        Check if user has enough storage quota for a file.
        
        Args:
            db: Database session
            user_id: User ID
            file_size: Size of file in bytes
            
        Returns:
            True if user has enough quota, False otherwise
        """
        user = await get_user_by_id(db, user_id)
        if not user:
            return False
        
        available_space = user.workspace_storage_limit - user.workspace_storage_used
        return file_size <= available_space
    
    @staticmethod
    async def update_storage_used(
        db: AsyncSession,
        user_id: int,
        size_delta: int
    ) -> None:
        """
        Update user's workspace storage used.
        
        Args:
            db: Database session
            user_id: User ID
            size_delta: Change in storage (positive for additions, negative for deletions)
        """
        user = await get_user_by_id(db, user_id)
        if user:
            new_storage_used = max(0, user.workspace_storage_used + size_delta)
            await update_user_storage(db, user_id, new_storage_used)
            logger.info(f"Updated storage for user {user_id}: {size_delta} bytes (new total: {new_storage_used})")
    
    @staticmethod
    async def store_file(
        db: AsyncSession,
        user_id: int,
        file: UploadFile,
        file_type: str
    ) -> str:
        """
        Store a file in user's workspace.
        
        Args:
            db: Database session
            user_id: User ID
            file: Uploaded file
            file_type: Type of file (jpg, png, pdf)
            
        Returns:
            File path where file was stored
            
        Raises:
            ValueError: If storage quota exceeded
        """
        # Read file content
        content = await file.read()
        file_size = len(content)
        
        # Check storage quota
        if not await WorkspaceService.check_storage_quota(db, user_id, file_size):
            raise ValueError("Storage quota exceeded")
        
        # Get file path and save
        file_path = WorkspaceService.get_file_path(user_id, file.filename)
        
        with open(file_path, "wb") as f:
            f.write(content)
        
        # Update storage used
        await WorkspaceService.update_storage_used(db, user_id, file_size)
        
        logger.info(f"Stored file {file.filename} for user {user_id} ({file_size} bytes)")
        return file_path
    
    @staticmethod
    async def get_workspace_files(
        db: AsyncSession,
        user_id: int
    ) -> List[File]:
        """
        Get all files in user's workspace.
        
        Args:
            db: Database session
            user_id: User ID
            
        Returns:
            List of File objects
        """
        # Get all files for jobs belonging to this user
        from app.models.job import Job
        
        result = await db.execute(
            select(File)
            .join(Job)
            .where(Job.user_id == user_id)
            .order_by(File.created_at.desc())
        )
        files = list(result.scalars().all())
        
        logger.info(f"Retrieved {len(files)} workspace files for user {user_id}")
        return files
    
    @staticmethod
    async def delete_file(
        db: AsyncSession,
        file_id: int,
        user_id: int
    ) -> bool:
        """
        Delete a file from user's workspace.
        
        Args:
            db: Database session
            file_id: File ID
            user_id: User ID (for authorization)
            
        Returns:
            True if file was deleted, False if not found or unauthorized
        """
        # Get file and verify ownership
        from app.models.job import Job
        
        result = await db.execute(
            select(File)
            .join(Job)
            .where(File.id == file_id, Job.user_id == user_id)
        )
        file = result.scalar_one_or_none()
        
        if not file:
            logger.warning(f"File {file_id} not found or unauthorized for user {user_id}")
            return False
        
        # Get file size before deletion
        file_size = 0
        if os.path.exists(file.file_path):
            file_size = os.path.getsize(file.file_path)
            # Delete physical file
            try:
                os.remove(file.file_path)
                logger.info(f"Deleted physical file: {file.file_path}")
            except Exception as e:
                logger.error(f"Error deleting physical file {file.file_path}: {e}")
        
        # Delete database record
        await db.delete(file)
        await db.commit()
        
        # Update storage used
        if file_size > 0:
            await WorkspaceService.update_storage_used(db, user_id, -file_size)
        
        logger.info(f"Deleted file {file_id} for user {user_id} ({file_size} bytes freed)")
        return True
    
    @staticmethod
    def get_file_size(file_path: str) -> int:
        """
        Get size of a file.
        
        Args:
            file_path: Path to file
            
        Returns:
            File size in bytes, or 0 if file doesn't exist
        """
        if os.path.exists(file_path):
            return os.path.getsize(file_path)
        return 0

