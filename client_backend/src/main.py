import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from starlette.responses import JSONResponse

from src.core.logging import setup_logging, get_logger
from src.core.middleware import InputSanitizationMiddleware, SecurityHeadersMiddleware
from src.database.core import create_db, DatabaseError
from src.core.settings import get_settings, SettingsError
from src.auth.controller import router as auth_router
from src.users.controller import router as users_router
from src.roles.controller import router as roles_router
from src.permissions.controller import router as permissions_router
from src.developers.controller import router as developers_router
from src.clients.controller import router as clients_router
from src.projects.controller import router as projects_router
from src.reports.controller import router as reports_router

# Initialize logging first
setup_logging()
logger = get_logger(__name__)

# Initialize settings and validate configuration
try:
    settings = get_settings()
    logger.info(f"Application starting in {settings.environment} environment")
except SettingsError as e:
    logger.critical(f"Configuration error: {e}")
    raise SystemExit(1)

app = FastAPI(
    title="Freelancer Project Management System",
    description="A robust project management API with RBAC",
    version="1.0.0",
)

# Security middleware (order matters - security headers should be last)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(InputSanitizationMiddleware, max_content_length=10 * 1024 * 1024)  # 10MB

# Trusted host middleware for production
if settings.environment == "production":
    trusted_hosts = os.getenv("TRUSTED_HOSTS", "*").split(",")
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=[host.strip() for host in trusted_hosts if host.strip()]
    )

# CORS middleware
cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173,http://127.0.0.1:5500").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in cors_origins if o.strip()],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH"],  # More restrictive than "*"
    allow_headers=["Authorization", "Content-Type", "Accept", "Idempotency-Key"],  # Specific headers
)

@app.exception_handler(DatabaseError)
async def database_exception_handler(request, exc: DatabaseError):
    """Handle database-related exceptions."""
    logger.error(f"Database error on {request.url}: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Database operation failed. Please try again later."}
    )

@app.exception_handler(SettingsError)
async def settings_exception_handler(request, exc: SettingsError):
    """Handle settings-related exceptions."""
    logger.error(f"Settings error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Configuration error. Please contact support."}
    )

@app.exception_handler(ValueError)
async def validation_exception_handler(request, exc: ValueError):
    """Handle validation errors from input sanitization."""
    logger.warning(f"Validation error on {request.url}: {exc}")
    return JSONResponse(
        status_code=400,
        content={"detail": str(exc)}
    )

@app.on_event("startup")
async def on_startup():
    """Initialize application on startup."""
    try:
        logger.info("Application startup initiated")
        
        # In dev, allow auto table creation; in prod, use Alembic
        if os.getenv("AUTO_CREATE_TABLES", "false").lower() == "true":
            logger.info("Auto-creating database tables")
            create_db()
        
        logger.info("Application startup completed successfully")
    except Exception as e:
        logger.critical(f"Failed to start application: {e}")
        raise

@app.on_event("shutdown")
async def on_shutdown():
    """Cleanup on application shutdown."""
    logger.info("Application shutdown initiated")


@app.get("/")
async def root():
    """Root endpoint for health check."""
    return {"message": "Project Management API is running", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring."""
    return {"status": "healthy", "environment": settings.environment}

# Include routers
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(roles_router)
app.include_router(permissions_router)
app.include_router(developers_router)
app.include_router(clients_router)
app.include_router(projects_router)
app.include_router(reports_router)
