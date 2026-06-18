import json
import requests
import os
import sys
from concurrent.futures import ThreadPoolExecutor

URL = "http://localhost:8080/v1/logs"

def send_log(line):
    try:
        data = json.loads(line)
        # Hit the Go pipeline edge
        response = requests.post(URL, json=data, timeout=2)
        if response.status_code == 429:
            # Rate limited
            pass
    except Exception as e:
        pass

if __name__ == "__main__":
    file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mock_enterprise_logs.jsonl")
    
    if not os.path.exists(file_path):
        print(f"❌ Could not find {file_path}. Please run generate_logs.py first!")
        sys.exit(1)
        
    print(f"🚀 Replaying massive logs file from '{file_path}' to {URL}...")
    
    with open(file_path, "r") as f:
        lines = f.readlines()
        
    print(f"📥 Loaded {len(lines)} logs from memory cache.")
    
    # Dispatching 100 concurrent workers pounding the Go Edge non-blocking threads
    with ThreadPoolExecutor(max_workers=100) as executor:
        executor.map(send_log, lines)
        
    print("✅ Finished streaming entire enterprise file via HTTP POST dynamically!")
