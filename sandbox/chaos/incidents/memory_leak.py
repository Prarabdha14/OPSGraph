import requests
import time

def trigger_leak(iterations=30):
    """
    Specifically targets the worker-service to fill its memory.
    """
    url = "http://localhost:8002/work" 
    print(f"Starting Memory Leak Simulation on {url}")
    
    for i in range(iterations):
        try:
            r = requests.get(url)
            val = r.json().get('current_leak_size_mb')
            print(f"Step {i+1}: Worker Memory is now ~{val}MB")
            time.sleep(0.3)
        except Exception as e:
            print(f"Step {i+1}: FAILED (Is the service down?) - {e}")
            break

if __name__ == "__main__":
    trigger_leak()
