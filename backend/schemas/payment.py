from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from uuid import UUID
from models.payment import PurchaseStatus


class PurchaseCreate(BaseModel):
    model_id: UUID


class PurchaseOut(BaseModel):
    id: UUID
    amount: float
    currency: str
    status: PurchaseStatus
    license_key: Optional[str] = None
    created_at: datetime
    model_config = {"from_attributes": True}


class ReviewCreate(BaseModel):
    rating: int
    comment: Optional[str] = None
    is_anonymous: bool = False


class ReviewOut(BaseModel):
    id: UUID
    rating: int
    comment: Optional[str] = None
    is_anonymous: bool = False
    username: Optional[str] = None
    created_at: datetime
    user_id: UUID
    model_config = {"from_attributes": True}
