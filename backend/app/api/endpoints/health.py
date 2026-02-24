from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import text
import redis
from app.api import deps
from app.core.config import settings
from app.worker import celery_app
from app.core.logger import logger

router = APIRouter()

@router.get("/")
def health_check(db: Session = Depends(deps.get_db)):
    health_status = {
        "database": "unhealthy",
        "redis": "unhealthy",
        "celery": "unhealthy"
    }
    
    # 1. Check Database
    try:
        db.execute(text("SELECT 1"))
        health_status["database"] = "healthy"
    except Exception as e:
        logger.error(f"Health Check: Database connection failed: {e}")

    # 2. Check Redis
    try:
        r = redis.Redis(host=settings.REDIS_HOST, port=settings.REDIS_PORT, socket_timeout=1)
        if r.ping():
            health_status["redis"] = "healthy"
    except Exception as e:
        logger.error(f"Health Check: Redis connection failed: {e}")

    # 3. Check Celery (Worker availability)
    try:
        # inspect().ping() returns {} if no workers are active
        inspector = celery_app.control.inspect()
        active_workers = inspector.ping()
        if active_workers and len(active_workers) > 0:
            health_status["celery"] = "healthy"
    except Exception as e:
        logger.error(f"Health Check: Celery check failed: {e}")

    # Determine overall status
    if any(v == "unhealthy" for v in health_status.values()):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=health_status
        )

    return health_status
