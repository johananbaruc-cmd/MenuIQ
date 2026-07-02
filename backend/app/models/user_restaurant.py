from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, CheckConstraint, Index, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from app.models.base import Base

class UserRestaurant(Base):
    __tablename__ = "user_restaurant"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False)
    restaurant_id = Column(UUID(as_uuid=True), ForeignKey("restaurantes.id", ondelete="CASCADE"), nullable=False)
    role = Column(String(20))
    is_default = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    usuario = relationship("Usuario", back_populates="user_restaurants")
    restaurante = relationship("Restaurante", back_populates="user_restaurants")
    
    __table_args__ = (
        UniqueConstraint("user_id", "restaurant_id", name="uq_user_restaurant"),
        CheckConstraint("role IN ('owner', 'admin', 'waiter')", name="check_user_restaurant_role"),
        Index("idx_user_restaurant_user_id", "user_id"),
        Index("idx_user_restaurant_restaurant_id", "restaurant_id"),
    )