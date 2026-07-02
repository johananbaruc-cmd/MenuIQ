from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from app.database import get_db, engine
from app.models import Base
from app.config import settings
from app.api.v1.router import router
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 🔥 Configuración de seguridad para Swagger
security_scheme = HTTPBearer(
    auto_error=True,
    description="Ingresa tu token JWT con el formato: Bearer <token>"
)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.API_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    description="API para MenuIQ - Ingeniería de menús para restaurantes",
    swagger_ui_parameters={
        "persistAuthorization": True,
        "displayRequestDuration": True,
    }
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir router
app.include_router(router, prefix="/api/v1")

# Crear tablas al iniciar
if settings.DEBUG:
    @app.on_event("startup")
    async def startup():
        logger.info("🚀 Iniciando MenuIQ API...")
        try:
            Base.metadata.create_all(bind=engine)
            logger.info("✅ Tablas creadas/verificadas")
        except Exception as e:
            logger.error(f"❌ Error: {e}")

# Endpoints básicos
@app.get("/")
async def root():
    return {
        "message": "Bienvenido a MenuIQ API",
        "version": settings.API_VERSION,
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/health")
async def health_check(db: Session = Depends(get_db)):
    try:
        db.execute("SELECT 1")
        return {
            "status": "healthy",
            "database": "connected",
            "api_version": settings.API_VERSION
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e)
        }