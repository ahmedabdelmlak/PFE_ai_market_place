from uuid import UUID
from typing import List
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload

from database import get_db
from models.wishlist import Wishlist
from models.ai_model import AIModel, ModelStatus
from models.user import User
from security import get_current_user

router = APIRouter(prefix="/wishlist", tags=["Wishlist"])


class WishlistItemOut(BaseModel):
    id: UUID
    model_id: UUID
    model_name: str
    model_slug: str
    price: float
    sale_price: float | None = None
    sale_end: str | None = None
    thumbnail_url: str | None = None
    category: str
    average_rating: float
    created_at: str

    model_config = {"from_attributes": True}


class WishlistToggleResponse(BaseModel):
    added: bool
    message: str


@router.get("", response_model=List[WishlistItemOut])
async def get_wishlist(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Wishlist)
        .options(selectinload(Wishlist.model))
        .where(Wishlist.user_id == current_user.id)
        .order_by(Wishlist.created_at.desc())
    )
    items = result.scalars().all()
    out = []
    for w in items:
        m = w.model
        if not m:
            continue
        out.append(WishlistItemOut(
            id=w.id,
            model_id=m.id,
            model_name=m.name,
            model_slug=m.slug,
            price=m.price,
            sale_price=m.sale_price,
            sale_end=m.sale_end.isoformat() if m.sale_end else None,
            thumbnail_url=m.thumbnail_url,
            category=m.category.value if m.category else "other",
            average_rating=m.average_rating or 0.0,
            created_at=w.created_at.isoformat() if w.created_at else "",
        ))
    return out


@router.post("/toggle/{model_id}", response_model=WishlistToggleResponse)
async def toggle_wishlist(
    model_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(AIModel).where(AIModel.id == model_id, AIModel.status == ModelStatus.approved)
    )
    if not result.scalar_one_or_none():
        raise HTTPException(404, "Model not found")

    existing = await db.execute(
        select(Wishlist).where(
            and_(Wishlist.user_id == current_user.id, Wishlist.model_id == model_id)
        )
    )
    w = existing.scalar_one_or_none()

    if w:
        await db.delete(w)
        await db.commit()
        return WishlistToggleResponse(added=False, message="Removed from wishlist")
    else:
        w = Wishlist(user_id=current_user.id, model_id=model_id)
        db.add(w)
        await db.commit()
        return WishlistToggleResponse(added=True, message="Added to wishlist")


@router.get("/is-wishlisted/{model_id}")
async def is_wishlisted(
    model_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    existing = await db.execute(
        select(Wishlist).where(
            and_(Wishlist.user_id == current_user.id, Wishlist.model_id == model_id)
        )
    )
    return {"wishlisted": existing.scalar_one_or_none() is not None}
