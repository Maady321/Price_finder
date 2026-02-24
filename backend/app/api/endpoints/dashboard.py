from typing import Any
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.api import deps
from app.db.models.product import Product, PriceHistory, ScrapeLog, Alert
from app.db.models.user import User
from app.schemas.dashboard import DashboardSummary, DashboardStats, PriceDropItem

router = APIRouter()

@router.get("/summary", response_model=DashboardSummary)
def get_dashboard_summary(
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user)
) -> Any:
    """
    Get summary data for the dashboard.
    """
    # 1. Stats
    total_products = db.query(Product).filter(Product.owner_id == current_user.id).count()
    active_alerts = db.query(Alert).filter(Alert.user_id == current_user.id, Alert.is_triggered == False).count()
    
    total_scrapes = db.query(ScrapeLog).join(Product).filter(Product.owner_id == current_user.id).count()
    success_scrapes = db.query(ScrapeLog).join(Product).filter(Product.owner_id == current_user.id, ScrapeLog.status == "success").count()
    success_rate = (success_scrapes / total_scrapes * 100) if total_scrapes > 0 else 100.0

    stats = DashboardStats(
        total_products=total_products,
        active_alerts=active_alerts,
        success_rate=round(success_rate, 2),
        total_scrapes=total_scrapes
    )

    # 2. Price Drops (Join PriceHistory to find biggest drops)
    # For simplicity, we'll just look at products with negative change_percentage in latest history
    drops_query = db.query(Product, PriceHistory).join(PriceHistory).filter(
        PriceHistory.change_percentage < 0
    ).order_by(PriceHistory.change_percentage.asc()).limit(5).all()

    top_drops = [
        PriceDropItem(
            id=p.id,
            title=p.title,
            old_price=round(p.current_price / (1 + h.change_percentage/100), 2),
            new_price=p.current_price,
            drop_percentage=round(abs(h.change_percentage), 2),
            category=p.category
        ) for p, h in drops_query
    ]

    # 3. Recent Activity
    recent_activity = db.query(Product).filter(Product.owner_id == current_user.id).order_by(Product.last_scraped_at.desc()).limit(5).all()

    return DashboardSummary(
        stats=stats,
        top_drops=top_drops,
        recent_activity=recent_activity
    )
