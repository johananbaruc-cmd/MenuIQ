from sqlalchemy import Column, String, Text, DateTime, Numeric, Date, ForeignKey, CheckConstraint, Index, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime, date
import uuid
from app.models.base import Base

class AnalisisBCG(Base):
    __tablename__ = "analisis_bcg"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    restaurant_id = Column(UUID(as_uuid=True), ForeignKey("restaurantes.id", ondelete="CASCADE"), nullable=False)
    platillo_id = Column(UUID(as_uuid=True), ForeignKey("platillos.id", ondelete="CASCADE"), nullable=False)
    analysis_date = Column(Date, default=date.today, nullable=False)
    market_share = Column(Numeric(5, 2))
    growth_rate = Column(Numeric(5, 2))
    classification = Column(String(20), nullable=False)
    revenue_contribution = Column(Numeric(10, 2))
    profit_margin = Column(Numeric(5, 2))
    recommendations = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    restaurante = relationship("Restaurante", back_populates="analisis_bcg")
    platillo = relationship("Platillo", back_populates="analisis_bcg")
    
    __table_args__ = (
        CheckConstraint(
            "classification IN ('Estrella', 'Caballo', 'Rompecabezas', 'Perro')",
            name="check_bcg_classification"
        ),
        UniqueConstraint("restaurant_id", "platillo_id", name="uq_analisis_bcg"),
        Index("idx_analisis_bcg_restaurant_id", "restaurant_id"),
        Index("idx_analisis_bcg_platillo_id", "platillo_id"),
        Index("idx_analisis_bcg_classification", "classification"),
    )