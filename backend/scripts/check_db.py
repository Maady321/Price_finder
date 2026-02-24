from app.db.session import SessionLocal
from app.db.models.product import Product, PriceHistory, ScrapeLog

def check_db_stats():
    db = SessionLocal()
    try:
        product_count = db.query(Product).count()
        history_count = db.query(PriceHistory).count()
        logs_count = db.query(ScrapeLog).count()
        
        print("\n--- Database Statistics ---")
        print(f"Total Products: {product_count}")
        print(f"Total Price History Records: {history_count}")
        print(f"Total Scrape Logs: {logs_count}")
        print("---------------------------\n")
        
        if product_count > 0:
            print("Recent Products:")
            for p in db.query(Product).limit(5).all():
                print(f"- ID: {p.id} | {p.title} | Current Price: {p.current_price}")
    except Exception as e:
        print(f"❌ Error connecting to database: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    check_db_stats()
