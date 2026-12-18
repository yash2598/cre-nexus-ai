from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from src.infrastructure.config import settings
from src.infrastructure.db.session import admin_engine, readonly_engine


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    yield
    await admin_engine.dispose()
    await readonly_engine.dispose()


app = FastAPI(
    title="cre-nexus-ai API",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/v1/health")
async def health_check() -> dict[str, str]:
    async with readonly_engine.connect() as conn:
        await conn.execute(text("SELECT 1"))
    return {"status": "ok", "db_readonly": "connected"}