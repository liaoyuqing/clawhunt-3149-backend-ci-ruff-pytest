"""ASGI entrypoint of the sample backend."""

from __future__ import annotations

from fastapi import FastAPI

from app.api.routes import router

app = FastAPI(
    title="Membership Space Platform Backend",
    version="0.1.0",
    description="Minimal sample backend proving the CI pipeline end to end.",
)
app.include_router(router)
