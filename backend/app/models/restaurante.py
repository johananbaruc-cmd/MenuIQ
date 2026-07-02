from sqlalchemy import Column, String, Text, DateTime, JSON, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from app.models.base import Base

class Restaurante(Base):
    __tablename__ = "restaurantes"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    tax_id = Column(String(50))
    address = Column(Text)
    phone = Column(String(20))
    email = Column(String(255))
    timezone = Column(String(50), default="America/Mexico_City")
    currency = Column(String(3), default="MXN")
    settings = Column(JSON, default={})
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    deleted_at = Column(DateTime, nullable=True)
    
    # Relationships
    usuarios = relationship("Usuario", back_populates="restaurante", foreign_keys="Usuario.restaurant_id")
    categories = relationship("Categoria", back_populates="restaurante", cascade="all, delete-orphan")
    platillos = relationship("Platillo", back_populates="restaurante", cascade="all, delete-orphan")
    ingredientes = relationship("Ingrediente", back_populates="restaurante", cascade="all, delete-orphan")
    ventas = relationship("VentaDiaria", back_populates="restaurante", cascade="all, delete-orphan")
    analisis_bcg = relationship("AnalisisBCG", back_populates="restaurante", cascade="all, delete-orphan")
    user_restaurants = relationship("UserRestaurant", back_populates="restaurante", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index("idx_restaurantes_deleted_at", "deleted_at"),
    )