from sqlalchemy import Column, Integer, String, Float, DateTime, BigInteger, JSON, Boolean
from sqlalchemy.sql import func
from models.base import Base

class BackupHistory(Base):
    __tablename__ = "backup_history"
    id = Column(BigInteger, primary_key=True, index=True)
    backup_type = Column(String)
    status = Column(String)
    timestamp = Column(DateTime(timezone=True), default=func.now())

class SchedulerJob(Base):
    __tablename__ = "scheduler_job"
    id = Column(BigInteger, primary_key=True, index=True)
    job_name = Column(String, index=True)
    next_run_time = Column(DateTime(timezone=True))
    last_run_time = Column(DateTime(timezone=True))
    status = Column(String)

class HealthLog(Base):
    __tablename__ = "health_log"
    id = Column(BigInteger, primary_key=True, index=True)
    service_name = Column(String, index=True)
    status = Column(String)
    timestamp = Column(DateTime(timezone=True), default=func.now())
