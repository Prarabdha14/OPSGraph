from fastapi import FastAPI, HTTPException
from prometheus_fastapi_instrumentator import Instrumentator
import uvicorn
import random
import os
import httpx
import structlog

structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ]
)
log = structlog.get_logger().bind(service="api-service")

app = FastAPI(title="OpsGraph Broken API")
Instrumentator().instrument(app).expose(app)

AUTH_URL = os.getenv("AUTH_SERVICE_URL", "http://localhost:8001")
WORKER_URL = os.getenv("WORKER_SERVICE_URL", "http://localhost:8002")

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.get("/process")
async def process_request():
    log.info("process_started", endpoint="/process")
    
    async with httpx.AsyncClient() as client:
        try:
            auth_resp = await client.get(f"{AUTH_URL}/validate", timeout=5.0)
            if auth_resp.status_code != 200:
                log.error("auth_failed", status_code=auth_resp.status_code, url=AUTH_URL)
                raise HTTPException(status_code=401, detail="Auth rejected request")
            log.info("auth_success")
        except Exception as e:
            log.error("auth_unreachable", error=str(e), url=AUTH_URL)
            raise HTTPException(status_code=503, detail="Auth Service error")

        try:
            worker_resp = await client.get(f"{WORKER_URL}/work", timeout=5.0)
            worker_data = worker_resp.json()
            log.info("worker_success", leak_size=worker_data.get("current_leak_size_mb"))
        except Exception as e:
            log.error("worker_error", error=str(e), url=WORKER_URL)
            raise HTTPException(status_code=503, detail="Worker Service error")

    log.info("process_completed", status="success")
    return {"status": "success", "worker_result": worker_data}

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
