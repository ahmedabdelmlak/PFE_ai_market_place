from pydantic import BaseModel, Field
from typing import Optional, List, Any
from datetime import datetime
from uuid import UUID
from models.ai_model import ModelCategory, ModelStatus


class AIModelBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=200)
    short_description: str = Field(..., max_length=500)
    description: Optional[str] = None
    category: ModelCategory = ModelCategory.other
    tags: List[str] = []
    price: float = Field(0.0, ge=0)
    thumbnail_url: Optional[str] = None
    demo_url: Optional[str] = None
    example_input: Optional[str] = None
    example_output: Optional[str] = None
    tech_stack: List[str] = []
    input_types: List[str] = []   # e.g. ["text", "image", "audio"]
    output_types: List[str] = []  # e.g. ["text", "audio"]
    model_params: List[Any] = []  # parameter definitions for sandbox UI
    license_type: str = "Commercial"
    version: str = "1.0.0"
    free_trial_limit: int = 5


class AIModelCreate(AIModelBase):
    pass


class AIModelUpdate(BaseModel):
    name: Optional[str] = None
    short_description: Optional[str] = None
    description: Optional[str] = None
    category: Optional[ModelCategory] = None
    tags: Optional[List[str]] = None
    price: Optional[float] = None
    thumbnail_url: Optional[str] = None
    status: Optional[ModelStatus] = None


class DeveloperOut(BaseModel):
    id: UUID
    username: str
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None
    model_config = {"from_attributes": True}


class AIModelOut(AIModelBase):
    id: UUID
    slug: str
    status: ModelStatus
    is_featured: bool
    total_downloads: int
    average_rating: float
    rating_count: int
    total_revenue: float
    docker_image_tag: Optional[str] = None
    developer: DeveloperOut
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class AIModelListOut(BaseModel):
    id: UUID
    name: str
    slug: str
    short_description: str
    category: ModelCategory
    tags: List[str]
    price: float
    thumbnail_url: Optional[str] = None
    is_featured: bool
    total_downloads: int
    average_rating: float
    rating_count: int
    input_types: List[str] = []
    output_types: List[str] = []
    model_params: List[Any] = []
    developer: DeveloperOut
    created_at: datetime

    model_config = {"from_attributes": True}