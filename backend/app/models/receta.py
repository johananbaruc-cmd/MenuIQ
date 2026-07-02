from sqlalchemy import Column, String, Text, DateTime, Numeric, ForeignKey, Index, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from app.models.base import Base

class Receta(Base):
    __tablename__ = "recetas"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    platillo_id = Column(UUID(as_uuid=True), ForeignKey("platillos.id", ondelete="CASCADE"), nullable=False)
    ingrediente_id = Column(UUID(as_uuid=True), ForeignKey("ingredientes.id", ondelete="RESTRICT"), nullable=False)
    quantity = Column(Numeric(10, 3), nullable=False)
    unit = Column(String(20), nullable=False)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    deleted_at = Column(DateTime, nullable=True)
    
    # Relationships
    platillo = relationship("Platillo", back_populates="recetas")
    ingrediente = relationship("Ingrediente", back_populates="recetas")
    
    __table_args__ = (
        UniqueConstraint("platillo_id", "ingrediente_id", name="uq_receta_platillo_ingrediente"),
        Index("idx_recetas_platillo_id", "platillo_id"),
        Index("idx_recetas_ingrediente_id", "ingrediente_id"),
        Index("idx_recetas_deleted_at", "deleted_at"),
    )