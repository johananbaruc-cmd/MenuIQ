from sqlalchemy import Column, String, Text, DateTime, Numeric, ForeignKey, CheckConstraint, Index, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from app.models.base import Base

class Ingrediente(Base):
    __tablename__ = "ingredientes"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    restaurant_id = Column(UUID(as_uuid=True), ForeignKey("restaurantes.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(255), nullable=False)
    unit = Column(String(20), nullable=False)
    unit_cost = Column(Numeric(10, 4), nullable=False)
    current_stock = Column(Numeric(10, 2), default=0)
    min_stock = Column(Numeric(10, 2), default=0)
    supplier = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    deleted_at = Column(DateTime, nullable=True)
    
    # Relationships
    restaurante = relationship("Restaurante", back_populates="ingredientes")
    recetas = relationship("Receta", back_populates="ingrediente", cascade="all, delete-orphan")
    
    __table_args__ = (
        CheckConstraint("unit IN ('kg', 'g', 'l', 'ml', 'pza', 'lb', 'oz')", name="check_ingrediente_unit"),
        UniqueConstraint("restaurant_id", "name", name="uq_ingrediente_restaurant_name"),
        Index("idx_ingredientes_restaurant_id", "restaurant_id"),
        Index("idx_ingredientes_deleted_at", "deleted_at"),
    )