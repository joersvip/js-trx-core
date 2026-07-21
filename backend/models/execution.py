from sqlalchemy import Column, Integer, String, Float, DateTime, BigInteger, Boolean
from sqlalchemy.sql import func
from models.base import Base

class RiskSettings(Base):
    __tablename__ = "risk_settings"
    
    id = Column(Integer, primary_key=True, index=True)
    risk_percentage = Column(Float, default=1.0)
    max_daily_loss = Column(Float, default=5.0)
    max_drawdown = Column(Float, default=10.0)
    max_position = Column(Float, default=1000.0)
    auto_stop_trading = Column(Boolean, default=False)
    daily_profit_target = Column(Float, default=5.0)
    is_trading_stopped = Column(Boolean, default=False)

class OrderLog(Base):
    __tablename__ = "order_logs"
    
    id = Column(BigInteger, primary_key=True, index=True)
    exchange = Column(String, index=True)
    symbol = Column(String, index=True)
    order_type = Column(String)
    side = Column(String)
    price = Column(Float)
    quantity = Column(Float)
    status = Column(String) # PENDING, FILLED, REJECTED, FAILED
    api_order_id = Column(String, nullable=True)
    error_message = Column(String, nullable=True)
    timestamp = Column(DateTime(timezone=True), default=func.now())
