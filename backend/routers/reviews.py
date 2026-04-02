from uuid import UUID
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from database import get_db
from models.review import Review
from models.ai_model import AIModel, ModelStatus
from models.user import User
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
    """Submit a review for an AI model."""
    # Validate rating
    if payload.rating < 1 or payload.rating > 5:
        raise HTTPException(400, "Rating must be between 1 and 5")

    # Check model exists
    model_result = await db.execute(
        select(AIModel).where(AIModel.id == model_id, AIModel.status == ModelStatus.approved)
    )
    model = model_result.scalar_one_or_none()
    if not model:
        raise HTTPException(404, "Model not found")

    # Check for existing review
    existing = await db.execute(
        select(Review).where(Review.user_id == current_user.id, Review.model_id == model_id)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(400, "You have already reviewed this model")

    review = Review(
        rating=payload.rating,
        comment=payload.comment,
        user_id=current_user.id,
        model_id=model_id,
    )
    db.add(review)

    # Update model average rating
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
    return review


@router.get("/{model_id}", response_model=List[ReviewOut])
async def list_reviews(
    model_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """Get all reviews for a model."""
    result = await db.execute(
        select(Review).where(Review.model_id == model_id).order_by(Review.created_at.desc())
    )
    return result.scalars().all()


@router.delete("/{review_id}")
async def delete_review(
    review_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete own review."""
    result = await db.execute(select(Review).where(Review.id == review_id))
    review = result.scalar_one_or_none()
    if not review:
        raise HTTPException(404, "Review not found")
    if review.user_id != current_user.id:
        raise HTTPException(403, "Not your review")

    model_id = review.model_id
    await db.delete(review)

    # Recalculate average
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
