import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey, Text, Enum as SAEnum, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from database import Base
import enum


class UploadStatus(str, enum.Enum):
    testing = "testing"            # Docker build/run in progress
    test_passed = "test_passed"    # Docker test passed, waiting admin approval
    test_failed = "test_failed"    # Docker test failed, model rejected
    approved = "approved"          # Admin approved
    rejected = "rejected"          # Admin rejected (after test passed)


class UploadHistory(Base):
    __tablename__ = "upload_history"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    developer_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    model_name = Column(String(200), nullable=False)
    model_id = Column(UUID(as_uuid=True), ForeignKey("ai_models.id", ondelete="SET NULL"), nullable=True)
    status = Column(SAEnum(UploadStatus), default=UploadStatus.testing)
    dockerfile_path = Column(String(500), nullable=True)

    # Docker test results
    docker_image_tag = Column(String(300), nullable=True)
    build_log = Column(Text, nullable=True)          # full build output
    run_log = Column(Text, nullable=True)             # full run output
    error_list = Column(JSON, default=list)           # structured error list
    error_summary = Column(Text, nullable=True)       # human-friendly summary

    created_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)

    # Relationships
    developer = relationship("User", backref="upload_history")
    model = relationship("AIModel", backref="upload_records")
