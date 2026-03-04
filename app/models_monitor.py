from sqlalchemy import Column, Integer, String, Boolean, DateTime
from datetime import datetime
from app.core.database import Base

class Monitor(Base):
    __tablename__ = "monitors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    url = Column(String, nullable=False)
    interval_seconds = Column(Integer, default=300)  # 5 min default
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)