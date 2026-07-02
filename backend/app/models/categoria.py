from sqlalchemy import Column, String, Text, Integer, Boolean, DateTime, ForeignKey, Index, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from app.models.base import Base

class Categoria(Base):
    __tablename__ = "categorias"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    restaurant_id = Column(UUID(as_uuid=True), ForeignKey("restaurantes.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    display_order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    deleted_at = Column(DateTime, nullable=True)
    
    # Relationships
    restaurante = relationship("Restaurante", back_populates="categories")
    platillos = relationship("Platillo", back_populates="categoria", cascade="all, delete-orphan")
    
    __table_args__ = (
        UniqueConstraint("restaurant_id", "name", name="uq_categoria_restaurant_name"),
        Index("idx_categorias_restaurant_id", "restaurant_id"),
        Index("idx_categorias_deleted_at", "deleted_at"),
    )