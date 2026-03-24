import requests
from langchain.tools import tool

LOKI_URL = "http://localhost:3100/loki/api/v1/query_range"

@tool
def query_loki(query: str, limit: int = 30):
    """Query Loki logs using LogQL."""
    try:
        params = {"query": query, "limit": limit, "direction": "backward"}
        response = requests.get(LOKI_URL, params=params)
        
        # 1. Catch HTTP errors (404, 500, etc)
        if response.status_code != 200:
            return f"Loki Error {response.status_code}: {response.text}"
            
        # 2. Catch JSON parsing errors (The "Expecting value" bug)
        try:
            data = response.json()
        except ValueError:
            return f"Loki returned non-JSON response: {response.text[:200]}"

        results = data.get('data', {}).get('result', [])
        if not results:
            return "No logs found. Try a broader query."
            
        clean_logs = []
        for r in results:
            for val in r.get('values', []):
                clean_logs.append(val[1])
        return clean_logs
    except Exception as e:
        return f"Tool Error: {e}"
