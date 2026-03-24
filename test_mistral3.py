import requests, os, json
from dotenv import load_dotenv
load_dotenv()

MISTRAL_API_KEY = os.environ.get("MISTRAL_API_KEY")

headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {MISTRAL_API_KEY}"
}

payload = {
  "model": "mistral-large-latest",
  "messages": [
    {"role": "user", "content": "Query Prometheus for workers"},
    {"role": "assistant", "tool_calls": [{"id": "abcdef123", "function": {"name": "query_prometheus", "arguments": "{}"}}]},
    {"role": "tool", "tool_call_id": "abcdef123", "name": "query_prometheus", "content": "Done with value 5"}
  ]
}

res = requests.post("https://api.mistral.ai/v1/chat/completions", headers=headers, json=payload)
print(res.status_code)
print(res.text)
