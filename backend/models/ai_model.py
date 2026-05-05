import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Float, Integer, Boolean,
    DateTime, ForeignKey, Text, Enum as SAEnum, JSON
)
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from database import Base
import enum


class ModelCategory(str, enum.Enum):
    nlp = "nlp"
    vision = "vision"
    audio = "audio"
    multimodal = "multimodal"
    code = "code"
    data = "data"
    other = "other"


class ModelStatus(str, enum.Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"
    draft = "draft"


class AIModel(Base):
    __tablename__ = "ai_models"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(200), nullable=False, index=True)
    slug = Column(String(250), unique=True, nullable=False, index=True)
    short_description = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(SAEnum(ModelCategory), default=ModelCategory.other)
    tags = Column(JSON, default=list)
    status = Column(SAEnum(ModelStatus), default=ModelStatus.pending)
    price = Column(Float, default=0.0)  # 0 = free
    is_featured = Column(Boolean, default=False)
    thumbnail_url = Column(String(500), nullable=True)
    demo_url = Column(String(500), nullable=True)
    api_endpoint = Column(String(500), nullable=True)
    model_file_path = Column(String(500), nullable=True)
    csv_template_path = Column(String(500), nullable=True)   # header-only CSV for models accepting csv input
    docker_image_tag = Column(String(300), nullable=True)  # permanent image tag for sandbox
    version = Column(String(50), default="1.0.0")
    license_type = Column(String(100), default="Commercial")
    free_trial_limit = Column(Integer, default=5)
    total_downloads = Column(Integer, default=0)
    total_revenue = Column(Float, default=0.0)
    average_rating = Column(Float, default=0.0)
    rating_count = Column(Integer, default=0)
    example_input = Column(Text, nullable=True)
    example_output = Column(Text, nullable=True)
    tech_stack = Column(JSON, default=list)
    input_types = Column(JSON, default=list)   # e.g. ["text", "image"]
    output_types = Column(JSON, default=list)  # e.g. ["audio", "text"]
    model_params = Column(JSON, default=list)   # parameter definitions for sandbox UI
    rejection_reason = Column(Text, nullable=True)  # admin-provided reason when rejected
    sale_price = Column(Float, nullable=True)        # discounted price, null = no sale
    sale_end = Column(DateTime, nullable=True)       # when the sale ends
    rental_options = Column(JSON, default=list)       # e.g. [{"period":"day","price":1.99},{"period":"week","price":9.99},{"period":"month","price":29.99}]
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    developer_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    # Relationships
    developer = relationship("User", back_populates="models", foreign_keys=[developer_id])
    purchases = relationship("Purchase", back_populates="ai_model")
    reviews = relationship("Review", back_populates="ai_model")
    wishlisted_by = relationship("Wishlist", back_populates="model")
