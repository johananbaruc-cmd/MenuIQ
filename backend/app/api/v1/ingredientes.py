from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from datetime import datetime

from app.database import get_db
from app.models.ingrediente import Ingrediente
from app.models.usuario import Usuario
from app.core.dependencies import get_current_user

router = APIRouter()

@router.get("/")
def get_ingredientes(
    current_user: Usuario = Depends(get_current_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Obtener todos los ingredientes del restaurante"""
    ingredientes = db.query(Ingrediente).filter(
        Ingrediente.restaurant_id == current_user.restaurant_id,
        Ingrediente.deleted_at.is_(None)
    ).offset(skip).limit(limit).all()
    return ingredientes

@router.post("/", status_code=201)
def create_ingrediente(
    name: str,
    unit: str,
    unit_cost: float,
    current_stock: float = 0,
    min_stock: float = 0,
    supplier: Optional[str] = None,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Crear un nuevo ingrediente"""
    if current_user.role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="No tienes permisos para crear ingredientes"
        )
    
    # Verificar unidades válidas
    valid_units = ['kg', 'g', 'l', 'ml', 'pza', 'lb', 'oz']
    if unit not in valid_units:
        raise HTTPException(
            status_code=400,
            detail=f"Unidad inválida. Debe ser: {', '.join(valid_units)}"
        )
    
    ingrediente = Ingrediente(
        restaurant_id=current_user.restaurant_id,
        name=name,
        unit=unit,
        unit_cost=unit_cost,
        current_stock=current_stock,
        min_stock=min_stock,
        supplier=supplier
    )
    db.add(ingrediente)
    db.commit()
    db.refresh(ingrediente)
    return ingrediente

@router.put("/{ingrediente_id}")
def update_ingrediente(
    ingrediente_id: UUID,
    name: Optional[str] = None,
    unit: Optional[str] = None,
    unit_cost: Optional[float] = None,
    current_stock: Optional[float] = None,
    min_stock: Optional[float] = None,
    supplier: Optional[str] = None,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Actualizar un ingrediente"""
    if current_user.role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="No tienes permisos para actualizar ingredientes"
        )
    
    ingrediente = db.query(Ingrediente).filter(
        Ingrediente.id == ingrediente_id,
        Ingrediente.restaurant_id == current_user.restaurant_id,
        Ingrediente.deleted_at.is_(None)
    ).first()
    
    if not ingrediente:
        raise HTTPException(status_code=404, detail="Ingrediente no encontrado")
    
    if name: ingrediente.name = name
    if unit: ingrediente.unit = unit
    if unit_cost is not None: ingrediente.unit_cost = unit_cost
    if current_stock is not None: ingrediente.current_stock = current_stock
    if min_stock is not None: ingrediente.min_stock = min_stock
    if supplier: ingrediente.supplier = supplier
    
    db.commit()
    db.refresh(ingrediente)
    return ingrediente

@router.delete("/{ingrediente_id}", status_code=204)
def delete_ingrediente(
    ingrediente_id: UUID,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Eliminar un ingrediente (soft delete)"""
    if current_user.role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="No tienes permisos para eliminar ingredientes"
        )
    
    ingrediente = db.query(Ingrediente).filter(
        Ingrediente.id == ingrediente_id,
        Ingrediente.restaurant_id == current_user.restaurant_id,
        Ingrediente.deleted_at.is_(None)
    ).first()
    
    if not ingrediente:
        raise HTTPException(status_code=404, detail="Ingrediente no encontrado")
    
    ingrediente.deleted_at = datetime.utcnow()
    db.commit()
    return None