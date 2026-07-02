from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from datetime import datetime

from app.database import get_db
from app.models.receta import Receta
from app.models.platillo import Platillo
from app.models.ingrediente import Ingrediente
from app.models.usuario import Usuario
from app.core.dependencies import get_current_user

router = APIRouter()

@router.get("/")
def get_recetas(
    platillo_id: UUID,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtener todas las recetas de un platillo"""
    # Verificar que el platillo pertenece al restaurante del usuario
    platillo = db.query(Platillo).filter(
        Platillo.id == platillo_id,
        Platillo.restaurant_id == current_user.restaurant_id,
        Platillo.deleted_at.is_(None)
    ).first()
    
    if not platillo:
        raise HTTPException(status_code=404, detail="Platillo no encontrado")
    
    recetas = db.query(Receta).filter(
        Receta.platillo_id == platillo_id,
        Receta.deleted_at.is_(None)
    ).all()
    return recetas

@router.post("/", status_code=201)
def create_receta(
    platillo_id: UUID,
    ingrediente_id: UUID,
    quantity: float,
    unit: str,
    notes: Optional[str] = None,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Crear una nueva receta (relación platillo-ingrediente)"""
    if current_user.role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="No tienes permisos para crear recetas"
        )
    
    # Verificar que el platillo pertenece al restaurante del usuario
    platillo = db.query(Platillo).filter(
        Platillo.id == platillo_id,
        Platillo.restaurant_id == current_user.restaurant_id,
        Platillo.deleted_at.is_(None)
    ).first()
    
    if not platillo:
        raise HTTPException(status_code=404, detail="Platillo no encontrado")
    
    # Verificar que el ingrediente pertenece al restaurante del usuario
    ingrediente = db.query(Ingrediente).filter(
        Ingrediente.id == ingrediente_id,
        Ingrediente.restaurant_id == current_user.restaurant_id,
        Ingrediente.deleted_at.is_(None)
    ).first()
    
    if not ingrediente:
        raise HTTPException(status_code=404, detail="Ingrediente no encontrado")
    
    # Verificar que no existe ya la relación
    existing = db.query(Receta).filter(
        Receta.platillo_id == platillo_id,
        Receta.ingrediente_id == ingrediente_id,
        Receta.deleted_at.is_(None)
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=400,
            detail="Este ingrediente ya está en la receta del platillo"
        )
    
    receta = Receta(
        platillo_id=platillo_id,
        ingrediente_id=ingrediente_id,
        quantity=quantity,
        unit=unit,
        notes=notes
    )
    db.add(receta)
    db.commit()
    db.refresh(receta)
    return receta

@router.put("/{receta_id}")
def update_receta(
    receta_id: UUID,
    quantity: Optional[float] = None,
    unit: Optional[str] = None,
    notes: Optional[str] = None,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Actualizar una receta"""
    if current_user.role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="No tienes permisos para actualizar recetas"
        )
    
    receta = db.query(Receta).filter(
        Receta.id == receta_id,
        Receta.deleted_at.is_(None)
    ).first()
    
    if not receta:
        raise HTTPException(status_code=404, detail="Receta no encontrada")
    
    # Verificar que el platillo pertenece al restaurante del usuario
    platillo = db.query(Platillo).filter(
        Platillo.id == receta.platillo_id,
        Platillo.restaurant_id == current_user.restaurant_id
    ).first()
    
    if not platillo:
        raise HTTPException(
            status_code=403,
            detail="No tienes acceso a esta receta"
        )
    
    if quantity is not None: receta.quantity = quantity
    if unit: receta.unit = unit
    if notes is not None: receta.notes = notes
    
    db.commit()
    db.refresh(receta)
    return receta

@router.delete("/{receta_id}", status_code=204)
def delete_receta(
    receta_id: UUID,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Eliminar una receta (soft delete)"""
    if current_user.role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="No tienes permisos para eliminar recetas"
        )
    
    receta = db.query(Receta).filter(
        Receta.id == receta_id,
        Receta.deleted_at.is_(None)
    ).first()
    
    if not receta:
        raise HTTPException(status_code=404, detail="Receta no encontrada")
    
    # Verificar que el platillo pertenece al restaurante del usuario
    platillo = db.query(Platillo).filter(
        Platillo.id == receta.platillo_id,
        Platillo.restaurant_id == current_user.restaurant_id
    ).first()
    
    if not platillo:
        raise HTTPException(
            status_code=403,
            detail="No tienes acceso a esta receta"
        )
    
    receta.deleted_at = datetime.utcnow()
    db.commit()
    return None