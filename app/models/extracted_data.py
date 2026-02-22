from sqlalchemy import Column, Integer, String, ForeignKey, Enum as SQLEnum, JSON, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.models.base import Base


class ExtractionMethod(str, enum.Enum):
    REGEX = "regex"
    LLM = "llm"


class ExtractedData(Base):
    __tablename__ = "extracted_data"
    
    id = Column(Integer, primary_key=True, index=True)
    file_id = Column(Integer, ForeignKey("files.id", ondelete="CASCADE"), nullable=False, index=True)
    page_number = Column(Integer, nullable=False)
    extracted_fields = Column(JSON, nullable=False)  # JSONB in PostgreSQL, JSON in SQLite
    confidence_scores = Column(JSON, nullable=True)  # JSONB in PostgreSQL, JSON in SQLite
    extraction_method = Column(SQLEnum(ExtractionMethod), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    file = relationship("File", back_populates="extracted_data")
