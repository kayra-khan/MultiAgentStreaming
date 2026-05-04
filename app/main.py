import json
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import chat
from app.config.settings import settings


def _generate_config_json():
    """Generate app/config/config.json from environment settings at startup."""
    config_path = Path(__file__).resolve().parent / "config" / "config.json"
    config = [{"api_type": "openai", "model": settings.openai_model, "api_key": settings.openai_api_key}]
    config_path.write_text(json.dumps(config, indent=2))


@asynccontextmanager
async def lifespan(app: FastAPI):
    _generate_config_json()
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])

# Include OpenAI-compatible API router
app.include_router(chat.openai_router, prefix="/v1", tags=["openai"])
