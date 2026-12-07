from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.api.auth import router as auth_router
from app.api.chat import router as chat_router
from app.api.collections import router as collections_router
from app.api.memory import router as memory_router
from app.core.config import settings
from app.database.database import Base, engine
import app.database.base

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.APP_NAME, version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(memory_router, prefix="/api/v1")
app.include_router(collections_router, prefix="/api/v1")
app.include_router(chat_router, prefix="/api")
app.include_router(auth_router, prefix="/api")


@app.get("/", tags=["health"])
def home():
    return {"message": "OmniMemory API is running"}




@app.get("/health/live", tags=["health"])
def health_live():
    return {"status": "alive"}


@app.get("/health/ready", tags=["health"])
def health_ready():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError as error:
        raise HTTPException(status_code=503, detail="Database is unavailable") from error
    return {"status": "ready", "database": "connected"}
