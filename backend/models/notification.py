import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text, Enum as SAEnum
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from database import Base
import enum


class NotificationType(str, enum.Enum):
    upload_testing = "upload_testing"
    upload_passed = "upload_passed"
    upload_failed = "upload_failed"
    model_approved = "model_approved"
    model_rejected = "model_rejected"
    info = "info"


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    title = Column(String(300), nullable=False)
    message = Column(Text, nullable=False)
    type = Column(SAEnum(NotificationType), default=NotificationType.info)
    is_read = Column(Boolean, default=False)
    link = Column(String(500), nullable=True)          # optional deep-link
    reference_id = Column(UUID(as_uuid=True), nullable=True)  # model_id or upload_id
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", backref="notifications")
