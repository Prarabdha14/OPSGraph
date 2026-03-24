import requests
from langchain.tools import tool

PROMETHEUS_URL = "http://localhost:9090/api/v1/query"

@tool
def query_prometheus(query: str):
    """Query local Prometheus for metrics (CPU, RAM, etc)."""
    try:
        response = requests.get(PROMETHEUS_URL, params={"query": query})
        data = response.json()
        history_query = f"increase({query}[5m])"
        hist_response = requests.get(PROMETHEUS_URL, params={"query": history_query})
        hist_data = hist_response.json()

        return {
            "current_value": data.get("data", {}).get("result", []),
            "increase_in_last_5m": hist_data.get("data", {}).get("result", []),
            "note": "If increase_in_last_5m is > 0 and 'current_value' is high, it likely indicates a LEAK."
        }
    except Exception as e:
        return f"Error querying Prometheus: {e}"
