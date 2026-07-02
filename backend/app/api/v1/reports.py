"""
Endpoints para reportes y dashboards
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import date, timedelta
from uuid import UUID
import logging

from app.database import get_db
from app.models.usuario import Usuario
from app.core.dependencies import get_current_user
from app.core.reports import (
    get_ventas_por_periodo,
    get_tendencias_ventas,
    get_top_platillos,
    get_ventas_por_categoria,
    get_analisis_rentabilidad,
    get_dashboard_kpis
)

router = APIRouter()
logger = logging.getLogger(__name__)

@router.get("/dashboard/")
def get_dashboard(
    dias: int = Query(30, ge=1, le=365),
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtiene el dashboard completo con KPIs principales
    """
    try:
        dashboard = get_dashboard_kpis(db, current_user.restaurant_id, dias)
        return {
            "restaurant_id": str(current_user.restaurant_id),
            **dashboard
        }
    except Exception as e:
        logger.error(f"Error generando dashboard: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error generando dashboard: {str(e)}")

@router.get("/ventas/periodo/")
def get_report_ventas_periodo(
    fecha_inicio: date = Query(..., description="Fecha inicio (YYYY-MM-DD)"),
    fecha_fin: date = Query(..., description="Fecha fin (YYYY-MM-DD)"),
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Reporte de ventas para un período específico
    """
    try:
        if fecha_inicio > fecha_fin:
            raise HTTPException(status_code=400, detail="La fecha inicio debe ser menor a la fecha fin")
        
        resultado = get_ventas_por_periodo(db, current_user.restaurant_id, fecha_inicio, fecha_fin)
        return {
            "restaurant_id": str(current_user.restaurant_id),
            **resultado
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generando reporte de ventas: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error generando reporte: {str(e)}")

@router.get("/tendencias/")
def get_report_tendencias(
    dias: int = Query(30, ge=1, le=365),
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Reporte de tendencias de ventas en los últimos N días
    """
    try:
        tendencias = get_tendencias_ventas(db, current_user.restaurant_id, dias)
        return {
            "restaurant_id": str(current_user.restaurant_id),
            **tendencias
        }
    except Exception as e:
        logger.error(f"Error generando tendencias: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error generando tendencias: {str(e)}")

@router.get("/top-platillos/")
def get_report_top_platillos(
    fecha_inicio: date = Query(..., description="Fecha inicio (YYYY-MM-DD)"),
    fecha_fin: date = Query(..., description="Fecha fin (YYYY-MM-DD)"),
    limit: int = Query(10, ge=1, le=50),
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Reporte de los platillos más vendidos en un período
    """
    try:
        if fecha_inicio > fecha_fin:
            raise HTTPException(status_code=400, detail="La fecha inicio debe ser menor a la fecha fin")
        
        top = get_top_platillos(db, current_user.restaurant_id, fecha_inicio, fecha_fin, limit)
        return {
            "restaurant_id": str(current_user.restaurant_id),
            "periodo": {
                "inicio": fecha_inicio.isoformat(),
                "fin": fecha_fin.isoformat()
            },
            "top_platillos": top
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generando top platillos: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error generando reporte: {str(e)}")

@router.get("/categorias/")
def get_report_categorias(
    fecha_inicio: date = Query(..., description="Fecha inicio (YYYY-MM-DD)"),
    fecha_fin: date = Query(..., description="Fecha fin (YYYY-MM-DD)"),
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Reporte de ventas agrupado por categoría
    """
    try:
        if fecha_inicio > fecha_fin:
            raise HTTPException(status_code=400, detail="La fecha inicio debe ser menor a la fecha fin")
        
        categorias = get_ventas_por_categoria(db, current_user.restaurant_id, fecha_inicio, fecha_fin)
        return {
            "restaurant_id": str(current_user.restaurant_id),
            "periodo": {
                "inicio": fecha_inicio.isoformat(),
                "fin": fecha_fin.isoformat()
            },
            "categorias": categorias
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generando reporte de categorías: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error generando reporte: {str(e)}")

@router.get("/rentabilidad/")
def get_report_rentabilidad(
    fecha_inicio: date = Query(..., description="Fecha inicio (YYYY-MM-DD)"),
    fecha_fin: date = Query(..., description="Fecha fin (YYYY-MM-DD)"),
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Reporte detallado de rentabilidad por platillo
    """
    try:
        if fecha_inicio > fecha_fin:
            raise HTTPException(status_code=400, detail="La fecha inicio debe ser menor a la fecha fin")
        
        analisis = get_analisis_rentabilidad(db, current_user.restaurant_id, fecha_inicio, fecha_fin)
        return {
            "restaurant_id": str(current_user.restaurant_id),
            "periodo": {
                "inicio": fecha_inicio.isoformat(),
                "fin": fecha_fin.isoformat()
            },
            **analisis
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generando reporte de rentabilidad: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error generando reporte: {str(e)}")

@router.get("/resumen-ejecutivo/")
def get_resumen_ejecutivo(
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Resumen ejecutivo con los datos más importantes del restaurante
    """
    try:
        # Últimos 30 días
        fecha_fin = date.today()
        fecha_inicio = fecha_fin - timedelta(days=30)
        
        # Obtener todos los reportes
        dashboard = get_dashboard_kpis(db, current_user.restaurant_id, 30)
        tendencias = get_tendencias_ventas(db, current_user.restaurant_id, 30)
        top_platillos = get_top_platillos(db, current_user.restaurant_id, fecha_inicio, fecha_fin, 5)
        categorias = get_ventas_por_categoria(db, current_user.restaurant_id, fecha_inicio, fecha_fin)
        rentabilidad = get_analisis_rentabilidad(db, current_user.restaurant_id, fecha_inicio, fecha_fin)
        
        # Resumen ejecutivo
        return {
            "restaurant_id": str(current_user.restaurant_id),
            "fecha_reporte": date.today().isoformat(),
            "periodo": "Últimos 30 días",
            "metricas_clave": {
                "ventas_totales": dashboard["ventas"]["total"],
                "ingresos_totales": dashboard["ventas"]["ingresos"],
                "ganancia_total": dashboard["ventas"]["ganancia"],
                "margen_promedio": dashboard["ventas"]["margen"],
                "promedio_diario": dashboard["ventas"]["promedio_diario"]
            },
            "tendencia": tendencias["tendencia"],
            "top_5_platillos": top_platillos,
            "top_categoria": categorias[0] if categorias else None,
            "bcg_resumen": dashboard["bcg_resumen"],
            "alertas": dashboard["alertas"],
            "recomendaciones_rentabilidad": rentabilidad.get("recomendaciones", [])
        }
        
    except Exception as e:
        logger.error(f"Error generando resumen ejecutivo: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error generando resumen: {str(e)}")