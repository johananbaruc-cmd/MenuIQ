from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from uuid import UUID
from datetime import datetime

class UsuarioBase(BaseModel):
    email: EmailStr
    full_name: str
    role: str = Field(..., description="owner, admin, waiter")

class UsuarioCreate(UsuarioBase):
    password: str = Field(..., min_length=6)
    restaurant_name: str  # Para el registro inicial

class UsuarioLogin(BaseModel):
    email: EmailStr
    password: str

class UsuarioResponse(UsuarioBase):
    id: UUID
    restaurant_id: UUID
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True