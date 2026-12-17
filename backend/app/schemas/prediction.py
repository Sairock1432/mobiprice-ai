from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class SmartphoneSpec(BaseModel):
    brand: str = Field(min_length=1)
    ram: float = Field(gt=0, le=64)
    rom: float = Field(gt=0, le=1024)
    battery: float = Field(gt=0, le=10000)
    display_inch: float = Field(gt=2, le=10)
    rear_camera: float = Field(ge=0, le=300)
    front_camera: float = Field(ge=0, le=100)
    processor_family: str = Field(min_length=1)


class SimilarSmartphone(BaseModel):
    model: str
    brand: str
    price: float
    ram: float
    rom: float
    battery: float
    display_inch: float


class PredictionResponse(BaseModel):
    id: Optional[int] = None
    estimated_price: float
    price_low: float
    price_high: float
    price_segment: str
    specifications: SmartphoneSpec
    factors: list[dict]
    similar_smartphones: list[SimilarSmartphone]
    model_name: str
    model_version: str
    timestamp: datetime
    warning: Optional[str] = None


class CompareRequest(BaseModel):
    smartphones: list[SmartphoneSpec] = Field(min_length=2, max_length=3)
