"""
Dependencias para FastAPI - Autenticación y autorización
Solo usa Bearer Token, sin formulario OAuth2
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from uuid import UUID

from app.database import get_db
from app.models.usuario import Usuario
from app.core.security import decode_token

# 🔥 Security scheme: solo Bearer Token
security = HTTPBearer(
    auto_error=True,
    description="Ingresa tu token JWT con el formato: Bearer <token>"
)

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> Usuario:
    """
    Obtiene el usuario autenticado a partir del token JWT.
    
    El token debe enviarse en el header Authorization: Bearer <token>
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No se pudo validar las credenciales",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Obtener el token del header
        token = credentials.credentials
        
        # Decodificar token
        payload = decode_token(token)
        
        # Extraer user_id del payload
        user_id: str = payload.get("user_id")
        if user_id is None:
            raise credentials_exception
            
    except Exception as e:
        raise credentials_exception
    
    # Buscar usuario en la base de datos
    user = db.query(Usuario).filter(
        Usuario.id == UUID(user_id),
        Usuario.is_active == True,
        Usuario.deleted_at.is_(None)
    ).first()
    
    if user is None:
        raise credentials_exception
    
    return user

def get_current_active_user(
    current_user: Usuario = Depends(get_current_user)
) -> Usuario:
    """
    Verifica que el usuario esté activo.
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuario inactivo. Contacta al administrador."
        )
    return current_user

def get_current_owner_user(
    current_user: Usuario = Depends(get_current_active_user)
) -> Usuario:
    """
    Verifica que el usuario sea owner (dueño del restaurante).
    Solo los dueños pueden acceder a ciertas operaciones.
    """
    if current_user.role != "owner":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Se requiere ser dueño del restaurante para realizar esta acción"
        )
    return current_user

def get_current_admin_user(
    current_user: Usuario = Depends(get_current_active_user)
) -> Usuario:
    """
    Verifica que el usuario sea admin o owner.
    """
    if current_user.role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Se requiere ser administrador o dueño del restaurante"
        )
    return current_user