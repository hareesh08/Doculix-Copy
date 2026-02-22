from sqlalchemy import Column, Integer, String, Boolean, LargeBinary, DateTime
from datetime import datetime
from app.models.base import Base, TimestampMixin


class SMTPConfig(Base, TimestampMixin):
    __tablename__ = "smtp_config"
    
    id = Column(Integer, primary_key=True, index=True)
    host = Column(String, nullable=False)
    port = Column(Integer, nullable=False)
    username = Column(String, nullable=False)
    password_encrypted = Column(LargeBinary, nullable=False)
    from_email = Column(String, nullable=False)
    use_tls = Column(Boolean, default=True, nullable=False)
