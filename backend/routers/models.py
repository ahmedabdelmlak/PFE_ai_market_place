from uuid import UUID
import re
import os
from datetime import datetime
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query, Body, UploadFile, File, Form
from starlette.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, and_
from sqlalchemy.orm import selectinload

from database import get_db
from models.ai_model import AIModel, ModelStatus, ModelCategory
from models.user import User
from models.sandbox_usage import SandboxUsage
from models.payment import Purchase, PurchaseStatus, PurchaseType
from schemas.ai_model import AIModelOut, AIModelListOut
from security import get_current_user
from services.sandbox_runner import run_sandbox as docker_run_sandbox
from services.resource_manager import resource_manager, QueueStatus
from datetime import datetime, timedelta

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


@router.get("/trending", response_model=List[AIModelListOut])
async def trending_models(db: AsyncSession = Depends(get_db)):
    """Models with the most purchases in the last 7 days."""
    since = datetime.utcnow() - timedelta(days=7)
    subq = (
        select(Purchase.model_id, func.count().label("cnt"))
        .where(Purchase.status == PurchaseStatus.completed, Purchase.created_at >= since)
        .group_by(Purchase.model_id)
        .subquery()
    )
    result = await db.execute(
        select(AIModel)
        .options(selectinload(AIModel.developer))
        .join(subq, AIModel.id == subq.c.model_id)
        .where(AIModel.status == ModelStatus.approved)
        .order_by(subq.c.cnt.desc())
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
    """Run model inference via its Docker container (text prompt only)."""
    return await _run_sandbox(model_id, body.prompt, body.params, None, None, db, current_user)


@router.post("/{model_id}/sandbox-upload")
async def run_sandbox_upload(
    model_id: UUID,
    prompt: str = Form(""),
    params: str = Form("{}"),
    file: UploadFile | None = File(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Run model inference with optional file upload (CSV, image, audio, etc.)."""
    import json as _json
    try:
        parsed_params = _json.loads(params) if params and params != "{}" else {}
    except (ValueError, TypeError):
        parsed_params = {}

    file_bytes = None
    file_name = None
    if file and file.filename:
        file_bytes = await file.read()
        file_name = file.filename

    return await _run_sandbox(model_id, prompt, parsed_params, file_bytes, file_name, db, current_user)


async def _run_sandbox(
    model_id: UUID,
    prompt: str,
    params: dict,
    file_bytes: bytes | None,
    file_name: str | None,
    db: AsyncSession,
    current_user: User,
):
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

    # ── Check purchase / daily trial limits ──────────────────────
    DAILY_LIMIT = 3
    purchase_result = await db.execute(
        select(Purchase).where(
            Purchase.user_id == current_user.id,
            Purchase.model_id == model_id,
            Purchase.status == PurchaseStatus.completed,
            or_(
                Purchase.purchase_type == "buy",
                and_(
                    Purchase.purchase_type == "rent",
                    Purchase.rental_expires_at > datetime.utcnow(),
                ),
            ),
        )
    )
    has_purchased = purchase_result.scalar_one_or_none() is not None

    remaining = None
    today = datetime.utcnow().date()

    if not has_purchased:
        usage_result = await db.execute(
            select(SandboxUsage).where(
                SandboxUsage.user_id == current_user.id,
                SandboxUsage.model_id == model_id,
            )
        )
        usage = usage_result.scalar_one_or_none()

        if usage:
            last_date = usage.last_used.date() if usage.last_used else today
            if last_date != today:
                usage.usage_count = 1
            elif usage.usage_count >= DAILY_LIMIT:
                raise HTTPException(
                    429,
                    f"Daily trial limit ({DAILY_LIMIT} runs/day) reached. Purchase the model for unlimited access."
                )
            else:
                usage.usage_count += 1
            usage.last_used = datetime.utcnow()
        else:
            usage = SandboxUsage(
                user_id=current_user.id,
                model_id=model_id,
                usage_count=1,
                last_used=datetime.utcnow(),
            )
            db.add(usage)
        await db.commit()
        remaining = max(0, DAILY_LIMIT - usage.usage_count)

    # ── Resource check: enqueue if insufficient RAM ────────────
    if not resource_manager.can_launch():
        queue_item = resource_manager.enqueue(
            model_name=model.name,
            user_id=current_user.id,
            model_id=model_id,
        )
        return {
            "status": "queued",
            "queue_id": queue_item.id,
            "message": f"System resources are busy. Your request is in queue (position {resource_manager.queue_size}).",
            "queue_position": resource_manager.queue_size,
            "model": model.name,
            "remaining_free_trials": remaining,
        }

    # ── Run the Docker container ───────────────────────────────
    sandbox_result = await docker_run_sandbox(
        docker_image_tag=model.docker_image_tag,
        user_input=prompt,
        params=params,
        input_file_bytes=file_bytes,
        input_file_name=file_name,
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


@router.get("/queue/{queue_id}")
async def check_queue_status(
    queue_id: str,
):
    """Check the status of a queued sandbox request."""
    item = resource_manager.get_user_item(queue_id)
    if not item:
        raise HTTPException(404, "Queue item not found")
    return {
        "queue_id": item.id,
        "model_name": item.model_name,
        "status": item.status.value,
        "time_in_queue": item.time_in_queue(),
        "message": _queue_message(item),
    }


def _queue_message(item) -> str:
    if item.status == QueueStatus.QUEUED:
        return "Your request is in queue. Waiting for available resources."
    elif item.status == QueueStatus.RUNNING:
        return "Your model is currently running."
    elif item.status == QueueStatus.TIMEOUT:
        return "System is busy. Please try again later."
    elif item.status == QueueStatus.COMPLETED:
        return "Execution completed."
    return ""


@router.get("/{model_id}/csv-template")
async def download_csv_template_public(
    model_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """Download the header-only CSV template for a model (public)."""
    result = await db.execute(select(AIModel).where(AIModel.id == model_id))
    model: AIModel | None = result.scalar_one_or_none()
    if not model:
        raise HTTPException(404, "Model not found")
    if not model.csv_template_path or not os.path.isfile(model.csv_template_path):
        raise HTTPException(404, "No CSV template available for this model")
    return FileResponse(
        model.csv_template_path,
        media_type="text/csv",
        filename=f"{model.name.replace(' ', '_')}_template.csv",
    )
