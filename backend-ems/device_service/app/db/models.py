from sqlalchemy import Column, Integer, String, Float
from .database import Base

class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    max_consumption = Column(Float, nullable=False)
    description = Column(String, nullable=True)
    status = Column(String, nullable=True)
    user_id = Column(Integer, nullable=True)
