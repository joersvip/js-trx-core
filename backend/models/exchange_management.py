from sqlalchemy import Column, Integer, String, Float, DateTime, BigInteger, JSON
from sqlalchemy.sql import func
from models.base import Base

class ExchangeStatus(Base):
    __tablename__ = "exchange_status"
    id = Column(BigInteger, primary_key=True, index=True)
    exchange = Column(String, index=True)
    status = Column(String)
    timestamp = Column(DateTime(timezone=True), default=func.now())

class ExchangeLatency(Base):
    __tablename__ = "exchange_latency"
    id = Column(BigInteger, primary_key=True, index=True)
    exchange = Column(String, index=True)
    latency_ms = Column(Float)
    timestamp = Column(DateTime(timezone=True), default=func.now())
