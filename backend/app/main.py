from fastapi import FastAPI

from app.api.chapters import router as chapters_router
from app.api.health import router as health_router
from app.api.scripts import router as scripts_router


app = FastAPI(
    title="Novel2Script AI API",
    version="0.1.0",
)

app.include_router(chapters_router, prefix="/api")
app.include_router(health_router, prefix="/api")
app.include_router(scripts_router, prefix="/api")
