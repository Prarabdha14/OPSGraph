import requests
import time
import sys

def trigger_leak(iterations=50, delay=0.5):
    url = "http://localhost:8000/process"
    print(f"Starting Chaos: Triggering Memory Leak on {url}")
    print(f"Target: +{iterations}MB of RAM leak")
    
    for i in range(iterations):
        try:
            resp = requests.get(url, timeout=5)
            if resp.status_code == 200:
                data = resp.json()
                leak = data.get("worker_result", {}).get("current_leak_size_mb", "?")
                print(f"[{i+1}/{iterations}] Request Success! Current Leak: {leak}MB")
            else:
                print(f"[{i+1}/{iterations}] Request Failed with status: {resp.status_code}")
        except Exception as e:
            print(f"[{i+1}/{iterations}] Error: {str(e)}")
        
        time.sleep(delay)
    
    print("\nLeak Simulation Finished. Check Grafana!")

if __name__ == "__main__":
    trigger_leak()
