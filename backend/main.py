from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn

from utils.database import init_db
from utils.logger import log_event
from api import models, metrics, auto_fix


@asynccontextmanager
async def lifespan(app: FastAPI):
    
    log_event("STARTUP", "Initializing ML Ops Studio...")
    init_db()
    log_event("STARTUP", "Database initialized successfully")
    yield
    log_event("SHUTDOWN", "ML Ops Studio shutting down")


app = FastAPI(
    title="ML Ops Studio API",
    description="Self-Healing Model Deployment Platform",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(models.router)
app.include_router(metrics.router)
app.include_router(auto_fix.router)


@app.get("/")
def root():
    return {
        "message": "ML Ops Studio API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "mlops-studio"
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
