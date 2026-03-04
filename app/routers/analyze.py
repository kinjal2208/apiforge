from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
import httpx
import time
from datetime import datetime, timedelta

from app.core.database import SessionLocal
from app.models import URLRequest
from app.services.scoring import calculate_scores
from app.models_db import Analysis

router = APIRouter(tags=["analysis"])


# Dependency: get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---------------------------------------
# ANALYZE SINGLE URL
# ---------------------------------------
@router.post("/analyze")
async def analyze_api(data: URLRequest, db: Session = Depends(get_db)):
    try:
        start_time = time.time()

        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(str(data.url))

        response_time = time.time() - start_time
        status_code = response.status_code
        response_size_kb = len(response.content) / 1024

        scores = calculate_scores(
            response_time=response_time,
            status_code=status_code,
            response_size_kb=response_size_kb
        )

        new_row = Analysis(
            url=str(data.url),
            status_code=status_code,
            response_time=round(response_time, 3),
            response_size=round(response_size_kb, 2),
            performance_grade=scores["performance_grade"],
            total_score=scores["total_score"],
        )

        db.add(new_row)
        db.commit()
        db.refresh(new_row)

        return {
            "id": new_row.id,
            "url": str(data.url),
            "status_code": status_code,
            "response_time_seconds": round(response_time, 3),
            "response_size_kb": round(response_size_kb, 2),
            "scores": scores,
            "created_at": str(new_row.created_at)
        }

    except httpx.RequestError:
        raise HTTPException(status_code=400, detail="Invalid or unreachable URL")


# ---------------------------------------
# GET HISTORY
# ---------------------------------------
@router.get("/history")
def get_history(
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    rows = (
        db.query(Analysis)
        .order_by(Analysis.id.desc())
        .limit(limit)
        .all()
    )

    return [
        {
            "id": r.id,
            "url": r.url,
            "status_code": r.status_code,
            "response_time_seconds": r.response_time,
            "response_size_kb": r.response_size,
            "total_score": r.total_score,
            "performance_grade": r.performance_grade,
            "created_at": str(r.created_at)
        }
        for r in rows
    ]


# ---------------------------------------
# ANALYTICS (TREND DATA)
# ---------------------------------------
@router.get("/analytics")
def analytics(
    hours: int = Query(6, ge=1, le=48),
    db: Session = Depends(get_db)
):
    """
    Returns score & response time trend for last N hours
    """

    since = datetime.utcnow() - timedelta(hours=hours)

    rows = (
        db.query(Analysis)
        .filter(Analysis.created_at >= since)
        .order_by(Analysis.created_at.asc())
        .all()
    )

    return [
        {
            "time": r.created_at.strftime("%H:%M:%S"),
            "score": r.total_score,
            "response_time": r.response_time
        }
        for r in rows
    ]