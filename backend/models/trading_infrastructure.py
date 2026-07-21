from sqlalchemy import Column, Integer, String, Float, DateTime, BigInteger, JSON
from sqlalchemy.sql import func
from models.base import Base

class ArbitrageOpportunity(Base):
    __tablename__ = "arbitrage_opportunity"
    id = Column(BigInteger, primary_key=True, index=True)
    symbol = Column(String)
    exchange_a = Column(String)
    exchange_b = Column(String)
    price_diff = Column(Float)
    timestamp = Column(DateTime(timezone=True), default=func.now())
