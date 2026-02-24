import requests
import time
import os
import psutil
from concurrent.futures import ThreadPoolExecutor

BASE_URL = "http://localhost:8000/api/v1"

def get_memory_usage():
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / (1024 * 1024) # MB

def add_dummy_product(i):
    # Using a variety of URLs to simulate load (Amazon/Example)
    url = f"{BASE_URL}/products/"
    payload = {
        "title": f"Stress Test Product {i}",
        "url": f"https://example.com/product-{i}",
        "target_price": 500.0,
        "currency": "INR"
    }
    try:
        response = requests.post(url, json=payload, timeout=10)
        return response.status_code
    except Exception as e:
        return str(e)

def run_stress_test(num_products=20):
    print(f"🚀 Starting Stress Test with {num_products} products...")
    start_memory = get_memory_usage()
    start_time = time.time()

    with ThreadPoolExecutor(max_workers=5) as executor:
        results = list(executor.map(add_dummy_product, range(num_products)))

    end_time = time.time()
    end_memory = get_memory_usage()

    success_count = [r for r in results if r == 200]
    
    print("\n--- Stress Test Report ---")
    print(f"Total Products Attempted: {num_products}")
    print(f"Successful Creations: {len(success_count)}")
    print(f"Time Taken: {end_time - start_time:.2f} seconds")
    print(f"Initial Memory Usage: {start_memory:.2f} MB")
    print(f"Final Memory Usage: {end_memory:.2f} MB")
    print(f"Memory Growth: {end_memory - start_memory:.2f} MB")
    print("--------------------------\n")
    print("Note: Now check the Celery logs to see the background monitor tasks triggering.")

if __name__ == "__main__":
    # Ensure uvicorn is running before executing this
    try:
        run_stress_test()
    except Exception as e:
        print(f"Error: {e}. Is the FastAPI server running at {BASE_URL}?")
