from sqlalchemy import Column, Integer, DateTime, Numeric, Date, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime, date, timedelta
import uuid
from app.models.base import Base

# ============================================
# FUNCIONES DE ZONA HORARIA (México UTC-6)
# ============================================

def get_mexico_date():
    """
    Retorna la fecha actual en zona horaria de México (UTC-6)
    """
    now_utc = datetime.utcnow()
    mexico_time = now_utc - timedelta(hours=6)
    return mexico_time.date()

def get_mexico_datetime():
    """
    Retorna el datetime actual en zona horaria de México (UTC-6)
    """
    now_utc = datetime.utcnow()
    mexico_time = now_utc - timedelta(hours=6)
    return mexico_time

# ============================================
# MODELO VENTA DIARIA
# ============================================

class VentaDiaria(Base):
    __tablename__ = "ventas_diarias"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    restaurant_id = Column(UUID(as_uuid=True), ForeignKey("restaurantes.id", ondelete="CASCADE"), nullable=False)
    platillo_id = Column(UUID(as_uuid=True), ForeignKey("platillos.id", ondelete="CASCADE"), nullable=False)
    
    # 🔥 Fecha en zona horaria de México por defecto
    sale_date = Column(Date, default=get_mexico_date, nullable=False)
    
    quantity_sold = Column(Integer, nullable=False, default=0)
    total_revenue = Column(Numeric(10, 2))
    total_cost = Column(Numeric(10, 2))
    total_profit = Column(Numeric(10, 2))
    
    # 🔥 Timestamps en zona horaria de México
    created_at = Column(DateTime, default=get_mexico_datetime)
    updated_at = Column(DateTime, default=get_mexico_datetime, onupdate=get_mexico_datetime)
    
    # Relationships
    restaurante = relationship("Restaurante", back_populates="ventas")
    platillo = relationship("Platillo", back_populates="ventas")
    
    __table_args__ = (
        Index("idx_ventas_diarias_restaurant_id", "restaurant_id"),
        Index("idx_ventas_diarias_platillo_id", "platillo_id"),
        Index("idx_ventas_diarias_sale_date", "sale_date"),
    )