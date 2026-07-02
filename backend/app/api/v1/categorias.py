from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from datetime import datetime

from app.database import get_db
from app.models.categoria import Categoria
from app.models.usuario import Usuario
from app.core.dependencies import get_current_user

router = APIRouter()

@router.get("/")
def get_categorias(
    current_user: Usuario = Depends(get_current_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Obtener todas las categorías del restaurante del usuario"""
    categorias = db.query(Categoria).filter(
        Categoria.restaurant_id == current_user.restaurant_id,
        Categoria.deleted_at.is_(None)
    ).order_by(Categoria.display_order).offset(skip).limit(limit).all()
    return categorias

@router.post("/", status_code=201)
def create_categoria(
    name: str,
    description: Optional[str] = None,
    display_order: int = 0,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Crear una nueva categoría en el restaurante del usuario"""
    # Verificar permisos
    if current_user.role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="No tienes permisos para crear categorías"
        )
    
    # Verificar nombre único en el restaurante
    existing = db.query(Categoria).filter(
        Categoria.restaurant_id == current_user.restaurant_id,
        Categoria.name == name,
        Categoria.deleted_at.is_(None)
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=400,
            detail="Ya existe una categoría con ese nombre"
        )
    
    categoria = Categoria(
        restaurant_id=current_user.restaurant_id,
        name=name,
        description=description,
        display_order=display_order,
        is_active=True
    )
    db.add(categoria)
    db.commit()
    db.refresh(categoria)
    return categoria

@router.put("/{categoria_id}")
def update_categoria(
    categoria_id: UUID,
    name: Optional[str] = None,
    description: Optional[str] = None,
    display_order: Optional[int] = None,
    is_active: Optional[bool] = None,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Actualizar una categoría"""
    if current_user.role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="No tienes permisos para actualizar categorías"
        )
    
    categoria = db.query(Categoria).filter(
        Categoria.id == categoria_id,
        Categoria.restaurant_id == current_user.restaurant_id,
        Categoria.deleted_at.is_(None)
    ).first()
    
    if not categoria:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    
    if name: categoria.name = name
    if description is not None: categoria.description = description
    if display_order is not None: categoria.display_order = display_order
    if is_active is not None: categoria.is_active = is_active
    
    db.commit()
    db.refresh(categoria)
    return categoria

@router.delete("/{categoria_id}", status_code=204)
def delete_categoria(
    categoria_id: UUID,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Eliminar una categoría (soft delete)"""
    if current_user.role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="No tienes permisos para eliminar categorías"
        )
    
    categoria = db.query(Categoria).filter(
        Categoria.id == categoria_id,
        Categoria.restaurant_id == current_user.restaurant_id,
        Categoria.deleted_at.is_(None)
    ).first()
    
    if not categoria:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    
    categoria.deleted_at = datetime.utcnow()
    db.commit()
    return None