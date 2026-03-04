from sqlalchemy import Column, Integer, String, Float, DateTime
from datetime import datetime
from app.core.database import Base


class Analysis(Base):
    __tablename__ = "analyses"

    id = Column(Integer, primary_key=True, index=True)
    url = Column(String, nullable=False)
    status_code = Column(Integer)
    response_time = Column(Float)
    response_size = Column(Float)
    performance_grade = Column(String)
    total_score = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)