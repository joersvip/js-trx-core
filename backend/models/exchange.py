from sqlalchemy import Column, Integer, String, Boolean
from models.base import Base

class ExchangeConfig(Base):
    __tablename__ = "exchange_configs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    is_active = Column(Boolean, default=False)
    api_key = Column(String, nullable=True)
    api_secret = Column(String, nullable=True)
