"""FastAPI application entry point for Portfolio Health Analysis Web App"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging

from config import settings

# Configure logging
logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Portfolio Health Analysis API",
    description="API for connecting to stock brokers, analyzing holdings, and providing portfolio health insights",
    version="1.0.0",
    debug=settings.DEBUG,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    """Check API health status"""
    return {
        "status": "ok",
        "version": "1.0.0",
        "environment": "development" if settings.DEBUG else "production",
    }


# API Root endpoint
@app.get("/", tags=["Root"])
async def root():
    """API information"""
    return {
        "name": "Portfolio Health Analysis API",
        "version": "1.0.0",
        "docs": "/docs",
        "openapi": "/openapi.json",
    }


# Error handler for 404
@app.get("/api/auth/health")
async def auth_health():
    """Auth module health check"""
    return {"status": "ready", "module": "authentication"}


# Placeholder endpoints (to be implemented)
# from auth import router as auth_router
# from portfolio import router as portfolio_router
# app.include_router(auth_router)
# app.include_router(portfolio_router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host=settings.BACKEND_HOST,
        port=settings.BACKEND_PORT,
        reload=settings.DEBUG,
    )
