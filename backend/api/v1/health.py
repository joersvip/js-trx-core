from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from database.session import get_db
from database.redis import redis_client
from schemas.health import HealthResponse
from core.config import settings

router = APIRouter()

@router.get("/", response_model=HealthResponse)
async def health_check(db: AsyncSession = Depends(get_db)):
    db_status = "ok"
    redis_status = "ok"
    
    # Check Database connection
    try:
        await db.execute(text("SELECT 1"))
    except Exception:
        db_status = "error"
        
    # Check Redis connection
    try:
        await redis_client.ping()
    except Exception:
        redis_status = "error"
        
    overall_status = "ok" if db_status == "ok" and redis_status == "ok" else "degraded"
    if db_status == "error" and redis_status == "error":
        overall_status = "error"
        
    return HealthResponse(
        status=overall_status,
        database=db_status,
        redis=redis_status,
        version=settings.VERSION
    )
