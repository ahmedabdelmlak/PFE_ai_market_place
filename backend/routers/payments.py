import secrets
from uuid import UUID
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from pydantic import BaseModel

from database import get_db
from models.payment import Purchase, PurchaseStatus
from models.ai_model import AIModel, ModelStatus
from models.user import User
from schemas.payment import PurchaseCreate, PurchaseOut
from security import get_current_user

router = APIRouter(prefix="/payments", tags=["Payments"])


class PurchasedModelOut(BaseModel):
    id: str
    name: str
    slug: str
    short_description: str
    category: str
    version: str
    docker_image_tag: Optional[str] = None
    input_types: list = []
    output_types: list = []
    license_key: str
    purchased_at: str

    model_config = {"from_attributes": True}


@router.post("/purchase", response_model=PurchaseOut, status_code=201)
async def purchase_model(
    payload: PurchaseCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(AIModel).where(AIModel.id == payload.model_id, AIModel.status == ModelStatus.approved)
    )
    model: AIModel | None = result.scalar_one_or_none()
    if not model:
        raise HTTPException(404, "Model not found")

    # Check if already purchased
    existing = await db.execute(
        select(Purchase).where(
            Purchase.user_id == current_user.id,
            Purchase.model_id == model.id,
            Purchase.status == PurchaseStatus.completed,
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(400, "Model already purchased")

    license_key = secrets.token_hex(32)
    purchase = Purchase(
        user_id=current_user.id,
        model_id=model.id,
        amount=model.price,
        license_key=license_key,
        status=PurchaseStatus.completed,  # simulated payment
    )
    db.add(purchase)
    model.total_downloads += 1
    model.total_revenue += model.price
    db.add(model)
    await db.commit()
    await db.refresh(purchase)
    return purchase


@router.get("/my-purchases", response_model=List[PurchaseOut])
async def my_purchases(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Purchase).where(Purchase.user_id == current_user.id)
    )
    return result.scalars().all()


@router.get("/my-models", response_model=List[PurchasedModelOut])
async def my_purchased_models(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get all models the user has purchased with docker image info (for desktop app)."""
    result = await db.execute(
        select(Purchase)
        .options(selectinload(Purchase.ai_model))
        .where(
            Purchase.user_id == current_user.id,
            Purchase.status == PurchaseStatus.completed,
        )
    )
    purchases = result.scalars().all()
    out = []
    for p in purchases:
        m = p.ai_model
        if not m:
            continue
        out.append(PurchasedModelOut(
            id=str(m.id),
            name=m.name,
            slug=m.slug,
            short_description=m.short_description,
            category=m.category.value if m.category else "other",
            version=m.version or "1.0.0",
            docker_image_tag=m.docker_image_tag,
            input_types=m.input_types or [],
            output_types=m.output_types or [],
            license_key=p.license_key or "",
            purchased_at=p.created_at.isoformat() if p.created_at else "",
        ))
    return out
