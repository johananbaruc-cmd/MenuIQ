from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from datetime import datetime

from app.database import get_db
from app.models.usuario import Usuario
from app.models.restaurante import Restaurante
from app.core.dependencies import get_current_user
from app.core.security import get_password_hash

router = APIRouter()

@router.get("/")
def get_usuarios(
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener todos los usuarios del restaurante del usuario autenticado
    """
    # Solo admin y owner pueden ver lista de usuarios
    if current_user.role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="No tienes permisos para ver usuarios"
        )
    
    usuarios = db.query(Usuario).filter(
        Usuario.restaurant_id == current_user.restaurant_id,
        Usuario.deleted_at.is_(None)
    ).all()
    
    # Ocultar password_hash
    for user in usuarios:
        user.password_hash = None
    
    return usuarios

@router.get("/{usuario_id}")
def get_usuario(
    usuario_id: UUID,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtener un usuario por ID (solo del mismo restaurante)"""
    if current_user.role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="No tienes permisos para ver este usuario"
        )
    
    usuario = db.query(Usuario).filter(
        Usuario.id == usuario_id,
        Usuario.restaurant_id == current_user.restaurant_id,
        Usuario.deleted_at.is_(None)
    ).first()
    
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    usuario.password_hash = None
    return usuario

@router.post("/", status_code=201)
def create_usuario(
    email: str,
    full_name: str,
    role: str,
    password: str,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Crear un nuevo usuario en el restaurante (solo owner o admin)
    """
    # Verificar permisos
    if current_user.role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="No tienes permisos para crear usuarios"
        )
    
    # Verificar que el rol es válido
    if role not in ["owner", "admin", "waiter"]:
        raise HTTPException(
            status_code=400,
            detail="Rol inválido. Debe ser: owner, admin, waiter"
        )
    
    # Verificar email único
    existing = db.query(Usuario).filter(Usuario.email == email).first()
    if existing:
        raise HTTPException(
            status_code=400,
            detail="El email ya está registrado"
        )
    
    usuario = Usuario(
        restaurant_id=current_user.restaurant_id,
        email=email,
        full_name=full_name,
        role=role,
        password_hash=get_password_hash(password),
        is_active=True
    )
    db.add(usuario)
    db.commit()
    db.refresh(usuario)
    
    usuario.password_hash = None
    return usuario

@router.put("/{usuario_id}")
def update_usuario(
    usuario_id: UUID,
    full_name: Optional[str] = None,
    role: Optional[str] = None,
    is_active: Optional[bool] = None,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Actualizar un usuario"""
    # Verificar permisos
    if current_user.role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="No tienes permisos para actualizar usuarios"
        )
    
    usuario = db.query(Usuario).filter(
        Usuario.id == usuario_id,
        Usuario.restaurant_id == current_user.restaurant_id,
        Usuario.deleted_at.is_(None)
    ).first()
    
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    # Solo owner puede cambiar roles
    if role and current_user.role != "owner":
        raise HTTPException(
            status_code=403,
            detail="Solo el owner puede cambiar roles"
        )
    
    if full_name: usuario.full_name = full_name
    if role: usuario.role = role
    if is_active is not None: usuario.is_active = is_active
    
    db.commit()
    db.refresh(usuario)
    
    usuario.password_hash = None
    return usuario

@router.delete("/{usuario_id}", status_code=204)
def delete_usuario(
    usuario_id: UUID,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Eliminar un usuario (soft delete)"""
    # Verificar permisos
    if current_user.role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="No tienes permisos para eliminar usuarios"
        )
    
    # No permitir eliminar al owner
    usuario = db.query(Usuario).filter(
        Usuario.id == usuario_id,
        Usuario.restaurant_id == current_user.restaurant_id,
        Usuario.deleted_at.is_(None)
    ).first()
    
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    if usuario.role == "owner":
        raise HTTPException(
            status_code=400,
            detail="No se puede eliminar al dueño del restaurante"
        )
    
    usuario.deleted_at = datetime.utcnow()
    db.commit()
    return None