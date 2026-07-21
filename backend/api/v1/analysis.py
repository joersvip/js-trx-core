from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import desc
from database.session import get_db
from models.analysis import AIDecision
from services.analysis.engine import analysis_engine

router = APIRouter()

@router.get("/current/{exchange}/{symbol}")
async def get_current_analysis(exchange: str, symbol: str):
    decision = await analysis_engine.analyze(exchange, symbol)
    if not decision:
        raise HTTPException(status_code=400, detail="Could not generate analysis. Is the exchange connected?")
    return decision

@router.get("/history/{exchange}/{symbol}")
async def get_analysis_history(exchange: str, symbol: str, limit: int = 10, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(AIDecision)
        .filter(AIDecision.exchange == exchange, AIDecision.symbol == symbol)
        .order_by(desc(AIDecision.timestamp))
        .limit(limit)
    )
    decisions = result.scalars().all()
    return decisions
