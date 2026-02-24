import asyncio
import time
from celery import Celery
from celery.schedules import crontab
from app.core.config import settings
from app.db.session import SessionLocal
from app.db.models.product import Product
from app.services.scraper.engine import scraper_engine
from app.services.scraper.selectors import SelectorRegistry
from app.services.product_service import ProductService
from app.core.logger import logger

celery_app = Celery("worker", broker=f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/0")

@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def monitor_single_product_task(self, product_id: int, url: str):
    """
    Harden task for a single product. 
    Using task per product for better granularity and parallelization.
    """
    start_time = time.time()
    db = SessionLocal()
    try:
        logger.info(f"Starting scheduled scrape for product {product_id}")
        
        selectors = SelectorRegistry.get_selectors(url)
        
        # Run async scraper
        scrape_result = asyncio.run(scraper_engine.scrape_product(url, selectors))
        
        # Use Service Layer to handle updates
        ProductService.update_product_price(db, product_id, scrape_result)
        
        duration = (time.time() - start_time) * 1000
        logger.info(f"Task completed for product {product_id} in {duration:.2f}ms")

    except Exception as exc:
        logger.error(f"Task failed for product {product_id}: {exc}. Retrying...")
        db.rollback()
        raise self.retry(exc=exc)
    finally:
        db.close()

@celery_app.task
def monitor_all_products_task():
    """
    Orchestrator task that spawns sub-tasks for each product.
    This prevents one slow/failing site from blocking the whole queue.
    """
    db = SessionLocal()
    try:
        active_products = db.query(Product).filter(Product.is_active == True).all()
        logger.info(f"Orchestrating scrape for {len(active_products)} products")
        
        for product in active_products:
            monitor_single_product_task.delay(product.id, product.url)
            
    except Exception as e:
        logger.error(f"Orchestrator task failed: {e}")
    finally:
        db.close()

# Configure Periodic Tasks
celery_app.conf.beat_schedule = {
    "run-price-monitor-every-hour": {
        "task": "app.worker.monitor_all_products_task",
        "schedule": crontab(minute=0, hour='*'),
    },
}
