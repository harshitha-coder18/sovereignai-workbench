from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.storage.database import initialize_database
from app.storage.audit_logger import audit_logger
from app.tools import register_tools

from app.api.chat import router as chat_router
from app.api.documents import router as documents_router
from app.api.system import router as system_router
from app.api.generators import router as generators_router
from app.api.file_preview import router as preview_router
from app.api.models import router as models_router
from app.api.audit import router as audit_router
from app.api.document_search import router as search_router

from app.api import backups
from app.api import sandbox_admin
from app.api import maintenance
from app.api import system_monitor
from app.api import diagnostics
from app.api import ollama_monitor

from app.utils.error_handler import register_error_handlers
from app.utils.security_middleware import RequestSecurityMiddleware
from app.utils.rate_limiter import RateLimitMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Initializing SovereignAI...")

    initialize_database()
    audit_logger.initialize()

    print("Database initialized.")
    print("Audit logging initialized.")
    print("Built-in tools registered.")
    print("SovereignAI startup completed.")

    yield

    print("SovereignAI shutting down...")


app = FastAPI(
    title=settings.PROJECT_NAME,
    description=settings.PROJECT_DESCRIPTION,
    version=settings.VERSION,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(RequestSecurityMiddleware)
app.add_middleware(RateLimitMiddleware)

register_error_handlers(app)


# Register each router exactly once.
app.include_router(chat_router)
app.include_router(documents_router)
app.include_router(system_router)
app.include_router(generators_router)
app.include_router(preview_router)
app.include_router(models_router)
app.include_router(audit_router)
app.include_router(search_router)

app.include_router(backups.router)
app.include_router(sandbox_admin.router)
app.include_router(maintenance.router)

app.include_router(system_monitor.router)
app.include_router(diagnostics.router)
app.include_router(ollama_monitor.router)


@app.get("/")
async def root():
    return {
        "project": settings.PROJECT_NAME,
        "message": "Private AI. Local Intelligence. Zero Data Leakage.",
        "status": "running",
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "project": settings.PROJECT_NAME,
        "version": settings.VERSION,
    }


@app.get("/api/v1")
async def api_info():
    return {
        "name": "SovereignAI API",
        "version": settings.VERSION,
        "docs": "/docs",
        "health": "/health",
        "system": "/api/v1/system",
    }
