from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from datetime import datetime

from app.database import get_db
from app.models.restaurante import Restaurante
from app.models.usuario import Usuario
from app.core.dependencies import get_current_user

router = APIRouter()

@router.get("/")
def get_restaurantes(
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener el restaurante del usuario autenticado
    (cada usuario solo ve su propio restaurante)
    """
    # Usuario solo ve su restaurante
    restaurante = db.query(Restaurante).filter(
        Restaurante.id == current_user.restaurant_id,
        Restaurante.deleted_at.is_(None)
    ).first()
    
    if not restaurante:
        raise HTTPException(status_code=404, detail="Restaurante no encontrado")
    
    return restaurante

@router.get("/{restaurante_id}")
def get_restaurante(
    restaurante_id: UUID,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtener un restaurante por ID (solo si es del usuario)"""
    # Verificar que el restaurante pertenece al usuario
    if current_user.restaurant_id != restaurante_id:
        raise HTTPException(status_code=403, detail="No tienes acceso a este restaurante")
    
    restaurante = db.query(Restaurante).filter(
        Restaurante.id == restaurante_id,
        Restaurante.deleted_at.is_(None)
    ).first()
    
    if not restaurante:
        raise HTTPException(status_code=404, detail="Restaurante no encontrado")
    
    return restaurante

@router.post("/", status_code=201)
def create_restaurante(
    name: str,
    tax_id: Optional[str] = None,
    address: Optional[str] = None,
    phone: Optional[str] = None,
    email: Optional[str] = None,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Crear un nuevo restaurante
    NOTA: Normalmente solo el owner puede crear restaurantes
    """
    # Solo owners pueden crear restaurantes
    if current_user.role != "owner":
        raise HTTPException(
            status_code=403,
            detail="Solo los dueños pueden crear restaurantes"
        )
    
    # Verificar que el usuario no tiene ya un restaurante
    if current_user.restaurant_id:
        raise HTTPException(
            status_code=400,
            detail="El usuario ya tiene un restaurante asignado"
        )
    
    restaurante = Restaurante(
        name=name,
        tax_id=tax_id,
        address=address,
        phone=phone,
        email=email
    )
    db.add(restaurante)
    db.flush()
    
    # Asignar el restaurante al usuario
    current_user.restaurant_id = restaurante.id
    db.commit()
    db.refresh(restaurante)
    
    return restaurante

@router.put("/{restaurante_id}")
def update_restaurante(
    restaurante_id: UUID,
    name: Optional[str] = None,
    tax_id: Optional[str] = None,
    address: Optional[str] = None,
    phone: Optional[str] = None,
    email: Optional[str] = None,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Actualizar un restaurante (solo owner)"""
    # Verificar permisos: solo owner puede actualizar
    if current_user.role != "owner":
        raise HTTPException(
            status_code=403,
            detail="Solo los dueños pueden actualizar el restaurante"
        )
    
    # Verificar que el restaurante pertenece al usuario
    if current_user.restaurant_id != restaurante_id:
        raise HTTPException(
            status_code=403,
            detail="No tienes acceso a este restaurante"
        )
    
    restaurante = db.query(Restaurante).filter(
        Restaurante.id == restaurante_id,
        Restaurante.deleted_at.is_(None)
    ).first()
    
    if not restaurante:
        raise HTTPException(status_code=404, detail="Restaurante no encontrado")
    
    if name: restaurante.name = name
    if tax_id: restaurante.tax_id = tax_id
    if address: restaurante.address = address
    if phone: restaurante.phone = phone
    if email: restaurante.email = email
    
    db.commit()
    db.refresh(restaurante)
    return restaurante

@router.delete("/{restaurante_id}", status_code=204)
def delete_restaurante(
    restaurante_id: UUID,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Eliminar un restaurante (soft delete) - solo owner"""
    # Verificar permisos
    if current_user.role != "owner":
        raise HTTPException(
            status_code=403,
            detail="Solo los dueños pueden eliminar el restaurante"
        )
    
    if current_user.restaurant_id != restaurante_id:
        raise HTTPException(
            status_code=403,
            detail="No tienes acceso a este restaurante"
        )
    
    restaurante = db.query(Restaurante).filter(
        Restaurante.id == restaurante_id,
        Restaurante.deleted_at.is_(None)
    ).first()
    
    if not restaurante:
        raise HTTPException(status_code=404, detail="Restaurante no encontrado")
    
    restaurante.deleted_at = datetime.utcnow()
    db.commit()
    return None