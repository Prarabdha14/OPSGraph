from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator
import uvicorn
import os
import structlog

structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ]
)
log = structlog.get_logger().bind(service="worker-service")

app = FastAPI(title="OpsGraph Flawed Worker Service")
Instrumentator().instrument(app).expose(app)

leaky_bucket = []

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.get("/work")
async def do_work():
    global leaky_bucket
    leaky_bucket.append("X" * (1024 * 1024)) 
    
    log.info("worker_processing_done", current_leak_mb=len(leaky_bucket))
    return {"status": "completed", "current_leak_size_mb": len(leaky_bucket)}

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8002))
    uvicorn.run(app, host="0.0.0.0", port=port)
