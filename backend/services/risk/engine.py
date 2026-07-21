from database.session import AsyncSessionLocal
from models.execution import RiskSettings
from sqlalchemy.future import select

class RiskManager:
    async def validate_trade(self, symbol: str, side: str, price: float, confidence: float, risk_score: float):
        async with AsyncSessionLocal() as session:
            result = await session.execute(select(RiskSettings).limit(1))
            settings = result.scalars().first()
            if not settings:
                settings = RiskSettings()
                session.add(settings)
                await session.commit()
                
            if settings.is_trading_stopped:
                return False, "Trading is stopped due to risk limits.", 0.0
                
            if risk_score > 80:
                return False, "Risk score too high.", 0.0
                
            if confidence < 50:
                return False, "AI Confidence too low.", 0.0
                
            # Calculate position size
            account_balance = 1000.0 # Placeholder for actual account balance fetched from exchange
            risk_amount = account_balance * (settings.risk_percentage / 100)
            
            qty = risk_amount / price if price > 0 else 0
            
            if qty * price > settings.max_position:
                qty = settings.max_position / price
                
            return True, "Trade approved by Risk Engine.", qty

risk_manager = RiskManager()
