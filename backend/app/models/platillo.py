from sqlalchemy import Column, String, Text, DateTime, Numeric, Integer, Boolean, ForeignKey, Index, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from app.models.base import Base

class Platillo(Base):
    __tablename__ = "platillos"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    restaurant_id = Column(UUID(as_uuid=True), ForeignKey("restaurantes.id", ondelete="CASCADE"), nullable=False)
    category_id = Column(UUID(as_uuid=True), ForeignKey("categorias.id", ondelete="RESTRICT"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    sale_price = Column(Numeric(10, 2), nullable=False)
    preparation_time = Column(Integer)
    is_available = Column(Boolean, default=True)
    is_featured = Column(Boolean, default=False)
    sku = Column(String(50))
    image_url = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    deleted_at = Column(DateTime, nullable=True)
    
    # Relationships
    restaurante = relationship("Restaurante", back_populates="platillos")
    categoria = relationship("Categoria", back_populates="platillos")
    recetas = relationship("Receta", back_populates="platillo", cascade="all, delete-orphan")
    ventas = relationship("VentaDiaria", back_populates="platillo", cascade="all, delete-orphan")
    analisis_bcg = relationship("AnalisisBCG", back_populates="platillo", uselist=False, cascade="all, delete-orphan")
    
    __table_args__ = (
        UniqueConstraint("restaurant_id", "name", name="uq_platillo_restaurant_name"),
        Index("idx_platillos_restaurant_id", "restaurant_id"),
        Index("idx_platillos_category_id", "category_id"),
        Index("idx_platillos_deleted_at", "deleted_at"),
    )