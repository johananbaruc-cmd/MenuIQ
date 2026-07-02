from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from uuid import UUID

class RestauranteBase(BaseModel):
    name: str
    tax_id: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    timezone: Optional[str] = "America/Mexico_City"
    currency: Optional[str] = "MXN"

class RestauranteCreate(RestauranteBase):
    pass

class RestauranteUpdate(BaseModel):
    name: Optional[str] = None
    tax_id: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    timezone: Optional[str] = None
    currency: Optional[str] = None

class RestauranteResponse(RestauranteBase):
    id: UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True