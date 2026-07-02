"""
Servicios de autenticación - Lógica de negocio para registro y login
"""
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.restaurante import Restaurante
from app.models.usuario import Usuario
from app.schemas.usuario import UsuarioCreate, UsuarioLogin
from app.core.security import verify_password, get_password_hash, create_access_token, create_refresh_token
from app.core.dependencies import get_current_user

def register_restaurant(db: Session, user_data: UsuarioCreate) -> dict:
    """
    Registra un nuevo restaurante con su usuario dueño
    """
    # Verificar si el email ya existe
    existing_user = db.query(Usuario).filter(Usuario.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El email ya está registrado"
        )
    
    # Crear restaurante
    restaurante = Restaurante(
        name=user_data.restaurant_name
    )
    db.add(restaurante)
    db.flush()  # Para obtener el ID
    
    # Crear usuario dueño
    usuario = Usuario(
        restaurant_id=restaurante.id,
        email=user_data.email,
        full_name=user_data.full_name,
        role="owner",
        password_hash=get_password_hash(user_data.password),
        is_active=True
    )
    db.add(usuario)
    db.flush()
    
    db.commit()
    db.refresh(usuario)
    db.refresh(restaurante)
    
    # Generar tokens
    token_data = {
        "user_id": str(usuario.id),
        "restaurant_id": str(restaurante.id),
        "email": usuario.email,
        "role": usuario.role
    }
    
    return {
        "user": usuario,
        "restaurant": restaurante,
        "access_token": create_access_token(token_data),
        "refresh_token": create_refresh_token(token_data)
    }

def login_user(db: Session, login_data: UsuarioLogin) -> dict:
    """
    Autentica un usuario y genera tokens JWT
    """
    # Buscar usuario por email
    usuario = db.query(Usuario).filter(
        Usuario.email == login_data.email,
        Usuario.deleted_at.is_(None)
    ).first()
    
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email o contraseña incorrectos"
        )
    
    # Verificar contraseña
    if not verify_password(login_data.password, usuario.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email o contraseña incorrectos"
        )
    
    # Verificar que el usuario está activo
    if not usuario.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuario inactivo. Contacta al administrador"
        )
    
    # Actualizar último login
    from datetime import datetime
    usuario.last_login = datetime.utcnow()
    db.commit()
    
    # Generar tokens
    token_data = {
        "user_id": str(usuario.id),
        "restaurant_id": str(usuario.restaurant_id),
        "email": usuario.email,
        "role": usuario.role
    }
    
    return {
        "access_token": create_access_token(token_data),
        "refresh_token": create_refresh_token(token_data),
        "token_type": "bearer",
        "user": usuario
    }

def refresh_access_token(db: Session, refresh_token: str) -> dict:
    """
    Genera un nuevo access token usando un refresh token válido
    """
    from app.core.security import decode_token
    
    try:
        payload = decode_token(refresh_token)
        
        # Verificar que es un refresh token
        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token inválido"
            )
        
        user_id = payload.get("user_id")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token inválido"
            )
        
        # Verificar que el usuario existe
        usuario = db.query(Usuario).filter(
            Usuario.id == UUID(user_id),
            Usuario.is_active == True,
            Usuario.deleted_at.is_(None)
        ).first()
        
        if not usuario:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Usuario no encontrado"
            )
        
        # Generar nuevo access token
        token_data = {
            "user_id": str(usuario.id),
            "restaurant_id": str(usuario.restaurant_id),
            "email": usuario.email,
            "role": usuario.role
        }
        
        return {
            "access_token": create_access_token(token_data),
            "token_type": "bearer"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token inválido o expirado"
        )