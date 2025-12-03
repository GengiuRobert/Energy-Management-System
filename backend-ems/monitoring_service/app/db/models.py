from sqlalchemy import Column, Integer, String, DateTime, Float, UniqueConstraint
from .database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    role = Column(String)

class Device(Base):
    __tablename__ = "devices"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    user_id = Column(Integer, index=True, default=0)
    max_consumption = Column(Float, nullable=True) 

class HourlyConsumption(Base):
    __tablename__ = "hourly_consumption"
    id = Column(Integer, primary_key=True, autoincrement=True)
    device_id = Column(Integer, index=True, nullable=False)
    timestamp_hour = Column(DateTime, index=True, nullable=False)
    total_consumption = Column(Float, nullable=False, default=0.0)
    
    __table_args__ = (
        UniqueConstraint('device_id', 'timestamp_hour', name='_device_hour_uc'),
    )

class Notification(Base):
    __tablename__ = "notifications"
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, index=True, nullable=False)
    device_id = Column(Integer, nullable=False)
    timestamp = Column(DateTime, nullable=False)
    message = Column(String, nullable=False)
    is_read = Column(Integer, default=0) 