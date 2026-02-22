from sqlalchemy import Column, Integer, String, ForeignKey, Enum as SQLEnum, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.models.base import Base


class FileType(str, enum.Enum):
    JPG = "jpg"
    PNG = "png"
    PDF = "pdf"


class FileStatus(str, enum.Enum):
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class File(Base):
    __tablename__ = "files"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False, index=True)
    filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_type = Column(SQLEnum(FileType), nullable=False)
    page_count = Column(Integer, default=1, nullable=False)
    credits_cost = Column(Integer, default=1, nullable=False)
    status = Column(SQLEnum(FileStatus), default=FileStatus.UPLOADED, nullable=False)
    error_message = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    job = relationship("Job", back_populates="files")
    extracted_data = relationship("ExtractedData", back_populates="file", cascade="all, delete-orphan")
