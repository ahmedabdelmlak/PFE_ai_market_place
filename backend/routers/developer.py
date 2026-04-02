import re
import os
import uuid
from uuid import UUID
from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks
import aiofiles

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from sqlalchemy.orm import selectinload

from database import get_db
from models.ai_model import AIModel, ModelStatus
from models.user import User
from models.upload_history import UploadHistory, UploadStatus
from models.notification import Notification, NotificationType
from schemas.ai_model import AIModelCreate, AIModelOut, AIModelUpdate
from security import get_current_user
from services.docker_tester import test_docker_image, load_docker_image, test_prebuilt_image

router = APIRouter(prefix="/developer", tags=["Developer Portal"])

UPLOAD_DIR = "/app/uploads"


def make_slug(name: str, suffix: str = "") -> str:
    base = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return f"{base}-{suffix}" if suffix else base


# ─── Helper: load pre-built Docker image + health check ───────
async def _background_docker_load_and_test(
    upload_id: uuid.UUID,
    model_id: uuid.UUID,
    model_name: str,
    developer_id: uuid.UUID,
    tar_path: str,
):
    """Background task: docker load a pre-built image from .tar, health-check it, update DB."""
    from database import async_session

    # ── Step 1: docker load ──────────────────────────────────────
    load_success, image_tag, load_log = await load_docker_image(tar_path)

    if not load_success:
        async with async_session() as db:
            upload_rec = await db.get(UploadHistory, upload_id)
            model_rec = await db.get(AIModel, model_id)
            if not upload_rec:
                return
            upload_rec.status = UploadStatus.test_failed
            upload_rec.build_log = load_log
            upload_rec.error_list = ["docker load failed — uploaded file is not a valid Docker image tar."]
            upload_rec.error_summary = (
                f"Failed to load Docker image for '{model_name}'. "
                "Make sure you exported it with: docker save <image>:latest -o image.tar"
            )
            upload_rec.resolved_at = datetime.utcnow()
            if model_rec:
                await db.delete(model_rec)
            upload_rec.model_id = None
            try:
                os.remove(tar_path)
            except OSError:
                pass
            db.add(upload_rec)
            db.add(Notification(
                user_id=developer_id,
                title="Image load failed",
                message=(
                    f"Could not load the Docker image for '{model_name}'. "
                    "Please export with `docker save <image>:latest -o image.tar` and try again."
                ),
                type=NotificationType.upload_failed,
                reference_id=upload_id,
                link="/developer",
            ))
            await db.commit()
        return

    # ── Step 2: health-check the loaded image ────────────────────
    result = await test_prebuilt_image(image_tag, model_name, str(upload_id)[:12])

    async with async_session() as db:
        upload_rec = await db.get(UploadHistory, upload_id)
        model_rec = await db.get(AIModel, model_id)

        if not upload_rec:
            return

        upload_rec.build_log = result.build_log
        upload_rec.run_log = result.run_log
        upload_rec.docker_image_tag = image_tag
        upload_rec.error_list = result.errors
        upload_rec.error_summary = result.error_summary
        upload_rec.resolved_at = datetime.utcnow()

        if result.success:
            # ── Test PASSED ──
            upload_rec.status = UploadStatus.test_passed
            if model_rec:
                model_rec.status = ModelStatus.pending
                model_rec.docker_image_tag = image_tag
            # Delete tar now — image is loaded in Docker daemon, no need to keep the file
            try:
                os.remove(tar_path)
            except OSError:
                pass
            db.add(Notification(
                user_id=developer_id,
                title="✅ Docker image test passed!",
                message=(
                    f"Your model \u2018{model_name}\u2019 passed the automated end-to-end test — "
                    "the platform ran your container with a dummy input and it produced valid output. "
                    "\n\nYour model is now pending admin review. "
                    "You will be notified once an admin approves or rejects it."
                ),
                type=NotificationType.upload_passed,
                reference_id=model_id,
                link="/developer",
            ))
        else:
            # ── Test FAILED ──
            upload_rec.status = UploadStatus.test_failed
            if model_rec:
                await db.delete(model_rec)
            upload_rec.model_id = None
            try:
                os.remove(tar_path)
            except OSError:
                pass
            error_count = len(result.errors)
            error_preview = "\n".join(result.errors[:5])
            db.add(Notification(
                user_id=developer_id,
                title="❌ Docker image test failed",
                message=(
                    f"Your model \u2018{model_name}\u2019 failed the automated test with "
                    f"{error_count} error(s):\n\n{error_preview}\n\n"
                    "The platform ran your container with a test input and it "
                    "either crashed or produced no output to /sandbox/output/. "
                    "Fix the issue and re-upload."
                ),
                type=NotificationType.upload_failed,
                reference_id=upload_id,
                link="/developer",
            ))

        db.add(upload_rec)
        await db.commit()


