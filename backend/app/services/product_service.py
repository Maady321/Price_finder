from datetime import datetime
from sqlalchemy.orm import Session
from app.db.models.product import Product, PriceHistory, ScrapeLog, Alert
from app.core.logger import logger

class ProductService:
    @staticmethod
    def calculate_percentage_change(old_price: float, new_price: float) -> float:
        if not old_price or old_price == 0:
            return 0.0
        return ((new_price - old_price) / old_price) * 100

    @classmethod
    def update_product_price(cls, db: Session, product_id: int, scrape_data: dict):
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            return

        old_price = product.current_price
        new_price = scrape_data.get("price")
        
        # Log the scrape attempt
        log = ScrapeLog(
            product_id=product.id,
            status="success" if scrape_data["success"] else "failed",
            error_message=scrape_data.get("error"),
            response_time_ms=scrape_data.get("response_time_ms", 0)
        )
        db.add(log)

        if scrape_data["success"] and new_price is not None:
            percentage_change = cls.calculate_percentage_change(old_price, new_price)
            
            # Update product current state
            product.current_price = new_price
            product.last_scraped_at = datetime.now()
            
            # Update metadata if available
            if scrape_data.get("image_url"):
                product.image_url = scrape_data["image_url"]
            if scrape_data.get("category"):
                product.category = scrape_data["category"]
            if scrape_data.get("name") and not product.title:
                product.title = scrape_data["name"]

            # Record history
            history = PriceHistory(
                product_id=product.id,
                price=new_price,
                change_percentage=percentage_change
            )
            db.add(history)

            # Check for Price Drop Alerts
            if percentage_change < 0:
                logger.info(f"Price DROP detected for {product.title}: {percentage_change:.2f}%")
                cls.process_alerts(db, product, new_price)

        db.commit()

    @staticmethod
    def process_alerts(db: Session, product: Product, current_price: float):
        alerts = db.query(Alert).filter(
            Alert.product_id == product.id,
            Alert.is_triggered == False,
            Alert.threshold_price >= current_price
        ).all()
        
        for alert in alerts:
            # We would use alert.user.email now
            logger.info(f"ALERT TRIGGERED for product {product.title}")
            alert.is_triggered = True

    @staticmethod
    def get_products(db: Session, q: str = None, category: str = None, owner_id: int = None):
        query = db.query(Product)
        if owner_id:
            query = query.filter(Product.owner_id == owner_id)
        if q:
            query = query.filter(Product.title.ilike(f"%{q}%"))
        if category:
            query = query.filter(Product.category == category)
        return query.all()
