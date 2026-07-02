from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from datetime import datetime

from app.database import get_db
from app.models.platillo import Platillo
from app.models.categoria import Categoria
from app.models.usuario import Usuario
from app.core.dependencies import get_current_user

router = APIRouter()

@router.get("/")
def get_platillos(
    current_user: Usuario = Depends(get_current_user),
    categoria_id: Optional[UUID] = None,
    is_available: Optional[bool] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Obtener todos los platillos del restaurante del usuario"""
    query = db.query(Platillo).filter(
        Platillo.restaurant_id == current_user.restaurant_id,
        Platillo.deleted_at.is_(None)
    )
    
    if categoria_id:
        query = query.filter(Platillo.category_id == categoria_id)
    if is_available is not None:
        query = query.filter(Platillo.is_available == is_available)
    
    platillos = query.offset(skip).limit(limit).all()
    return platillos

@router.post("/", status_code=201)
def create_platillo(
    categoria_id: UUID,
    name: str,
    sale_price: float,
    description: Optional[str] = None,
    preparation_time: Optional[int] = None,
    sku: Optional[str] = None,
    is_available: bool = True,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Crear un nuevo platillo"""
    if current_user.role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="No tienes permisos para crear platillos"
        )
    
    # Verificar que la categoría pertenece al restaurante
    categoria = db.query(Categoria).filter(
        Categoria.id == categoria_id,
        Categoria.restaurant_id == current_user.restaurant_id,
        Categoria.deleted_at.is_(None)
    ).first()
    
    if not categoria:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    
    # Verificar nombre único
    existing = db.query(Platillo).filter(
        Platillo.restaurant_id == current_user.restaurant_id,
        Platillo.name == name,
        Platillo.deleted_at.is_(None)
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=400,
            detail="Ya existe un platillo con ese nombre"
        )
    
    platillo = Platillo(
        restaurant_id=current_user.restaurant_id,
        category_id=categoria_id,
        name=name,
        description=description,
        sale_price=sale_price,
        preparation_time=preparation_time,
        is_available=is_available,
        sku=sku
    )
    db.add(platillo)
    db.commit()
    db.refresh(platillo)
    return platillo

@router.put("/{platillo_id}")
def update_platillo(
    platillo_id: UUID,
    name: Optional[str] = None,
    description: Optional[str] = None,
    sale_price: Optional[float] = None,
    preparation_time: Optional[int] = None,
    is_available: Optional[bool] = None,
    is_featured: Optional[bool] = None,
    sku: Optional[str] = None,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Actualizar un platillo"""
    if current_user.role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="No tienes permisos para actualizar platillos"
        )
    
    platillo = db.query(Platillo).filter(
        Platillo.id == platillo_id,
        Platillo.restaurant_id == current_user.restaurant_id,
        Platillo.deleted_at.is_(None)
    ).first()
    
    if not platillo:
        raise HTTPException(status_code=404, detail="Platillo no encontrado")
    
    if name: platillo.name = name
    if description is not None: platillo.description = description
    if sale_price is not None: platillo.sale_price = sale_price
    if preparation_time is not None: platillo.preparation_time = preparation_time
    if is_available is not None: platillo.is_available = is_available
    if is_featured is not None: platillo.is_featured = is_featured
    if sku: platillo.sku = sku
    
    db.commit()
    db.refresh(platillo)
    return platillo

@router.delete("/{platillo_id}", status_code=204)
def delete_platillo(
    platillo_id: UUID,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Eliminar un platillo (soft delete)"""
    if current_user.role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="No tienes permisos para eliminar platillos"
        )
    
    platillo = db.query(Platillo).filter(
        Platillo.id == platillo_id,
        Platillo.restaurant_id == current_user.restaurant_id,
        Platillo.deleted_at.is_(None)
    ).first()
    
    if not platillo:
        raise HTTPException(status_code=404, detail="Platillo no encontrado")
    
    platillo.deleted_at = datetime.utcnow()
    db.commit()
    return None