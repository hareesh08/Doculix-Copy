from sqlalchemy import Column, Integer, String, ForeignKey, Enum as SQLEnum, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.models.base import Base, TimestampMixin


class JobStatus(str, enum.Enum):
    CREATED = "created"
    UPLOADING = "uploading"
    READY = "ready"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Job(Base, TimestampMixin):
    __tablename__ = "jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    job_name = Column(String, nullable=False)
    status = Column(SQLEnum(JobStatus), default=JobStatus.CREATED, nullable=False, index=True)
    total_files = Column(Integer, default=0, nullable=False)
    processed_files = Column(Integer, default=0, nullable=False)
    keywords = Column(JSON, nullable=True)  # JSONB in PostgreSQL, JSON in SQLite
    regex_patterns = Column(JSON, nullable=True)  # User-provided regex patterns for extraction
    eta = Column(Integer, nullable=True)  # Estimated time to completion in seconds
    
    # Relationships
    user = relationship("User", back_populates="jobs")
    files = relationship("File", back_populates="job", cascade="all, delete-orphan")
    credit_transactions = relationship("CreditTransaction", back_populates="job")
