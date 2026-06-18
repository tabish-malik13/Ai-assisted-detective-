import json
import uuid
import random
from datetime import datetime, timedelta
import os

SERVICES = [
    "auth-service", "cart-service", "payment-service", 
    "inventory-service", "user-profile-service", "recommendation-service"
]

MESSAGES_INFO = [
    "User authentication successful.",
    "Item added to cart securely.",
    "Inventory check passed.",
    "User profile updated.",
    "Recommendation engine completed batch."
]

MESSAGES_ERROR = [
    "Failed to reach downstream caching layer.",
    "Payment gateway timed out.",
    "Invalid token signatures.",
]

MESSAGES_FATAL = [
    "PostgreSQL connection exhaustion. FATAL CRASH.",
    "OOMKilled - out of memory gracefully terminating.",
    "Deadlock detected in transactional commit.",
    "Segmentation fault (core dumped)."
]

EMAILS = ["test1@gmail.com", "admin@prod.com", "user.123@enterprise.org", "bot@internal.net", "ceo@company.com"]
CCS = ["4321-1234-5678-9012", "5555-4444-3333-2222", "1111-2222-3333-4444", "9999-8888-7777-6666"]

def generate_log(timestamp):
    # Determine log level weights
    rand = random.random()
    if rand < 0.05:
        level = "FATAL"
        msg = random.choice(MESSAGES_FATAL)
    elif rand < 0.15:
        level = "ERROR"
        msg = random.choice(MESSAGES_ERROR)
    elif rand < 0.35:
        level = "DEBUG"
        msg = f"Routine background task {random.randint(100,200)} executed."
    else:
        level = "INFO"
        msg = random.choice(MESSAGES_INFO)

    metadata = {}
    
    # Simulate a bug where PII leaks into logs 20% of the time dynamically
    if random.random() < 0.2:
        metadata["user_email"] = random.choice(EMAILS)
        if random.random() < 0.5:
            metadata["credit_card_tx"] = f"Processed {random.choice(CCS)}"
            
    payload = {
        "trace_id": f"trace-{str(uuid.uuid4())[:13]}",
        "service": random.choice(SERVICES),
        "level": level,
        "message": msg,
        "metadata": metadata,
        "timestamp": timestamp.isoformat()
    }
    return payload

if __name__ == "__main__":
    NUM_LOGS = 50000
    OUTPUT_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mock_enterprise_logs.jsonl")
    
    print(f"Generating {NUM_LOGS} realistic enterprise logs to {OUTPUT_FILE}...")
    
    start_time = datetime.now() - timedelta(days=2) # start simulating logs from 2 days ago
    
    with open(OUTPUT_FILE, "w") as f:
        for i in range(NUM_LOGS):
            # Advance time by roughly 10ms to 200ms per log
            start_time += timedelta(milliseconds=random.randint(10, 200))
            log = generate_log(start_time)
            f.write(json.dumps(log) + "\n")
            
    file_size_mb = os.path.getsize(OUTPUT_FILE) / (1024 * 1024)
    print(f"✅ Generated {NUM_LOGS} logs dynamically to disk!")
    print(f"📂 File size: {file_size_mb:.2f} MB")
