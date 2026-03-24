import requests
import time

def trigger_db_exhaustion(iterations=50):
    
    url = "http://localhost:8001/validate?token=chaos-test"
    print(f" Starting DB Exhaustion: Hitting {url}")
    
    for i in range(iterations):
        try:
            start_time = time.time()
            resp = requests.get(url)
            duration = time.time() - start_time
            print(f"[{i+1}/{iterations}] Latency: {duration:.2f}s | Status: {resp.status_code}")
        except Exception as e:
            print(f"Error: {e}")
