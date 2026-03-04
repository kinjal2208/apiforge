# APIForge

APIForge is a lightweight API monitoring platform built using FastAPI and PostgreSQL.  
It monitors external APIs at fixed intervals, records performance metrics, calculates a score, and generates alerts when something goes wrong.

This project was built to demonstrate backend architecture, async processing, database integration, and containerized deployment.

---

## What It Does

- Create monitors for any public API
- Periodically check API health in the background
- Track:
  - HTTP status codes
  - Response time
  - Response size
- Calculate a performance score
- Store history in PostgreSQL
- Generate alerts for failures
- Display analytics in a live dashboard
- Auto-refresh monitoring data
- Fully Dockerized setup

---

## Tech Stack

- FastAPI
- PostgreSQL
- SQLAlchemy
- Docker & Docker Compose
- Chart.js (frontend visualization)

---

## How It Works

1. A user creates a monitor.
2. A background task runs at the defined interval.
3. The API response is analyzed.
4. Metrics are stored in the database.
5. A score is calculated based on performance.
6. Alerts are triggered when conditions fail.
7. The dashboard displays real-time data.

---

## Architecture Overview

Frontend  
↓  
FastAPI Backend  
↓  
Background Monitoring Loop  
↓  
PostgreSQL Database  
↓  
Alerts & Analytics  

---

## Running Locally

```bash
docker compose up --build