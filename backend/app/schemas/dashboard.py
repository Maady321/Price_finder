from typing import List, Optional
from pydantic import BaseModel
from app.schemas.product import Product

class DashboardStats(BaseModel):
    total_products: int
    active_alerts: int
    success_rate: float
    total_scrapes: int

class PriceDropItem(BaseModel):
    id: int
    title: str
    old_price: float
    new_price: float
    drop_percentage: float
    category: Optional[str]

class DashboardSummary(BaseModel):
    stats: DashboardStats
    top_drops: List[PriceDropItem]
    recent_activity: List[Product]
