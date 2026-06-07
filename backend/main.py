"""
LexGuard V3 - Main Application
AI-powered legal contract risk analysis for tier 2/3 Indian cities.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import analyze, chat
from models.schemas import ErrorResponse, HealthResponse
from services.vector_store import get_vector_store
from services.embedder import is_model_loaded
from services.llm_client import get_llm_client


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    # Startup
    try:
        vs = get_vector_store()
        print(f"Vector store initialized: {vs is not None}")
    except Exception as e:
        print(f"Vector store init skipped: {e}")

    try:
        llm = get_llm_client()
        print(f"LLM client initialized: {llm is not None}")
    except Exception as e:
        print(f"LLM client init skipped: {e}")

    yield

    # Shutdown
    print("Shutting down LexGuard V3...")


app = FastAPI(
    title="LexGuard V3",
    description="AI-powered legal contract risk analysis for Indian contracts",
    version="3.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(analyze.router)
app.include_router(chat.router)


@app.get("/health", response_model=HealthResponse, tags=["system"])
async def health_check():
    """Health check endpoint."""
    model_ready = False
    try:
        model_ready = is_model_loaded()
    except Exception:
        pass

    vs_ready = False
    try:
        vs = get_vector_store()
        vs_ready = vs is not None
    except Exception:
        pass

    return HealthResponse(
        status="healthy",
        version="3.0.0",
        model_loaded=model_ready,
        vector_store_ready=vs_ready,
    )


@app.get("/", tags=["system"])
async def root():
    """Root endpoint — redirect to docs."""
    return {"message": "LexGuard V3 is running. Visit /docs for API documentation."}