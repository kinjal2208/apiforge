import asyncio
import time
import httpx
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models_monitor import Monitor
from app.models_db import Analysis
from app.models_alerts import Alert
from app.services.scoring import calculate_scores

async def run_monitor_loop():
    last_run = {}        # monitor_id -> last run timestamp
    last_grade = {}      # monitor_id -> last known grade

    while True:
        db: Session = SessionLocal()
        try:
            monitors = db.query(Monitor).filter(Monitor.is_active == True).all()

            now = time.time()
            for m in monitors:
                prev = last_run.get(m.id, 0)
                if now - prev < m.interval_seconds:
                    continue

                last_run[m.id] = now

                try:
                    start = time.time()
                    async with httpx.AsyncClient(timeout=10) as client:
                        resp = await client.get(m.url)

                    rt = time.time() - start
                    size_kb = len(resp.content) / 1024
                    scores = calculate_scores(rt, resp.status_code, size_kb)

                    grade = scores["performance_grade"]
                    total = scores["total_score"]

                    row = Analysis(
                        url=m.url,
                        status_code=resp.status_code,
                        response_time=round(rt, 3),
                        response_size=round(size_kb, 2),
                        performance_grade=grade,
                        total_score=total,
                    )
                    db.add(row)

                    # ALERT LOGIC: grade drop or slow latency
                    prev_grade = last_grade.get(m.id)

                    if prev_grade and grade > prev_grade:  # A < B < C < D? (string compare is wrong)
                        pass

                    # We'll define grade order properly:
                    order = {"A": 1, "B": 2, "C": 3, "D": 4}
                    if prev_grade and order.get(grade, 99) > order.get(prev_grade, 99):
                        db.add(Alert(
                            url=m.url,
                            severity="warning",
                            message=f"Grade dropped from {prev_grade} to {grade} (score {total})"
                        ))

                    if rt > 2.0:
                        db.add(Alert(
                            url=m.url,
                            severity="critical",
                            message=f"High latency detected: {round(rt,3)}s (grade {grade}, score {total})"
                        ))

                    last_grade[m.id] = grade

                    db.commit()

                except Exception:
                    db.rollback()

        finally:
            db.close()

        await asyncio.sleep(5)