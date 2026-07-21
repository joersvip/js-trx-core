from fastapi import APIRouter
from database.session import AsyncSessionLocal
from models.operations import HealthLog
from sqlalchemy.future import select

router = APIRouter()

@router.get("/health")
async def health_check():
    return {"status": "ok", "service": "trading-platform"}

@router.get("/readiness")
async def readiness_check():
    # Add actual database/service checks here
    return {"status": "ready"}
