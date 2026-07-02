"""
Endpoints para análisis de costos y BCG
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID

from app.database import get_db
from app.models.usuario import Usuario
from app.core.dependencies import get_current_user
from app.core.cost_calculator import (
    calcular_costo_platillo,
    calcular_costo_platillos_restaurante
)
from app.core.bcg_analyzer import (
    generar_analisis_bcg,
    calcular_metricas_platillo,
    calcular_benchmarks
)

router = APIRouter()

@router.get("/costo/platillo/{platillo_id}")
def get_costo_platillo(
    platillo_id: UUID,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Calcula el costo de producción de un platillo específico
    """
    try:
        # Verificar que el platillo pertenece al restaurante del usuario
        from app.models.platillo import Platillo
        platillo = db.query(Platillo).filter(
            Platillo.id == platillo_id,
            Platillo.restaurant_id == current_user.restaurant_id,
            Platillo.deleted_at.is_(None)
        ).first()
        
        if not platillo:
            raise HTTPException(status_code=404, detail="Platillo no encontrado")
        
        resultado = calcular_costo_platillo(db, platillo_id)
        return resultado
        
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculando costo: {str(e)}")

@router.get("/costo/restaurante/")
def get_costo_restaurante(
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Calcula los costos de todos los platillos del restaurante
    """
    try:
        resultados = calcular_costo_platillos_restaurante(
            db, 
            current_user.restaurant_id
        )
        
        # Resumen
        total_costo = sum(r["total_cost"] for r in resultados)
        total_ingresos = sum(r["sale_price"] or 0 for r in resultados)
        total_margen = total_ingresos - total_costo
        
        return {
            "restaurant_id": str(current_user.restaurant_id),
            "total_platillos": len(resultados),
            "total_costo_produccion": total_costo,
            "total_ingresos_potenciales": total_ingresos,
            "total_margen_potencial": total_margen,
            "margen_promedio_porcentaje": (total_margen / total_ingresos * 100) if total_ingresos > 0 else 0,
            "platillos": resultados
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculando costos: {str(e)}")

@router.get("/metricas/platillo/{platillo_id}")
def get_metricas_platillo(
    platillo_id: UUID,
    days: int = Query(30, ge=1, le=365),
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtiene las métricas de ventas de un platillo para análisis BCG
    """
    try:
        # Verificar que el platillo pertenece al restaurante del usuario
        from app.models.platillo import Platillo
        platillo = db.query(Platillo).filter(
            Platillo.id == platillo_id,
            Platillo.restaurant_id == current_user.restaurant_id,
            Platillo.deleted_at.is_(None)
        ).first()
        
        if not platillo:
            raise HTTPException(status_code=404, detail="Platillo no encontrado")
        
        metricas = calcular_metricas_platillo(db, platillo_id, days)
        return metricas
        
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculando métricas: {str(e)}")

@router.get("/benchmarks/")
def get_benchmarks(
    days: int = Query(30, ge=1, le=365),
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtiene los benchmarks del restaurante para análisis BCG
    """
    try:
        benchmarks = calcular_benchmarks(db, current_user.restaurant_id, days)
        return {
            "restaurant_id": str(current_user.restaurant_id),
            "days": days,
            **benchmarks
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculando benchmarks: {str(e)}")

@router.post("/bcg/generar")
def generar_bcg(
    days: int = Query(30, ge=1, le=365),
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Genera el análisis BCG completo para el restaurante
    
    Este endpoint:
    1. Calcula métricas de todos los platillos
    2. Clasifica cada platillo en 4 cuadrantes
    3. Guarda los resultados en la tabla analisis_bcg
    4. Retorna el análisis completo
    """
    try:
        resultado = generar_analisis_bcg(db, current_user.restaurant_id, days)
        
        if resultado["status"] == "error":
            raise HTTPException(status_code=400, detail=resultado["message"])
        
        return resultado
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generando análisis BCG: {str(e)}")

@router.get("/bcg/resultados/")
def get_resultados_bcg(
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtiene los resultados del análisis BCG guardados en la base de datos
    """
    try:
        from app.models.analisis_bcg import AnalisisBCG
        from app.models.platillo import Platillo
        
        resultados = db.query(AnalisisBCG).filter(
            AnalisisBCG.restaurant_id == current_user.restaurant_id
        ).all()
        
        if not resultados:
            return {
                "mensaje": "No hay análisis BCG guardados. Ejecuta /bcg/generar primero",
                "resultados": []
            }
        
        # Enriquecer con nombres de platillos
        data = []
        for r in resultados:
            platillo = db.query(Platillo).filter(Platillo.id == r.platillo_id).first()
            data.append({
                "platillo_id": str(r.platillo_id),
                "platillo_nombre": platillo.name if platillo else "Desconocido",
                "clasificacion": r.classification,
                "market_share": float(r.market_share) if r.market_share else 0,
                "growth_rate": float(r.growth_rate) if r.growth_rate else 0,
                "revenue_contribution": float(r.revenue_contribution) if r.revenue_contribution else 0,
                "profit_margin": float(r.profit_margin) if r.profit_margin else 0,
                "recomendaciones": r.recommendations,
                "fecha_analisis": r.analysis_date.isoformat()
            })
        
        # Resumen por clasificación
        resumen = {
            "Estrella": len([r for r in data if r["clasificacion"] == "Estrella"]),
            "Caballo": len([r for r in data if r["clasificacion"] == "Caballo"]),
            "Rompecabezas": len([r for r in data if r["clasificacion"] == "Rompecabezas"]),
            "Perro": len([r for r in data if r["clasificacion"] == "Perro"])
        }
        
        return {
            "total_platillos_analizados": len(data),
            "resumen_clasificacion": resumen,
            "resultados": data
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error obteniendo resultados BCG: {str(e)}")