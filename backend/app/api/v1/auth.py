"""
Módulo de autenticación - Endpoints para registro, login y refresh
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

from app.database import get_db
from app.schemas.usuario import UsuarioCreate, UsuarioLogin, UsuarioResponse
from app.schemas.token import Token, RefreshToken
from app.core.auth_service import register_restaurant, login_user, refresh_access_token
from app.core.dependencies import get_current_user, get_current_active_user
from app.models.usuario import Usuario

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
def register(
    user_data: UsuarioCreate,
    db: Session = Depends(get_db)
):
    """
    Registra un nuevo restaurante con su usuario dueño.
    
    - Crea el restaurante
    - Crea el usuario con rol 'owner'
    - Retorna tokens JWT para autenticación inmediata
    """
    result = register_restaurant(db, user_data)
    
    return {
        "access_token": result["access_token"],
        "refresh_token": result["refresh_token"],
        "token_type": "bearer"
    }

@router.post("/login", response_model=Token)
def login(
    login_data: UsuarioLogin,
    db: Session = Depends(get_db)
):
    """
    Autentica a un usuario y retorna tokens JWT.
    
    - Verifica email y contraseña
    - Actualiza último login
    - Retorna access_token y refresh_token
    """
    result = login_user(db, login_data)
    
    return {
        "access_token": result["access_token"],
        "refresh_token": result["refresh_token"],
        "token_type": "bearer"
    }

@router.post("/refresh", response_model=dict)
def refresh_token(
    refresh_data: RefreshToken,
    db: Session = Depends(get_db)
):
    """
    Obtiene un nuevo access token usando un refresh token.
    
    - El refresh token debe ser válido y no expirado
    - Retorna un nuevo access token
    """
    result = refresh_access_token(db, refresh_data.refresh_token)
    return result

@router.get("/me", response_model=UsuarioResponse)
def get_me(
    current_user: Usuario = Depends(get_current_active_user)
):
    """
    Obtiene el perfil del usuario autenticado.
    
    - Requiere autenticación
    - Retorna los datos del usuario
    """
    return current_user

@router.post("/logout")
def logout():
    """
    Cierra la sesión del usuario.
    
    Nota: El cliente debe eliminar los tokens localmente.
    El servidor no almacena tokens, por lo que no hay acción adicional.
    """
    return {"message": "Sesión cerrada exitosamente"}