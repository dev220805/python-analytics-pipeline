from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from pydantic_settings import BaseSettings, SettingsConfigDict
import os

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/analytics"
    JWT_SECRET: str = "change_me"
    CORS_ORIGINS: list[str] = ["*"]
    # Read .env automatically
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()

engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

app = FastAPI(default_response_class=ORJSONResponse, title="Analytics API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency
from contextlib import contextmanager
@contextmanager
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Routers registration
from .routers import ingest, metrics, auth
from .routers import datasets as datasets_router
app.include_router(auth.router, prefix="/auth", tags=["auth"]) 
app.include_router(ingest.router, prefix="/ingest", tags=["ingest"]) 
app.include_router(metrics.router, prefix="/metrics", tags=["metrics"]) 
app.include_router(datasets_router.router, prefix="/data", tags=["data"]) 

# WebSocket manager for live metrics
class ConnectionManager:
    def __init__(self):
        self.active: set[WebSocket] = set()

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active.add(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active.discard(websocket)

    async def broadcast(self, message: dict):
        for ws in list(self.active):
            try:
                await ws.send_json(message)
            except WebSocketDisconnect:
                self.disconnect(ws)

manager = ConnectionManager()

@app.websocket("/ws/metrics")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()  # keep alive / ignore client messages
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.on_event("startup")
def on_startup():
    # Ensure tables exist at startup (for quickstart). Prefer Alembic in production.
    from .models import Base
    Base.metadata.create_all(engine)

@app.get("/health")
def health():
    return {"status": "ok"}
