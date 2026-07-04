import time
import uuid
import logging
from collections import deque

from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

EMAIL = "25f1002209@ds.study.iitm.ac.in"

app = FastAPI()
start_time = time.time()
http_requests_total = Counter("http_requests_total","Total HTTP Requests")
logs = deque(maxlen=1000)
logging.basicConfig(level=logging.INFO)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    request_id = str(uuid.uuid4())
    response = await call_next(request)
    http_requests_total.inc()
    entry = {
        "level":"INFO",
        "ts":time.time(),
        "path":request.url.path,
        "request_id":request_id
    }
    logs.append(entry)
    logging.info(entry)
    response.headers["X-Request-ID"] = request_id
    return response

@app.get("/work")
async def work(n:int=1):
    s=0
    for i in range(n):
        s+=i
    return {"email":EMAIL,"done":n}

@app.get("/metrics")
async def metrics():
    return PlainTextResponse(generate_latest().decode(), media_type=CONTENT_TYPE_LATEST)

@app.get("/healthz")
async def healthz():
    return {"status":"ok","uptime_s":time.time()-start_time}

@app.get("/logs/tail")
async def logs_tail(limit:int=10):
    limit=max(1,min(limit,100))
    return list(logs)[-limit:]
