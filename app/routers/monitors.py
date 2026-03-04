from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, HttpUrl, Field

from app.core.database import SessionLocal
from app.models_monitor import Monitor

router = APIRouter(prefix="/monitors", tags=["monitors"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class MonitorCreate(BaseModel):
    name: str = Field(min_length=2, max_length=60)
    url: HttpUrl
    interval_seconds: int = Field(default=300, ge=60, le=86400)

@router.post("")
def create_monitor(payload: MonitorCreate, db: Session = Depends(get_db)):
    m = Monitor(
        name=payload.name,
        url=str(payload.url),
        interval_seconds=payload.interval_seconds,
        is_active=True
    )
    db.add(m)
    db.commit()
    db.refresh(m)
    return m

@router.get("")
def list_monitors(db: Session = Depends(get_db)):
    return db.query(Monitor).order_by(Monitor.id.desc()).all()

@router.patch("/{monitor_id}/toggle")
def toggle_monitor(monitor_id: int, db: Session = Depends(get_db)):
    m = db.query(Monitor).filter(Monitor.id == monitor_id).first()
    if not m:
        raise HTTPException(status_code=404, detail="Monitor not found")

    m.is_active = not m.is_active
    db.commit()
    db.refresh(m)
    return m