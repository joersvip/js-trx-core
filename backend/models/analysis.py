from sqlalchemy import Column, Integer, String, Float, DateTime, BigInteger, JSON
from sqlalchemy.sql import func
from models.base import Base

class AIDecision(Base):
    __tablename__ = "ai_decisions"

    id = Column(BigInteger, primary_key=True, index=True)
    exchange = Column(String, index=True)
    symbol = Column(String, index=True)
    action = Column(String) # BUY, SELL, HOLD
    confidence = Column(Float)
    risk_score = Column(Float)
    reason = Column(String)
    indicators = Column(JSON)
    timestamp = Column(DateTime(timezone=True), default=func.now())
