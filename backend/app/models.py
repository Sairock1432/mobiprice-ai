from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(String(36), nullable=True, index=True)
    brand = Column(String, nullable=False)
    ram = Column(Float, nullable=False)
    rom = Column(Float, nullable=False)
    battery = Column(Float, nullable=False)
    display_inch = Column(Float, nullable=False)
    rear_camera = Column(Float, nullable=False)
    front_camera = Column(Float, nullable=False)
    processor_family = Column(String, nullable=False)
    predicted_price = Column(Float, nullable=False)
    price_low = Column(Float, nullable=False)
    price_high = Column(Float, nullable=False)
    price_segment = Column(String, nullable=False)
    model_name = Column(String, nullable=False)
    model_version = Column(String, nullable=False)
    details_json = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
