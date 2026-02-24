from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, HttpUrl

# Product Schemas
class ProductBase(BaseModel):
    title: Optional[str] = None
    url: HttpUrl
    target_price: Optional[float] = None
    currency: str = "INR"
    image_url: Optional[str] = None
    category: Optional[str] = None
    brand: Optional[str] = None

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    title: Optional[str] = None
    target_price: Optional[float] = None
    is_active: Optional[bool] = None

class Product(ProductBase):
    id: int
    current_price: Optional[float]
    last_scraped_at: Optional[datetime]
    created_at: datetime
    is_active: bool

    class Config:
        from_attributes = True

# Price History Schemas
class PriceHistory(BaseModel):
    id: int
    price: float
    timestamp: datetime

    class Config:
        from_attributes = True

# Alert Schemas
class AlertBase(BaseModel):
    email: str
    threshold_price: float

class AlertCreate(AlertBase):
    product_id: int

class Alert(AlertBase):
    id: int
    product_id: int
    is_triggered: bool
    created_at: datetime

    class Config:
        from_attributes = True
