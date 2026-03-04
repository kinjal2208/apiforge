from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models_alerts import Alert

router = APIRouter(prefix="/alerts", tags=["alerts"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("")
def list_alerts(limit: int = Query(20, ge=1, le=200), db: Session = Depends(get_db)):
    rows = db.query(Alert).order_by(Alert.id.desc()).limit(limit).all()
    return [
        {
            "id": a.id,
            "url": a.url,
            "severity": a.severity,
            "message": a.message,
            "created_at": str(a.created_at)
        }
        for a in rows
    ]