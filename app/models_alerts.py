from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from app.core.database import Base

class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    url = Column(String, nullable=False)
    message = Column(String, nullable=False)
    severity = Column(String, default="warning")  # info / warning / critical
    created_at = Column(DateTime, default=datetime.utcnow)