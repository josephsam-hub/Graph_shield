# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import alerts, graph, report, ingest
from app.graph.neo4j_client import neo4j
import threading
from app.kafka.consumer import start_consumer

app = FastAPI(title="GraphShield API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"],
    allow_methods=["*"], allow_headers=["*"])

app.include_router(alerts.router,  prefix="/alerts")
app.include_router(graph.router,   prefix="/graph")
app.include_router(report.router,  prefix="/report")
app.include_router(ingest.router,  prefix="/ingest")

@app.on_event("startup")
async def startup():
    neo4j.setup_schema()
    # Start Kafka consumer in background thread
    t = threading.Thread(target=start_consumer, daemon=True)
    t.start()

@app.get("/health")
def health():
    return {"status": "ok", "service": "graphshield"}

# Run: uvicorn app.main:app --reload --host 0.0.0.0 --port 8000