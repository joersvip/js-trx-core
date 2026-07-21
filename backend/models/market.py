from sqlalchemy import Column, Integer, String, Float, DateTime, BigInteger
from sqlalchemy.sql import func
from models.base import Base

class MarketTick(Base):
    __tablename__ = "market_ticks"

    id = Column(BigInteger, primary_key=True, index=True)
    exchange = Column(String, index=True)
    symbol = Column(String, index=True)
    price = Column(Float)
    volume = Column(Float)
    timestamp = Column(DateTime(timezone=True), default=func.now())

class MarketCandle(Base):
    __tablename__ = "market_candles"

    id = Column(BigInteger, primary_key=True, index=True)
    exchange = Column(String, index=True)
    symbol = Column(String, index=True)
    interval = Column(String)
    open = Column(Float)
    high = Column(Float)
    low = Column(Float)
    close = Column(Float)
    volume = Column(Float)
    timestamp = Column(DateTime(timezone=True))
