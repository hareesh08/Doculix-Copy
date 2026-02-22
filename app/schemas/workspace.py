"""
Workspace-related Pydantic schemas.
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class WorkspaceFileResponse(BaseModel):
    """Response model for workspace file."""
    id: int
    filename: str
    file_size: int = Field(description="File size in bytes")
    upload_date: datetime
    file_type: str
    job_id: int
    status: str
    
    model_config = {
        "from_attributes": True
    }


class WorkspaceListResponse(BaseModel):
    """Response model for workspace file listing."""
    files: list[WorkspaceFileResponse]
    total_files: int
    storage_used_bytes: int
    storage_limit_bytes: int
    storage_used_mb: float
    storage_limit_mb: float
    storage_available_mb: float
    storage_usage_percent: float
    show_storage_warning: bool
    message: str


class WorkspaceDeleteResponse(BaseModel):
    """Response model for file deletion."""
    message: str
    file_id: int
    storage_freed_bytes: int
    storage_freed_mb: float

