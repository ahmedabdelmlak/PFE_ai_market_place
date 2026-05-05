import re
import os
import uuid
from uuid import UUID
from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks
from starlette.responses import FileResponse
import aiofiles

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from sqlalchemy.orm import selectinload

from database import get_db
from models.ai_model import AIModel, ModelStatus
from models.user import User
from models.upload_history import UploadHistory, UploadStatus
from models.notification import Notification, NotificationType
from models.wishlist import Wishlist
from models.payment import Purchase
from models.review import Review
from models.sandbox_usage import SandboxUsage
from models.report import Report
from models.withdraw import Withdraw, WithdrawStatus
from schemas.ai_model import AIModelCreate, AIModelOut, AIModelUpdate
from security import get_current_user
from services.docker_tester import test_docker_image, load_docker_image, test_prebuilt_image

router = APIRouter(prefix="/developer", tags=["Developer Portal"])

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "/app/uploads")
# Ensure the directory exists right away or is at least platform-independent if we want to fallback
if os.name == 'nt' and UPLOAD_DIR == "/app/uploads":
    UPLOAD_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "uploads"))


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
    input_types: list = None,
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
    result = await test_prebuilt_image(image_tag, model_name, str(upload_id)[:12], input_types)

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
    rental_options: str = Form("[]"),       # JSON array e.g. [{"period":"day","price":1.99}]
    license_type: str = Form("Commercial"),
    version: str = Form("1.0.0"),
    free_trial_limit: int = Form(5),
    csv_template: UploadFile = File(None),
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

    # Normalize format metadata for developer uploads:
    # - fallback to text when no type is provided
    # - disallow video across the platform
    allowed_types = {"text", "image", "audio", "csv", "excel", "pdf"}
    input_types_list = [t for t in input_types_list if t in allowed_types]
    output_types_list = [t for t in output_types_list if t in allowed_types]
    if not input_types_list:
        input_types_list = ["text"]
    if not output_types_list:
        output_types_list = ["text"]

    try:
        model_params_list = _json.loads(model_params) if model_params and model_params != "[]" else []
    except (ValueError, TypeError):
        model_params_list = []

    try:
        rental_options_list = _json.loads(rental_options) if rental_options and rental_options != "[]" else []
    except (ValueError, TypeError):
        rental_options_list = []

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
        rental_options=rental_options_list,
        license_type=license_type,
        version=version,
        free_trial_limit=free_trial_limit,
        developer_id=current_user.id,
        status=ModelStatus.draft,
    )
    db.add(model)
    await db.flush()  # get model.id

    # ── Process CSV template (if provided) ──
    if csv_template and csv_template.filename:
        import csv as _csv
        import io as _io
        csv_content = await csv_template.read()
        # Parse CSV and extract header columns only (strip all data rows)
        try:
            reader = _csv.reader(_io.StringIO(csv_content.decode("utf-8-sig")))
            rows = list(reader)
            if rows:
                header = rows[0]
                # Re-save as header-only CSV
                csv_dir = os.path.join(UPLOAD_DIR, str(model.id))
                os.makedirs(csv_dir, exist_ok=True)
                csv_path = os.path.join(csv_dir, "template.csv")
                with open(csv_path, "w", encoding="utf-8", newline="") as f:
                    writer = _csv.writer(f)
                    writer.writerow(header)
                model.csv_template_path = csv_path
        except Exception:
            pass  # silently ignore malformed CSV; developer can still upload
        finally:
            await csv_template.seek(0)  # reset for potential future reads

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
        input_types_list,  # pass so auto-test can provide appropriate test files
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


