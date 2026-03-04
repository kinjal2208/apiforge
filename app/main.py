import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.core.database import engine, Base

# IMPORTANT: import models so SQLAlchemy registers tables
import app.models_db
import app.models_monitor
import app.models_alerts

from app.routers import analyze, monitors
from app.services.monitor_runner import run_monitor_loop
from app.routers import alerts


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create DB tables at startup
    Base.metadata.create_all(bind=engine)

    # Start background monitor loop
    task = asyncio.create_task(run_monitor_loop())
    yield
    task.cancel()


app = FastAPI(
    title="APIForge",
    description="API Performance Analyzer + Monitoring Platform",
    version="2.0.0",
    lifespan=lifespan
)

# API Routers
app.include_router(analyze.router)
app.include_router(monitors.router)
app.include_router(alerts.router)

# Serve frontend (your simple HTML dashboard)
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")