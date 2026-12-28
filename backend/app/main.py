import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.demo_graph import router as demo_graph_router
from app.api.health import router as health_router
from app.api.threat_trace import router as threat_trace_router

app = FastAPI(title="LLM Llamas")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")],
    allow_methods=["GET", "POST"],
)
app.include_router(health_router)
app.include_router(demo_graph_router)
app.include_router(threat_trace_router)
