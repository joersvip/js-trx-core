from sqlalchemy import Column, Integer, String, Float, DateTime, BigInteger, JSON
from sqlalchemy.sql import func
from models.base import Base

class Backtest(Base):
    __tablename__ = "backtest"
    id = Column(BigInteger, primary_key=True, index=True)
    strategy_name = Column(String)
    symbol = Column(String)
    start_date = Column(DateTime)
    end_date = Column(DateTime)
    initial_capital = Column(Float)
    final_equity = Column(Float)
    net_profit = Column(Float)
    max_drawdown = Column(Float)
    sharpe_ratio = Column(Float)
    timestamp = Column(DateTime(timezone=True), default=func.now())

class BacktestTrade(Base):
    __tablename__ = "backtest_trade"
    id = Column(BigInteger, primary_key=True, index=True)
    backtest_id = Column(BigInteger, index=True)
    symbol = Column(String)
    side = Column(String)
    entry_price = Column(Float)
    exit_price = Column(Float)
    quantity = Column(Float)
    profit = Column(Float)
    timestamp = Column(DateTime)
