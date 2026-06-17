from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Lifespan context for startup/shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting TextToSQL application...")
    try:
        from app.database.connection import init_db
        await init_db()
    except Exception as e:
        logger.error(f"Error during database initialization: {e}")
    yield
    # Shutdown
    logger.info("Shutting down TextToSQL application...")
    try:
        from app.database.connection import close_db
        close_db()
    except Exception as e:
        logger.error(f"Error during database cleanup: {e}")

# Create FastAPI app
app = FastAPI(
    title="TextToSQL - AI-Powered SQL Generator",
    description="Convert natural language to SQL queries using LLM",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import and include routers
try:
    from app.api import routes
    app.include_router(routes.router, prefix="/api", tags=["queries"])
    
    from app.api.v1.endpoints import router as api_v1_router
    app.include_router(api_v1_router, prefix="/api/v1")
    
    from app.api.v1.auth import router as auth_router
    app.include_router(auth_router, prefix="/api/v1")
    
    logger.info("V1 endpoints and auth router mounted successfully at /api/v1")
except Exception as e:
    logger.warning(f"Could not load routes or endpoints: {e}")

# Health check endpoints
@app.get("/health")
async def health():
    return {"status": "healthy", "service": "TextToSQL"}

@app.get("/")
async def root():
    return {
        "name": "TextToSQL",
        "description": "AI-Powered SQL Query Generator",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "api_docs": "/docs",
            "generate_sql": "/api/generate",
            "validate_sql": "/api/validate"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=False)
