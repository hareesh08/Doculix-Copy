from sqlalchemy import Column, Integer, String, Boolean, Enum as SQLEnum, LargeBinary, DateTime
from datetime import datetime
import enum
from app.models.base import Base


class APIProvider(str, enum.Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    CUSTOM = "custom"


class APIKey(Base):
    __tablename__ = "api_keys"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    provider = Column(SQLEnum(APIProvider), nullable=False)
    api_key_encrypted = Column(LargeBinary, nullable=False)
    endpoint_url = Column(String, nullable=True)  # For custom providers
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
