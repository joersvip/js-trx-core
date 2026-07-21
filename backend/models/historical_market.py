from sqlalchemy import Column, Integer, String, Float, DateTime, BigInteger, JSON
from sqlalchemy.sql import func
from models.base import Base

class HistoricalMarket(Base):
    __tablename__ = "historical_market"
    id = Column(BigInteger, primary_key=True, index=True)
    symbol = Column(String, index=True)
    interval = Column(String)
    timestamp = Column(DateTime(timezone=True), index=True)
    open = Column(Float)
    high = Column(Float)
    low = Column(Float)
    close = Column(Float)
    volume = Column(Float)
