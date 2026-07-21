from sqlalchemy import Column, Integer, String, Float, DateTime, BigInteger, JSON
from sqlalchemy.sql import func
from models.base import Base

class Portfolio(Base):
    __tablename__ = "portfolio"
    id = Column(BigInteger, primary_key=True, index=True)
    uuid = Column(String, unique=True, index=True)
    name = Column(String)
    owner = Column(String)

class PortfolioAsset(Base):
    __tablename__ = "portfolio_asset"
    id = Column(BigInteger, primary_key=True, index=True)
    portfolio_id = Column(BigInteger, index=True)
    symbol = Column(String, index=True)
    quantity = Column(Float)
    entry_price = Column(Float)

class PortfolioHistory(Base):
    __tablename__ = "portfolio_history"
    id = Column(BigInteger, primary_key=True, index=True)
    portfolio_id = Column(BigInteger, index=True)
    equity = Column(Float)
    balance = Column(Float)
    timestamp = Column(DateTime(timezone=True), default=func.now())

class PortfolioRisk(Base):
    __tablename__ = "portfolio_risk"
    id = Column(BigInteger, primary_key=True, index=True)
    portfolio_id = Column(BigInteger, index=True)
    drawdown = Column(Float)
    volatility = Column(Float)
    sharpe = Column(Float)
    var = Column(Float)
