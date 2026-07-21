from sqlalchemy import Column, Integer, String, Float, DateTime, BigInteger, JSON
from sqlalchemy.sql import func
from models.base import Base

class PortfolioStatistics(Base):
    __tablename__ = "portfolio_statistics"
    id = Column(BigInteger, primary_key=True, index=True)
    equity = Column(Float)
    balance = Column(Float)
    daily_return = Column(Float)
    volatility = Column(Float)
    timestamp = Column(DateTime(timezone=True), default=func.now())
