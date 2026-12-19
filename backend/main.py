"""FastAPI application entry point."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from config import settings
from database import engine
from routers import reports, vehicle, damage, price, negotiate, upload
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="ClearCar API",
    description="AI-powered used car intelligence platform for India",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

# Include routers
app.include_router(reports.router, prefix="/api/v1/report", tags=["Reports"])
app.include_router(vehicle.router, prefix="/api/v1/vehicle", tags=["Vehicle"])
app.include_router(damage.router, prefix="/api/v1/damage", tags=["Damage"])
app.include_router(price.router, prefix="/api/v1/price", tags=["Price"])
app.include_router(negotiate.router, prefix="/api/v1/negotiate", tags=["Negotiate"])
app.include_router(upload.router, prefix="/api/v1/upload", tags=["Upload"])


@app.get("/")
def root():
    """Root endpoint."""
    return {
        "message": "ClearCar API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
def health_check():
    """Health check endpoint: healthy only when the database answers."""
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return JSONResponse(status_code=503, content={"status": "unhealthy"})
    return {"status": "healthy"}


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "data": None,
            "error": "Internal server error"
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
