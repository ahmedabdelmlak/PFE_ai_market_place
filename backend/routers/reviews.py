from uuid import UUID
from typing import List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, and_
from sqlalchemy.orm import selectinload

from database import get_db
from models.review import Review
from models.ai_model import AIModel, ModelStatus
from models.user import User
from models.payment import Purchase, PurchaseStatus, PurchaseType
from schemas.payment import ReviewCreate, ReviewOut
from security import get_current_user

router = APIRouter(prefix="/reviews", tags=["Reviews"])


@router.post("/{model_id}", response_model=ReviewOut, status_code=201)
async def create_review(
    model_id: UUID,
    payload: ReviewCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Submit a review — only buyers or active renters can review."""
    if payload.rating < 1 or payload.rating > 5:
        raise HTTPException(400, "Rating must be between 1 and 5")

    result = await db.execute(
        select(AIModel).where(AIModel.id == model_id, AIModel.status == ModelStatus.approved)
    )
    model = result.scalar_one_or_none()
    if not model:
        raise HTTPException(404, "Model not found")

    # Check if user has purchased or has active rental
    purchase = await db.execute(
        select(Purchase).where(
            Purchase.user_id == current_user.id,
            Purchase.model_id == model_id,
            Purchase.status == PurchaseStatus.completed,
            or_(
                Purchase.purchase_type == PurchaseType.buy,
                and_(
                    Purchase.purchase_type == PurchaseType.rent,
                    Purchase.rental_expires_at > datetime.utcnow(),
                ),
            ),
        )
    )
    if not purchase.scalar_one_or_none():
        raise HTTPException(403, "Only buyers or renters can review this model")

    # One review per user per model
    existing = await db.execute(
        select(Review).where(Review.user_id == current_user.id, Review.model_id == model_id)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(400, "You have already reviewed this model")

    review = Review(
        rating=payload.rating,
        comment=payload.comment,
        is_anonymous=payload.is_anonymous,
        user_id=current_user.id,
        model_id=model_id,
    )
    db.add(review)
    await db.flush()

    avg_result = await db.execute(
        select(func.avg(Review.rating), func.count(Review.id)).where(Review.model_id == model_id)
    )
    avg_row = avg_result.one()
    model.average_rating = round(float(avg_row[0] or 0), 2)
    model.rating_count = int(avg_row[1] or 0)
    db.add(model)
    await db.commit()
    await db.refresh(review)

    out = ReviewOut(
        id=review.id,
        rating=review.rating,
        comment=review.comment,
        is_anonymous=review.is_anonymous,
        username=None if review.is_anonymous else current_user.username,
        created_at=review.created_at,
        user_id=review.user_id,
    )
    return out


@router.get("/{model_id}", response_model=List[ReviewOut])
async def list_reviews(
    model_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """Get all reviews for a model with usernames (hidden if anonymous)."""
    result = await db.execute(
        select(Review)
        .options(selectinload(Review.user))
        .where(Review.model_id == model_id)
        .order_by(Review.created_at.desc())
    )
    reviews = result.scalars().all()
    out = []
    for r in reviews:
        out.append(ReviewOut(
            id=r.id,
            rating=r.rating,
            comment=r.comment,
            is_anonymous=r.is_anonymous,
            username=None if r.is_anonymous else (r.user.username if r.user else "Unknown"),
            created_at=r.created_at,
            user_id=r.user_id,
        ))
    return out


@router.delete("/{review_id}")
async def delete_review(
    review_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete own review, or admin can delete any."""
    result = await db.execute(select(Review).where(Review.id == review_id))
    review = result.scalar_one_or_none()
    if not review:
        raise HTTPException(404, "Review not found")

    is_admin = current_user.role.value == "admin"
    if review.user_id != current_user.id and not is_admin:
        raise HTTPException(403, "Not your review")

    model_id = review.model_id
    await db.delete(review)

    avg_result = await db.execute(
        select(func.avg(Review.rating), func.count(Review.id)).where(Review.model_id == model_id)
    )
    avg_row = avg_result.one()
    model_result = await db.execute(select(AIModel).where(AIModel.id == model_id))
    model = model_result.scalar_one_or_none()
    if model:
        model.average_rating = round(float(avg_row[0] or 0), 2)
        model.rating_count = int(avg_row[1] or 0)
        db.add(model)

    await db.commit()
    return {"message": "Review deleted"}
