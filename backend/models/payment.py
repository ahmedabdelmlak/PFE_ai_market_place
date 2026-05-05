import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, DateTime, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from database import Base
import enum


class PurchaseStatus(str, enum.Enum):
    pending = "pending"
    completed = "completed"
    failed = "failed"
    refunded = "refunded"
    expired = "expired"


class PurchaseType(str, enum.Enum):
    buy = "buy"
    rent = "rent"


class Purchase(Base):
    __tablename__ = "purchases"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    amount = Column(Float, nullable=False)
    currency = Column(String(10), default="TND")
    status = Column(SAEnum(PurchaseStatus), default=PurchaseStatus.pending)
    purchase_type = Column(String(10), default="buy")
    license_key = Column(String(64), unique=True, nullable=True)
    transaction_id = Column(String(200), nullable=True)
    rental_expires_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=True)

    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    model_id = Column(UUID(as_uuid=True), ForeignKey("ai_models.id"), nullable=False)

    user = relationship("User", back_populates="purchases")
    ai_model = relationship("AIModel", back_populates="purchases")