# ─── Upload model (pre-built Docker image as .tar) ────────────
@router.post("/models", response_model=AIModelOut, status_code=201)
async def upload_model(
    background_tasks: BackgroundTasks,
    name: str = Form(...),
    short_description: str = Form(...),
    description: Optional[str] = Form(None),
    category: str = Form("other"),
    tags: str = Form("[]"),               # JSON array string
    price: float = Form(0.0),
    thumbnail_url: Optional[str] = Form(None),
    demo_url: Optional[str] = Form(None),
    example_input: Optional[str] = Form(None),
    example_output: Optional[str] = Form(None),
    tech_stack: str = Form("[]"),         # JSON array string
    input_types: str = Form("[]"),         # JSON array string e.g. ["text","image"]
    output_types: str = Form("[]"),        # JSON array string e.g. ["audio","text"]
    model_params: str = Form("[]"),         # JSON array of parameter definitions
    license_type: str = Form("Commercial"),
    version: str = Form("1.0.0"),
    free_trial_limit: int = Form(5),
    image_tar: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Upload a pre-built Docker image (.tar exported with docker save) for health-check testing."""
    import json as _json

    if current_user.role.value not in ("developer", "admin"):
        raise HTTPException(403, "Only developers can upload models")

    # Validate uploaded tar
    if not image_tar.filename:
        raise HTTPException(400, "Docker image tar file is required")
    if not image_tar.filename.lower().endswith(".tar"):
        raise HTTPException(400, "File must be a .tar Docker image (use: docker save <image>:latest -o image.tar)")

    # Parse JSON arrays from form
    try:
        tags_list = _json.loads(tags) if tags and tags != "[]" else []
    except (ValueError, TypeError):
        tags_list = []
    try:
        tech_stack_list = _json.loads(tech_stack) if tech_stack and tech_stack != "[]" else []
    except (ValueError, TypeError):
        tech_stack_list = []
    try:
        input_types_list = _json.loads(input_types) if input_types and input_types != "[]" else []
    except (ValueError, TypeError):
        input_types_list = []
    try:
        output_types_list = _json.loads(output_types) if output_types and output_types != "[]" else []
    except (ValueError, TypeError):
        output_types_list = []
    try:
        model_params_list = _json.loads(model_params) if model_params and model_params != "[]" else []
    except (ValueError, TypeError):
        model_params_list = []

    slug = make_slug(name, str(current_user.id)[:8])
    existing = await db.execute(select(AIModel).where(AIModel.slug == slug))
    if existing.scalar_one_or_none():
        slug = f"{slug}-{uuid.uuid4().hex[:4]}"

    # Create model with status=draft (pending Docker test)
    model = AIModel(
        name=name,
        slug=slug,
        short_description=short_description,
        description=description,
        category=category,
        tags=tags_list,
        price=price,
        thumbnail_url=thumbnail_url,
        demo_url=demo_url,
        example_input=example_input,
        example_output=example_output,
        tech_stack=tech_stack_list,
        input_types=input_types_list,
        output_types=output_types_list,
        model_params=model_params_list,
        license_type=license_type,
        version=version,
        free_trial_limit=free_trial_limit,
        developer_id=current_user.id,
        status=ModelStatus.draft,
    )
    db.add(model)
    await db.flush()  # get model.id

    # Stream tar to disk in 1 MB chunks (avoids loading multi-GB image into memory)
    model_dir = os.path.join(UPLOAD_DIR, str(model.id))
    os.makedirs(model_dir, exist_ok=True)
    tar_path = os.path.join(model_dir, "image.tar")
    async with aiofiles.open(tar_path, "wb") as f:
        while True:
            chunk = await image_tar.read(1024 * 1024)
            if not chunk:
                break
            await f.write(chunk)
    model.model_file_path = tar_path

    # Create upload history record
    upload_rec = UploadHistory(
        developer_id=current_user.id,
        model_name=name,
        model_id=model.id,
        status=UploadStatus.testing,
        dockerfile_path=tar_path,
    )
    db.add(upload_rec)

    # Notify user: testing in progress
    notif = Notification(
        user_id=current_user.id,
        title="Model upload received",
        message=f"Your model '{name}' has been received. Loading and testing your Docker image...",
        type=NotificationType.upload_testing,
        reference_id=model.id,
        link="/developer",
    )
    db.add(notif)

    await db.commit()
    await db.refresh(model)

    # Launch background Docker test
    background_tasks.add_task(
        _background_docker_load_and_test,
        upload_rec.id,
        model.id,
        name,
        current_user.id,
        tar_path,
    )

    # Return model (eager-load developer)
    result2 = await db.execute(
        select(AIModel).options(selectinload(AIModel.developer)).where(AIModel.id == model.id)
    )
    return result2.scalar_one()


@router.get("/models", response_model=List[AIModelOut])
async def my_models(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(AIModel)
        .options(selectinload(AIModel.developer))
        .where(AIModel.developer_id == current_user.id)
    )
    return result.scalars().all()


@router.patch("/models/{model_id}", response_model=AIModelOut)
async def update_model(
    model_id: UUID,
    payload: AIModelUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(AIModel).where(AIModel.id == model_id))
    model: AIModel | None = result.scalar_one_or_none()
    if not model:
        raise HTTPException(404, "Model not found")
    if str(model.developer_id) != str(current_user.id) and current_user.role.value != "admin":
        raise HTTPException(403, "Forbidden")

    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(model, field, value)
    db.add(model)
    await db.commit()
    result2 = await db.execute(
        select(AIModel).options(selectinload(AIModel.developer)).where(AIModel.id == model.id)
    )
    return result2.scalar_one()


@router.post("/models/{model_id}/upload-file")
async def upload_model_file(
    model_id: UUID,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(AIModel).where(AIModel.id == model_id))
    model: AIModel | None = result.scalar_one_or_none()
    if not model or str(model.developer_id) != str(current_user.id):
        raise HTTPException(403, "Forbidden")

    os.makedirs(UPLOAD_DIR, exist_ok=True)
    dest = os.path.join(UPLOAD_DIR, f"{model_id}_{file.filename}")
    async with aiofiles.open(dest, "wb") as f:
        content = await file.read()
        await f.write(content)

    model.model_file_path = dest
    db.add(model)
    await db.commit()
    return {"filename": file.filename, "path": dest}


# ─── Upload History ────────────────────────────────────────────
@router.get("/upload-history")
async def get_upload_history(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get the developer's full upload history."""
    result = await db.execute(
        select(UploadHistory)
        .where(UploadHistory.developer_id == current_user.id)
        .order_by(desc(UploadHistory.created_at))
    )
    records = result.scalars().all()
    return [
        {
            "id": str(r.id),
            "model_name": r.model_name,
            "model_id": str(r.model_id) if r.model_id else None,
            "status": r.status.value,
            "error_list": r.error_list or [],
            "error_summary": r.error_summary,
            "build_log": r.build_log[:2000] if r.build_log else None,
            "run_log": r.run_log[:2000] if r.run_log else None,
            "created_at": r.created_at.isoformat() if r.created_at else None,
            "resolved_at": r.resolved_at.isoformat() if r.resolved_at else None,
        }
        for r in records
    ]
