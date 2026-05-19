# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from clauseforge.api.routes import analysis, contracts, export
from clauseforge.core.config import settings
from clauseforge.llm.adapter import get_adapter
from clauseforge.storage.models import init_db

logging.basicConfig(level=settings.LOG_LEVEL)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting ClauseForge API...")
    init_db()

    # Check LLM availability
    try:
        adapter = get_adapter(settings.LLM_PROVIDER, settings)
        if not adapter.is_available():
            logger.warning(f"LLM Provider {settings.LLM_PROVIDER} is NOT available or model not pulled.")
    except Exception as e:
        logger.error(f"Error checking LLM availability: {e}")

    yield
    # Shutdown
    logger.info("Shutting down ClauseForge API...")


app = FastAPI(
    title="ClauseForge API",
    description="Constructed and Owned by Vecêstá.co. Open-source contract intelligence engine.",
    version="0.1.0",
    lifespan=lifespan
)

# CORS
origins = settings.CORS_ORIGINS.split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(contracts.router, prefix="/contracts", tags=["contracts"])
app.include_router(analysis.router, prefix="/analysis", tags=["analysis"])
app.include_router(export.router, prefix="/export", tags=["export"])

# UI
# app.mount("/static", StaticFiles(directory="clauseforge/ui/static"), name="static")
# templates = Jinja2Templates(directory="clauseforge/ui/templates")

@app.get("/")
async def root():
    return {"message": "Welcome to ClauseForge API", "attribution": "Constructed and Owned by Vecêstá.co"}
