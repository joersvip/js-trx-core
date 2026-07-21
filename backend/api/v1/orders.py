from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import desc
from database.session import get_db
from models.execution import OrderLog

router = APIRouter()

@router.get("/")
async def get_orders(db: AsyncSession = Depends(get_db), limit: int = 10):
    result = await db.execute(select(OrderLog).order_by(desc(OrderLog.timestamp)).limit(limit))
    return result.scalars().all()
