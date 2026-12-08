import os
from fastapi import FastAPI
import redis
from prometheus_fastapi_instrumentator import Instrumentator

REDIS_HOST = os.getenv("REDIS_HOST", "pulseboard-redis-headless")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD")

app = FastAPI(title="PulseBoard Backend")
Instrumentator().instrument(app).expose(app, endpoint="/metrics")

r = redis.Redis(
    host=REDIS_HOST, port=REDIS_PORT, 
    password=REDIS_PASSWORD,decode_responses=True)

@app.get("/health")
def health():
    try:
        r.ping()
        redis_status = "up"
    except Exception as exc:
        redis_status = f"error: {exc}"
    return {"service": "pulseboard-backend", "redis": redis_status}

@app.post("/hit")
def hit():
    count = r.incr("pulseboard:hits")
    return {"hits": count}

@app.get("/hits")
def get_hits():
    count = int(r.get("pulseboard:hits") or 0)
    return {"hits": count}