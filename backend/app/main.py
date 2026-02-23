from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.database import get_db
from app.schemas.schemas import HealthCheck, APIResponse
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.PROJECT_VERSION,
    description="Hyperlocal climate risk intelligence platform for India",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/v1/auth/login")

# Include routers
from app.api.v1 import auth, locations, risk_assessments

# Include routers
app.include_router(auth.router)
app.include_router(locations.router)
app.include_router(risk_assessments.router)

# Health check endpoint
@app.get("/health", response_model=HealthCheck)
async def health_check(db: Session = Depends(get_db)):
    """Health check endpoint to verify system status"""
    try:
        # Test database connection
        db.execute("SELECT 1")
        database_connected = True
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        database_connected = False
    
    try:
        # Test Redis connection (if using)
        import redis
        r = redis.from_url(settings.REDIS_URL)
        r.ping()
        redis_connected = True
    except Exception as e:
        logger.warning(f"Redis connection failed: {e}")
        redis_connected = False
    
    return HealthCheck(
        status="healthy" if database_connected else "unhealthy",
        timestamp=datetime.utcnow(),
        version=settings.PROJECT_VERSION,
        database_connected=database_connected,
        redis_connected=redis_connected
    )

# Root endpoint
@app.get("/", response_model=APIResponse)
async def root():
    """Root endpoint with API information"""
    return APIResponse(
        success=True,
        message="Welcome to ClimateRisk AI API",
        data={
            "name": settings.PROJECT_NAME,
            "version": settings.PROJECT_VERSION,
            "description": "Hyperlocal climate risk intelligence platform for India",
            "documentation": "/docs",
            "health_check": "/health"
        }
    )

# API version 1 router
# This will be populated with actual routes in subsequent steps
@app.get("/api/v1")
async def api_v1_info():
    """API version 1 information"""
    return APIResponse(
        success=True,
        message="ClimateRisk AI API v1",
        data={
            "endpoints": {
                "auth": "/api/v1/auth",
                "users": "/api/v1/users",
                "locations": "/api/v1/locations",
                "risk": "/api/v1/risk",
                "portfolios": "/api/v1/portfolios"
            }
        }
    )

# Exception handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return APIResponse(
        success=False,
        message=exc.detail,
        error_code=f"HTTP_{exc.status_code}"
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    logger.error(f"Unhandled exception: {exc}")
    return APIResponse(
        success=False,
        message="Internal server error",
        error_code="INTERNAL_ERROR"
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info"
    )