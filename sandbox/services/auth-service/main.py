from fastapi import FastAPI, HTTPException, Header
from prometheus_fastapi_instrumentator import Instrumentator
import uvicorn
import random
import asyncio
import os
import structlog

structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ]
)
log = structlog.get_logger().bind(service="auth-service")

app = FastAPI(title="OpsGraph Flawed Auth Service")
Instrumentator().instrument(app).expose(app)

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.get("/validate")
async def validate_token(authorization: str = Header(None)):
    if random.random() < 0.3:
        log.warning("auth_latency_spike", delay_sec=2.0)
        await asyncio.sleep(2.0)
    
    if random.random() < 0.1:
        log.error("auth_token_rejected", reason="simulated_flaw")
        raise HTTPException(status_code=401, detail="Unauthorized (simulated)")
    
    log.info("auth_validation_success")
    return {"status": "valid"}

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8001))
    uvicorn.run(app, host="0.0.0.0", port=port)
