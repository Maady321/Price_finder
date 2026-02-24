from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api import deps
from app.db.models.product import Alert as AlertModel
from app.schemas.product import Alert, AlertCreate

router = APIRouter()

@router.get("/", response_model=List[Alert])
def read_alerts(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve alerts.
    """
    alerts = db.query(AlertModel).offset(skip).limit(limit).all()
    return alerts

@router.post("/", response_model=Alert)
def create_alert(
    *,
    db: Session = Depends(deps.get_db),
    alert_in: AlertCreate,
) -> Any:
    """
    Create new alert.
    """
    alert = AlertModel(
        product_id=alert_in.product_id,
        email=alert_in.email,
        threshold_price=alert_in.threshold_price
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return alert
