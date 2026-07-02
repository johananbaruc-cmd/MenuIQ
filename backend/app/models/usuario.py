from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, CheckConstraint, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from app.models.base import Base

class Usuario(Base):
    __tablename__ = "usuarios"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    restaurant_id = Column(UUID(as_uuid=True), ForeignKey("restaurantes.id", ondelete="CASCADE"), nullable=False)
    email = Column(String(255), nullable=False, unique=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False)
    is_active = Column(Boolean, default=True)
    last_login = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    deleted_at = Column(DateTime, nullable=True)
    
    # Relationships
    restaurante = relationship("Restaurante", back_populates="usuarios")
    user_restaurants = relationship("UserRestaurant", back_populates="usuario", cascade="all, delete-orphan")
    
    __table_args__ = (
        CheckConstraint("role IN ('owner', 'admin', 'waiter')", name="check_usuario_role"),
        Index("idx_usuarios_restaurant_id", "restaurant_id"),
        Index("idx_usuarios_email", "email"),
        Index("idx_usuarios_deleted_at", "deleted_at"),
    )