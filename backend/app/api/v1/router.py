from fastapi import APIRouter
from app.api.v1 import (
    restaurantes, usuarios, categorias, platillos, 
    ingredientes, recetas, ventas, analisis_bcg, auth,
    analisis, reports  # <--- NUEVO
)

router = APIRouter()

# Autenticación
router.include_router(auth.router, prefix="/auth", tags=["Autenticación"])

# Módulos principales
router.include_router(restaurantes.router, prefix="/restaurantes", tags=["Restaurantes"])
router.include_router(usuarios.router, prefix="/usuarios", tags=["Usuarios"])
router.include_router(categorias.router, prefix="/categorias", tags=["Categorías"])
router.include_router(platillos.router, prefix="/platillos", tags=["Platillos"])
router.include_router(ingredientes.router, prefix="/ingredientes", tags=["Ingredientes"])
router.include_router(recetas.router, prefix="/recetas", tags=["Recetas"])
router.include_router(ventas.router, prefix="/ventas", tags=["Ventas"])
router.include_router(analisis_bcg.router, prefix="/analisis-bcg", tags=["Análisis BCG"])

# Análisis y costos
router.include_router(analisis.router, prefix="/analisis", tags=["Análisis"])

# 🔥 NUEVO: Reportes y dashboards
router.include_router(reports.router, prefix="/reports", tags=["Reportes y Dashboards"])