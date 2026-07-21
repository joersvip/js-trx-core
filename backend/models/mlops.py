from sqlalchemy import Column, Integer, String, Float, DateTime, BigInteger, JSON, Boolean
from sqlalchemy.sql import func
from models.base import Base

class ModelRegistry(Base):
    __tablename__ = "model_registry"
    id = Column(BigInteger, primary_key=True, index=True)
    uuid = Column(String, unique=True, index=True)
    name = Column(String)
    algorithm = Column(String)
    owner = Column(String)
    created_at = Column(DateTime(timezone=True), default=func.now())

class ModelVersion(Base):
    __tablename__ = "model_version"
    id = Column(BigInteger, primary_key=True, index=True)
    model_id = Column(BigInteger, index=True)
    version = Column(String)
    hash = Column(String)
    status = Column(String) # active, inactive, archived
    performance_metrics = Column(JSON)
    created_at = Column(DateTime(timezone=True), default=func.now())

class FeatureStore(Base):
    __tablename__ = "feature_store"
    id = Column(BigInteger, primary_key=True, index=True)
    feature_name = Column(String, index=True)
    version = Column(String)
    value = Column(Float)
    timestamp = Column(DateTime(timezone=True), index=True)

class MarketRegime(Base):
    __tablename__ = "market_regime"
    id = Column(BigInteger, primary_key=True, index=True)
    regime_name = Column(String)
    confidence = Column(Float)
    timestamp = Column(DateTime(timezone=True), default=func.now())

class XAIReport(Base):
    __tablename__ = "xai_report"
    id = Column(BigInteger, primary_key=True, index=True)
    decision_id = Column(BigInteger, index=True)
    model_version_id = Column(BigInteger, index=True)
    feature_importance = Column(JSON)
    reasoning = Column(String)
    timestamp = Column(DateTime(timezone=True), default=func.now())
