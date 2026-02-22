"""
Pydantic schemas for user endpoints.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field
from app.models.user import UserRole


class UserResponse(BaseModel):
    """Schema for user response data."""
    id: int = Field(..., description="User ID")
    email: str = Field(..., description="User email address")
    role: UserRole = Field(..., description="User role")
    credits: int = Field(..., description="User credit balance")
    workspace_storage_limit: int = Field(..., description="Workspace storage limit in bytes")
    workspace_storage_used: int = Field(..., description="Workspace storage used in bytes")
    created_at: datetime = Field(..., description="Account creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    class Config:
        from_attributes = True


class UserProfile(BaseModel):
    """Schema for user profile response."""
    id: int = Field(..., description="User ID")
    email: str = Field(..., description="User email address")
    role: UserRole = Field(..., description="User role")
    credits: int = Field(..., description="User credit balance")
    workspace_storage_limit: int = Field(..., description="Workspace storage limit in bytes")
    workspace_storage_used: int = Field(..., description="Workspace storage used in bytes")
    workspace_storage_limit_mb: float = Field(..., description="Workspace storage limit in MB")
    workspace_storage_used_mb: float = Field(..., description="Workspace storage used in MB")
    workspace_storage_available_mb: float = Field(..., description="Available workspace storage in MB")
    storage_usage_percent: float = Field(..., description="Storage usage percentage")
    created_at: datetime = Field(..., description="Account creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    class Config:
        from_attributes = True


class UserProfileUpdate(BaseModel):
    """Schema for user profile update request."""
    email: Optional[EmailStr] = Field(None, description="New email address")
    current_password: Optional[str] = Field(None, description="Current password (required for password change)")
    new_password: Optional[str] = Field(None, min_length=8, max_length=128, description="New password")
    
    # Validators for password change
    def model_post_init(self, __context):
        """Validate that current_password is provided when changing password."""
        if self.new_password and not self.current_password:
            raise ValueError('current_password is required when setting new_password')


class UserProfileResponse(BaseModel):
    """Schema for user profile update response."""
    message: str = Field(..., description="Success message")
    user: UserResponse = Field(..., description="Updated user data")
