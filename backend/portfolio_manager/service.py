from database.session import AsyncSessionLocal
from models.portfolio_management import Portfolio, PortfolioHistory
from sqlalchemy.future import select

class PortfolioManager:
    async def get_portfolio(self, portfolio_id: int):
        async with AsyncSessionLocal() as session:
            result = await session.execute(select(Portfolio).filter(Portfolio.id == portfolio_id))
            return result.scalars().first()

portfolio_manager = PortfolioManager()
