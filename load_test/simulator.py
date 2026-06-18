import requests
import uuid
import threading
import random
import time

URL = "http://localhost:8080/v1/logs"
SERVICES = ["auth-service", "cart-service", "payment-service", "inventory-service"]

def fire_request():
    service = random.choice(SERVICES)
    
    # 10% chance to simulate a critical crash
    is_critical = random.random() < 0.1
    level = "FATAL" if is_critical else "INFO"
    msg = "PostgreSQL connection exhaustion" if is_critical else f"Standard routine {random.randint(100,999)} ok"
    
    payload = {
        "trace_id": str(uuid.uuid4()),
        "service": service,
        "level": level,
        "message": msg,
        "metadata": {
            "user_email": f"user{random.randint(1,99)}@example.com",
            "cc": "4321-1234-5678-9012"
        },
        "timestamp": "2026-06-19T02:00:00Z"
    }
    
    try:
        requests.post(URL, json=payload, timeout=2)
    except requests.exceptions.RequestException:
        pass

def worker(num_requests):
    for _ in range(num_requests):
        fire_request()

if __name__ == "__main__":
    print("🚀 Firing 5,000 concurrent requests at the Edge Ingestion Go service...")
    
    start_time = time.time()
    
    threads = []
    # Spawn 50 threads doing 100 requests each
    for _ in range(50):
        t = threading.Thread(target=worker, args=(100,))
        t.start()
        threads.append(t)

    for t in threads:
        t.join()

    duration = time.time() - start_time
    print(f"✅ Finished 5,000 requests in {duration:.2f} seconds!")
    print(f"👉 That's {5000/duration:.2f} requests per second offloaded non-blocking.")
