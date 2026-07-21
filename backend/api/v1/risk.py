from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from database.session import get_db
from models.execution import RiskSettings

router = APIRouter()

class RiskSettingsUpdate(BaseModel):
    risk_percentage: float
    max_daily_loss: float
    max_drawdown: float
    max_position: float
    auto_stop_trading: bool
    daily_profit_target: float

@router.get("/settings")
async def get_settings(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(RiskSettings).limit(1))
    settings = result.scalars().first()
    if not settings:
        settings = RiskSettings()
        db.add(settings)
        await db.commit()
        await db.refresh(settings)
    return settings

@router.put("/settings")
async def update_settings(data: RiskSettingsUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(RiskSettings).limit(1))
    settings = result.scalars().first()
    if not settings:
        settings = RiskSettings()
        db.add(settings)
        
    for k, v in data.dict().items():
        setattr(settings, k, v)
        
    await db.commit()
    await db.refresh(settings)
    return settings
