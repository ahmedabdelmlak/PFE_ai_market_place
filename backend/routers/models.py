from uuid import UUID
import re
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query, Body
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from sqlalchemy.orm import selectinload

from database import get_db
from models.ai_model import AIModel, ModelStatus, ModelCategory
from models.user import User
from models.sandbox_usage import SandboxUsage
from models.payment import Purchase, PurchaseStatus
from schemas.ai_model import AIModelOut, AIModelListOut
from security import get_current_user
from services.sandbox_runner import run_sandbox as docker_run_sandbox

router = APIRouter(prefix="/models", tags=["AI Models"])


class SandboxRequest(BaseModel):
    prompt: str
    params: Dict[str, Any] = {}


def make_slug(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug


@router.get("", response_model=List[AIModelListOut])
async def list_models(
    search: Optional[str] = Query(None),
    category: Optional[ModelCategory] = Query(None),
    tag: Optional[str] = Query(None),
    min_price: Optional[float] = Query(None),
    max_price: Optional[float] = Query(None),
    featured: Optional[bool] = Query(None),
    sort_by: str = Query("created_at"),
    limit: int = Query(20, le=100),
    offset: int = Query(0),
    db: AsyncSession = Depends(get_db),
):
    q = select(AIModel).where(AIModel.status == ModelStatus.approved)

    if search:
        q = q.where(or_(
            AIModel.name.ilike(f"%{search}%"),
            AIModel.short_description.ilike(f"%{search}%"),
        ))
    if category:
        q = q.where(AIModel.category == category)
    if tag:
        q = q.where(AIModel.tags.op("@>")(f'["{tag}"]'))
    if featured is not None:
        q = q.where(AIModel.is_featured == featured)
    if min_price is not None:
        q = q.where(AIModel.price >= min_price)
    if max_price is not None:
        q = q.where(AIModel.price <= max_price)

    sort_col = {
        "created_at": AIModel.created_at,
        "price": AIModel.price,
        "rating": AIModel.average_rating,
        "downloads": AIModel.total_downloads,
    }.get(sort_by, AIModel.created_at)

    q = q.options(selectinload(AIModel.developer))
    q = q.order_by(sort_col.desc()).offset(offset).limit(limit)
    result = await db.execute(q)
    return result.scalars().all()


@router.get("/count")
async def model_count(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(func.count()).where(AIModel.status == ModelStatus.approved)
    )
    return {"count": result.scalar()}


@router.get("/featured", response_model=List[AIModelListOut])
async def featured_models(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(AIModel)
        .options(selectinload(AIModel.developer))
        .where(AIModel.status == ModelStatus.approved, AIModel.is_featured == True)
        .order_by(AIModel.average_rating.desc())
        .limit(6)
    )
    return result.scalars().all()


@router.get("/{slug}", response_model=AIModelOut)
async def get_model(slug: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(AIModel)
        .options(selectinload(AIModel.developer))
        .where(AIModel.slug == slug, AIModel.status == ModelStatus.approved)
    )
    model = result.scalar_one_or_none()
    if not model:
        raise HTTPException(404, "Model not found")
    return model


@router.post("/{model_id}/sandbox")
async def run_sandbox_endpoint(
    model_id: UUID,
    body: SandboxRequest = Body(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Run model inference via its Docker container in the live sandbox."""
    prompt = body.prompt
    params = body.params
    result = await db.execute(
        select(AIModel).where(AIModel.id == model_id, AIModel.status == ModelStatus.approved)
    )
    model = result.scalar_one_or_none()
    if not model:
        raise HTTPException(404, "Model not found or not approved")

    # ── Check the model has a Docker image ─────────────────────
    if not model.docker_image_tag:
        raise HTTPException(
            400,
            "This model does not have a Docker image available for sandbox testing."
        )

    # ── Check purchase / free trial limits ─────────────────────
    purchase_result = await db.execute(
        select(Purchase).where(
            Purchase.user_id == current_user.id,
            Purchase.model_id == model_id,
            Purchase.status == PurchaseStatus.completed,
        )
    )
    has_purchased = purchase_result.scalar_one_or_none() is not None

    if not has_purchased:
        usage_result = await db.execute(
            select(SandboxUsage).where(
                SandboxUsage.user_id == current_user.id,
                SandboxUsage.model_id == model_id,
            )
        )
        usage = usage_result.scalar_one_or_none()

        if usage and usage.usage_count >= model.free_trial_limit:
            raise HTTPException(
                429,
                f"Free trial limit ({model.free_trial_limit}) reached. Purchase the model for unlimited access."
            )

        if usage:
            usage.usage_count += 1
        else:
            usage = SandboxUsage(
                user_id=current_user.id,
                model_id=model_id,
                usage_count=1,
            )
            db.add(usage)
        await db.commit()

    # ── Get remaining trials ───────────────────────────────────
    remaining = None
    if not has_purchased:
        usage_result = await db.execute(
            select(SandboxUsage).where(
                SandboxUsage.user_id == current_user.id,
                SandboxUsage.model_id == model_id,
            )
        )
        usage = usage_result.scalar_one_or_none()
        remaining = max(0, model.free_trial_limit - (usage.usage_count if usage else 0))

    # ── Run the Docker container ───────────────────────────────
    sandbox_result = await docker_run_sandbox(
        docker_image_tag=model.docker_image_tag,
        user_input=prompt,
        params=params,
    )

    if not sandbox_result.success:
        return {
            "model": model.name,
            "input": prompt,
            "output_type": "error",
            "content": sandbox_result.error or "Container execution failed",
            "filename": None,
            "mime_type": "text/plain",
            "latency_ms": sandbox_result.latency_ms,
            "remaining_free_trials": remaining,
        }

    return {
        "model": model.name,
        "input": prompt,
        "output_type": sandbox_result.output_type,
        "content": sandbox_result.content,
        "filename": sandbox_result.filename,
        "mime_type": sandbox_result.mime_type,
        "latency_ms": sandbox_result.latency_ms,
        "remaining_free_trials": remaining,
    }