@router.get("/models/{model_id}/csv-template")
async def download_csv_template(
    model_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Download the header-only CSV template for a model (developers & admins)"""
    result = await db.execute(select(AIModel).where(AIModel.id == model_id))
    model: AIModel | None = result.scalar_one_or_none()
    if not model:
        raise HTTPException(404, "Model not found")

    # Allow anyone to download (users need it for testing, admins for review)
    if not model.csv_template_path or not os.path.isfile(model.csv_template_path):
        raise HTTPException(404, "No CSV template available for this model")

    return FileResponse(
        model.csv_template_path,
        media_type="text/csv",
        filename=f"{model.name.replace(' ', '_')}_template.csv",
    )


@router.patch("/models/{model_id}", response_model=AIModelOut)
async def update_model(
    model_id: UUID,
    payload: AIModelUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(AIModel).options(selectinload(AIModel.developer)).where(AIModel.id == model_id)
    )
    model: AIModel | None = result.scalar_one_or_none()
    if not model:
        raise HTTPException(404, "Model not found")
    if str(model.developer_id) != str(current_user.id) and current_user.role.value != "admin":
        raise HTTPException(403, "Forbidden")

    data = payload.model_dump(exclude_none=True)

    is_editing_approved = (
        model.status == ModelStatus.approved and
        current_user.role.value != "admin"
    )

    new_sale_price = data.get("sale_price")
    new_sale_end = data.get("sale_end")
    had_sale = model.sale_price is not None
    is_setting_sale = new_sale_price is not None and new_sale_price > 0

    for field, value in data.items():
        setattr(model, field, value)

    if is_editing_approved:
        model.status = ModelStatus.pending
        db.add(Notification(
            user_id=current_user.id,
            title="Model sent for re-approval",
            message=f"Your edits to '{model.name}' have been saved. The model is now pending admin re-approval.",
            type=NotificationType.info,
            reference_id=model.id,
            link="/developer",
        ))

    db.add(model)
    await db.commit()

    if is_setting_sale:
        wishlist_result = await db.execute(
            select(Wishlist).options(selectinload(Wishlist.user)).where(Wishlist.model_id == model.id)
        )
        wishlist_items = wishlist_result.scalars().all()
        notified_ids = set()
        for w in wishlist_items:
            if w.user_id in notified_ids or w.user_id == current_user.id:
                continue
            notified_ids.add(w.user_id)
            db.add(Notification(
                user_id=w.user_id,
                title="Price drop alert!",
                message=f"'{model.name}' is now on sale for ${new_sale_price:.2f}! Grab it before the offer ends.",
                type=NotificationType.info,
                reference_id=model.id,
                link=f"/marketplace/{model.slug}",
            ))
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


@router.delete("/models/{model_id}")
async def delete_own_model(
    model_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(AIModel).where(AIModel.id == model_id))
    model: AIModel | None = result.scalar_one_or_none()
    if not model:
        raise HTTPException(404, "Model not found")
    if str(model.developer_id) != str(current_user.id) and current_user.role.value != "admin":
        raise HTTPException(403, "Forbidden")

    # Delete related records first (foreign key constraints)
    for table_cls, filter_col in [
        (Wishlist, Wishlist.model_id),
        (SandboxUsage, SandboxUsage.model_id),
        (Review, Review.model_id),
        (Purchase, Purchase.model_id),
        (UploadHistory, UploadHistory.model_id),
        (Report, Report.model_id),
    ]:
        rel_result = await db.execute(select(table_cls).where(filter_col == model_id))
        for rec in rel_result.scalars().all():
            await db.delete(rec)

    # Delete notifications referencing this model
    notif_result = await db.execute(
        select(Notification).where(Notification.reference_id == model_id)
    )
    for n in notif_result.scalars().all():
        await db.delete(n)

    await db.delete(model)
    await db.commit()
    return {"message": f"Model '{model.name}' deleted"}


# ─── Withdrawal ──────────────────────────────────────────

PLATFORM_FEE = 0.20  # 20% market fee

@router.get("/withdrawals")
async def my_withdrawals(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List developer's withdrawal history."""
    result = await db.execute(
        select(Withdraw)
        .where(Withdraw.developer_id == current_user.id)
        .order_by(Withdraw.created_at.desc())
    )
    withdrawals = result.scalars().all()
    return [
        {
            "id": str(w.id),
            "amount": w.amount,
            "fee": w.fee,
            "net_amount": w.net_amount,
            "status": w.status.value,
            "notes": w.notes,
            "created_at": w.created_at.isoformat() if w.created_at else None,
            "resolved_at": w.resolved_at.isoformat() if w.resolved_at else None,
        }
        for w in withdrawals
    ]


@router.get("/balance")
async def developer_balance(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get developer's current balance and withdrawal info."""
    # Total earned from approved models
    models_result = await db.execute(
        select(AIModel).where(AIModel.developer_id == current_user.id)
    )
    models = models_result.scalars().all()
    total_revenue = sum(m.total_revenue for m in models)

    # Total already withdrawn
    withdrawn_result = await db.execute(
        select(func.coalesce(func.sum(Withdraw.net_amount), 0))
        .where(
            Withdraw.developer_id == current_user.id,
            Withdraw.status == WithdrawStatus.completed,
        )
    )
    total_withdrawn = withdrawn_result.scalar() or 0

    # Fees paid (already deducted from withdrawn)
    fees_result = await db.execute(
        select(func.coalesce(func.sum(Withdraw.fee), 0))
        .where(
            Withdraw.developer_id == current_user.id,
            Withdraw.status == WithdrawStatus.completed,
        )
    )
    total_fees = fees_result.scalar() or 0

    available = total_revenue - total_withdrawn - total_fees

    # If available > 0, show withdrawal preview (80% of available)
    can_withdraw = available >= 10.0
    net_amount = round(available * (1 - PLATFORM_FEE), 3) if available > 0 else 0
    fee_amount = round(available * PLATFORM_FEE, 3) if available > 0 else 0

    return {
        "total_revenue": round(total_revenue, 3),
        "total_withdrawn": round(total_withdrawn, 3),
        "total_fees": round(total_fees, 3),
        "available": round(available, 3),
        "can_withdraw": can_withdraw,
        "fee_rate": PLATFORM_FEE * 100,
        "net_preview": net_amount,
        "fee_preview": fee_amount,
    }


@router.post("/withdraw")
async def request_withdrawal(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Request a withdrawal of available balance (minus 20% platform fee)."""
    # Recalculate available balance
    models_result = await db.execute(
        select(AIModel).where(AIModel.developer_id == current_user.id)
    )
    models = models_result.scalars().all()
    total_revenue = sum(m.total_revenue for m in models)

    withdrawn_result = await db.execute(
        select(func.coalesce(func.sum(Withdraw.net_amount), 0))
        .where(
            Withdraw.developer_id == current_user.id,
            Withdraw.status == WithdrawStatus.completed,
        )
    )
    total_withdrawn = withdrawn_result.scalar() or 0

    fees_result = await db.execute(
        select(func.coalesce(func.sum(Withdraw.fee), 0))
        .where(
            Withdraw.developer_id == current_user.id,
            Withdraw.status == WithdrawStatus.completed,
        )
    )
    total_fees = fees_result.scalar() or 0

    available = total_revenue - total_withdrawn - total_fees

    if available < 10.0:
        raise HTTPException(400, "Minimum withdrawal amount is 10 TND")

    # Check no pending withdrawals
    pending = await db.execute(
        select(Withdraw).where(
            Withdraw.developer_id == current_user.id,
            Withdraw.status == WithdrawStatus.pending,
        )
    )
    if pending.scalar_one_or_none():
        raise HTTPException(400, "You already have a pending withdrawal request")

    net = round(available * (1 - PLATFORM_FEE), 3)
    fee = round(available * PLATFORM_FEE, 3)

    w = Withdraw(
        amount=round(available, 3),
        fee=fee,
        net_amount=net,
        developer_id=current_user.id,
    )
    db.add(w)
    await db.commit()
    await db.refresh(w)

    return {
        "message": f"Withdrawal of {net} TND requested (20% platform fee applied)",
        "withdrawal": {
            "id": str(w.id),
            "amount": w.amount,
            "fee": w.fee,
            "net_amount": w.net_amount,
            "status": w.status.value,
        },
    }
