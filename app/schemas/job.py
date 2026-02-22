"""
Pydantic schemas for Job endpoints
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from app.models.job import JobStatus
from app.models.file import FileStatus, FileType


class CreateJobRequest(BaseModel):
    """Request schema for creating a job"""
    job_name: str = Field(..., min_length=1, max_length=255, description="Name of the job")


class SetKeywordsRequest(BaseModel):
    """Request schema for setting extraction keywords"""
    keywords: List[str] = Field(..., min_items=1, description="List of keywords to extract")


class SetRegexPatternsRequest(BaseModel):
    """Request schema for setting regex patterns for extraction"""
    regex_patterns: dict = Field(
        ..., 
        description="Dictionary mapping field names to lists of regex patterns. Example: {'invoice_no': [r'invoice\\s*#?\\s*([A-Z0-9-]+)']}"
    )


class FileResponse(BaseModel):
    """Response schema for file information"""
    id: int
    filename: str
    file_type: FileType
    page_count: int
    credits_cost: int
    status: FileStatus
    error_message: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class ExtractedFieldData(BaseModel):
    """Schema for extracted field data"""
    field_name: str
    value: Optional[str] = None
    confidence: Optional[float] = None


class ExtractedDataResponse(BaseModel):
    """Response schema for extracted data"""
    id: int
    file_id: int
    page_number: int
    extracted_fields: dict
    confidence_scores: Optional[dict] = None
    extraction_method: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class JobResponse(BaseModel):
    """Response schema for job information"""
    id: int
    job_name: str
    status: JobStatus
    total_files: int
    processed_files: int
    keywords: Optional[List[str]] = None
    regex_patterns: Optional[dict] = None
    eta: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class JobDetailResponse(BaseModel):
    """Response schema for detailed job information with files"""
    id: int
    job_name: str
    status: JobStatus
    total_files: int
    processed_files: int
    keywords: Optional[List[str]] = None
    regex_patterns: Optional[dict] = None
    eta: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    files: List[FileResponse] = []
    
    class Config:
        from_attributes = True


class JobProgressResponse(BaseModel):
    """Response schema for job progress"""
    status: JobStatus
    processed_files: int
    total_files: int
    eta: Optional[int] = None
    current_file: Optional[str] = None


class JobListResponse(BaseModel):
    """Response schema for list of jobs"""
    jobs: List[JobResponse]
    total: int


class ExportLinksResponse(BaseModel):
    """Response schema for export download links"""
    excel_url: Optional[str] = None
    csv_url: Optional[str] = None
