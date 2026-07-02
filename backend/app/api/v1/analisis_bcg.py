from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from datetime import date, datetime

from app.database import get_db
from app.models.analisis_bcg import AnalisisBCG
from app.models.platillo import Platillo
from app.models.usuario import Usuario
from app.core.dependencies import get_current_user

router = APIRouter()

@router.get("/")
def get_analisis_bcg(
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtener análisis BCG del restaurante del usuario"""
    analisis = db.query(AnalisisBCG).filter(
        AnalisisBCG.restaurant_id == current_user.restaurant_id
    ).all()
    return analisis

@router.get("/resumen/")
def get_resumen_bcg(
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtener resumen del análisis BCG por cuadrante"""
    analisis = db.query(AnalisisBCG).filter(
        AnalisisBCG.restaurant_id == current_user.restaurant_id
    ).all()
    
    resumen = {
        "Estrella": [],
        "Caballo": [],
        "Rompecabezas": [],
        "Perro": []
    }
    
    for item in analisis:
        if item.classification in resumen:
            platillo = db.query(Platillo).filter(
                Platillo.id == item.platillo_id
            ).first()
            resumen[item.classification].append({
                "platillo_id": str(item.platillo_id),
                "nombre": platillo.name if platillo else "Desconocido",
                "market_share": item.market_share,
                "growth_rate": item.growth_rate,
                "revenue_contribution": item.revenue_contribution,
                "profit_margin": item.profit_margin
            })
    
    return resumen

@router.post("/", status_code=201)
def create_analisis_bcg(
    platillo_id: UUID,
    classification: str,
    market_share: Optional[float] = None,
    growth_rate: Optional[float] = None,
    revenue_contribution: Optional[float] = None,
    profit_margin: Optional[float] = None,
    recommendations: Optional[str] = None,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Crear un análisis BCG para un platillo"""
    # Verificar permisos
    if current_user.role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="No tienes permisos para crear análisis BCG"
        )
    
    # Verificar que el platillo pertenece al restaurante
    platillo = db.query(Platillo).filter(
        Platillo.id == platillo_id,
        Platillo.restaurant_id == current_user.restaurant_id,
        Platillo.deleted_at.is_(None)
    ).first()
    
    if not platillo:
        raise HTTPException(status_code=404, detail="Platillo no encontrado")
    
    # Verificar clasificación válida
    valid_classifications = ["Estrella", "Caballo", "Rompecabezas", "Perro"]
    if classification not in valid_classifications:
        raise HTTPException(
            status_code=400,
            detail=f"Clasificación inválida. Debe ser: {', '.join(valid_classifications)}"
        )
    
    # Verificar que no existe ya un análisis para este platillo
    existing = db.query(AnalisisBCG).filter(
        AnalisisBCG.restaurant_id == current_user.restaurant_id,
        AnalisisBCG.platillo_id == platillo_id
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=400,
            detail="Ya existe un análisis BCG para este platillo"
        )
    
    analisis = AnalisisBCG(
        restaurant_id=current_user.restaurant_id,
        platillo_id=platillo_id,
        classification=classification,
        market_share=market_share,
        growth_rate=growth_rate,
        revenue_contribution=revenue_contribution,
        profit_margin=profit_margin,
        recommendations=recommendations
    )
    db.add(analisis)
    db.commit()
    db.refresh(analisis)
    return analisis

@router.put("/{analisis_id}")
def update_analisis_bcg(
    analisis_id: UUID,
    classification: Optional[str] = None,
    market_share: Optional[float] = None,
    growth_rate: Optional[float] = None,
    revenue_contribution: Optional[float] = None,
    profit_margin: Optional[float] = None,
    recommendations: Optional[str] = None,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Actualizar un análisis BCG"""
    if current_user.role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="No tienes permisos para actualizar análisis BCG"
        )
    
    analisis = db.query(AnalisisBCG).filter(
        AnalisisBCG.id == analisis_id,
        AnalisisBCG.restaurant_id == current_user.restaurant_id
    ).first()
    
    if not analisis:
        raise HTTPException(status_code=404, detail="Análisis BCG no encontrado")
    
    if classification:
        valid_classifications = ["Estrella", "Caballo", "Rompecabezas", "Perro"]
        if classification not in valid_classifications:
            raise HTTPException(
                status_code=400,
                detail=f"Clasificación inválida. Debe ser: {', '.join(valid_classifications)}"
            )
        analisis.classification = classification
    
    if market_share is not None: analisis.market_share = market_share
    if growth_rate is not None: analisis.growth_rate = growth_rate
    if revenue_contribution is not None: analisis.revenue_contribution = revenue_contribution
    if profit_margin is not None: analisis.profit_margin = profit_margin
    if recommendations: analisis.recommendations = recommendations
    
    db.commit()
    db.refresh(analisis)
    return analisis

@router.delete("/{analisis_id}", status_code=204)
def delete_analisis_bcg(
    analisis_id: UUID,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Eliminar un análisis BCG"""
    if current_user.role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="No tienes permisos para eliminar análisis BCG"
        )
    
    analisis = db.query(AnalisisBCG).filter(
        AnalisisBCG.id == analisis_id,
        AnalisisBCG.restaurant_id == current_user.restaurant_id
    ).first()
    
    if not analisis:
        raise HTTPException(status_code=404, detail="Análisis BCG no encontrado")
    
    db.delete(analisis)
    db.commit()
    return None