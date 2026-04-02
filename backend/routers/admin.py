from uuid import UUID
from typing import List, Optional, Dict, Any
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query, Body
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc, and_
from sqlalchemy.orm import selectinload
from pydantic import BaseModel

from database import get_db
from models.ai_model import AIModel, ModelStatus
from models.user import User, UserRole
from models.payment import Purchase, PurchaseStatus
from models.upload_history import UploadHistory, UploadStatus
from models.notification import Notification, NotificationType
from models.review import Review
from models.report import Report, ReportStatus
from schemas.ai_model import AIModelOut
from schemas.user import UserOut
from security import get_current_admin
from services.sandbox_runner import run_sandbox as docker_run_sandbox

router = APIRouter(prefix="/admin", tags=["Admin Console"])


# ─── Schemas ─────────────────────────────────────────────────
class BroadcastPayload(BaseModel):
    title: str
    message: str


class ResolveReportPayload(BaseModel):
    status: str
    admin_note: Optional[str] = None


class AdminTestRequest(BaseModel):
    prompt: str
    params: Dict[str, Any] = {}


class AdminUpdateModelParams(BaseModel):
    model_params: List[Any] = []


@router.get("/stats")
async def platform_stats(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    total_users = (await db.execute(select(func.count()).select_from(User))).scalar()
    total_models = (await db.execute(select(func.count()).select_from(AIModel))).scalar()
    pending_models = (await db.execute(
        select(func.count()).where(AIModel.status == ModelStatus.pending)
    )).scalar()
    approved_models = (await db.execute(
        select(func.count()).where(AIModel.status == ModelStatus.approved)
    )).scalar()
    total_revenue = (await db.execute(select(func.sum(Purchase.amount)))).scalar() or 0.0

    return {
        "total_users": total_users,
        "total_models": total_models,
        "pending_models": pending_models,
        "approved_models": approved_models,
        "total_revenue": round(total_revenue, 2),
    }


@router.get("/models/pending", response_model=List[AIModelOut])
async def pending_models(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    result = await db.execute(
        select(AIModel)
        .options(selectinload(AIModel.developer))
        .where(AIModel.status == ModelStatus.pending)
    )
    return result.scalars().all()


@router.patch("/models/{model_id}/approve", response_model=AIModelOut)
async def approve_model(
    model_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    result = await db.execute(select(AIModel).where(AIModel.id == model_id))
    model = result.scalar_one_or_none()
    if not model:
        raise HTTPException(404, "Model not found")
    model.status = ModelStatus.approved
    db.add(model)

    # Update upload history
    uh_result = await db.execute(
        select(UploadHistory).where(
            UploadHistory.model_id == model_id,
            UploadHistory.status == UploadStatus.test_passed,
        )
    )
    uh = uh_result.scalar_one_or_none()
    if uh:
        uh.status = UploadStatus.approved
        uh.resolved_at = datetime.utcnow()
        db.add(uh)

    # Notify developer
    notif = Notification(
        user_id=model.developer_id,
        title="Model approved!",
        message=f"Your model '{model.name}' has been approved and is now live on the marketplace.",
        type=NotificationType.model_approved,
        reference_id=model_id,
        link=f"/marketplace/{model.slug}",
    )
    db.add(notif)

    await db.commit()
    result2 = await db.execute(
        select(AIModel).options(selectinload(AIModel.developer)).where(AIModel.id == model_id)
    )
    return result2.scalar_one()


@router.patch("/models/{model_id}/reject", response_model=AIModelOut)
async def reject_model(
    model_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    result = await db.execute(select(AIModel).where(AIModel.id == model_id))
    model = result.scalar_one_or_none()
    if not model:
        raise HTTPException(404, "Model not found")
    model.status = ModelStatus.rejected
    db.add(model)

    # Update upload history
    uh_result = await db.execute(
        select(UploadHistory).where(
            UploadHistory.model_id == model_id,
            UploadHistory.status == UploadStatus.test_passed,
        )
    )
    uh = uh_result.scalar_one_or_none()
    if uh:
        uh.status = UploadStatus.rejected
        uh.resolved_at = datetime.utcnow()
        db.add(uh)

    # Notify developer
    notif = Notification(
        user_id=model.developer_id,
        title="Model rejected",
        message=f"Your model '{model.name}' has been rejected by an admin. You may revise and resubmit.",
        type=NotificationType.model_rejected,
        reference_id=model_id,
        link="/developer",
    )
    db.add(notif)

    await db.commit()
    result2 = await db.execute(
        select(AIModel).options(selectinload(AIModel.developer)).where(AIModel.id == model_id)
    )
    return result2.scalar_one()


@router.patch("/models/{model_id}/feature")
async def toggle_feature(
    model_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    result = await db.execute(select(AIModel).where(AIModel.id == model_id))
    model = result.scalar_one_or_none()
    if not model:
        raise HTTPException(404, "Model not found")
    model.is_featured = not model.is_featured
    db.add(model)
    await db.commit()
    return {"is_featured": model.is_featured}


@router.post("/models/{model_id}/test")
async def admin_test_model(
    model_id: UUID,
    body: AdminTestRequest = Body(...),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    """Admin can test any model (including pending) before approving or rejecting."""
    prompt = body.prompt
    params = body.params
    result = await db.execute(select(AIModel).where(AIModel.id == model_id))
    model = result.scalar_one_or_none()
    if not model:
        raise HTTPException(404, "Model not found")
    if not model.docker_image_tag:
        raise HTTPException(400, "This model does not have a Docker image available for testing.")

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
        }

    return {
        "model": model.name,
        "input": prompt,
        "params_used": params,
        "output_type": sandbox_result.output_type,
        "content": sandbox_result.content,
        "filename": sandbox_result.filename,
        "mime_type": sandbox_result.mime_type,
        "latency_ms": sandbox_result.latency_ms,
        "stdout": sandbox_result.stdout,
    }


@router.patch("/models/{model_id}/params", response_model=AIModelOut)
async def update_model_params(
    model_id: UUID,
    body: AdminUpdateModelParams,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    """Admin can update the model_params (sandbox UI parameters) for any model."""
    result = await db.execute(select(AIModel).where(AIModel.id == model_id))
    model = result.scalar_one_or_none()
    if not model:
        raise HTTPException(404, "Model not found")
    model.model_params = body.model_params
    db.add(model)
    await db.commit()
    result2 = await db.execute(
        select(AIModel).options(selectinload(AIModel.developer)).where(AIModel.id == model_id)
    )
    return result2.scalar_one()


@router.get("/users", response_model=List[UserOut])
async def list_users(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    result = await db.execute(select(User))
    return result.scalars().all()


@router.patch("/users/{user_id}/role")
async def change_role(
    user_id: UUID,
    role: UserRole,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(404, "User not found")
    user.role = role
    db.add(user)
    await db.commit()
    return {"message": f"Role updated to {role}"}


# ─── All Models (any status) ─────────────────────────────────
@router.get("/models", response_model=List[AIModelOut])
async def all_models(
    status: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    q = select(AIModel).options(selectinload(AIModel.developer))
    if status:
        q = q.where(AIModel.status == ModelStatus(status))
    q = q.order_by(AIModel.created_at.desc())
    result = await db.execute(q)
    return result.scalars().all()


# ─── Toggle User Active/Inactive ────────────────────────────
@router.patch("/users/{user_id}/toggle-active")
async def toggle_user_active(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(404, "User not found")
    user.is_active = not user.is_active
    db.add(user)
    await db.commit()
    return {"is_active": user.is_active, "message": f"User {'activated' if user.is_active else 'deactivated'}"}


# ─── Delete Model ────────────────────────────────────────────
@router.delete("/models/{model_id}")
async def delete_model(
    model_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    result = await db.execute(select(AIModel).where(AIModel.id == model_id))
    model = result.scalar_one_or_none()
    if not model:
        raise HTTPException(404, "Model not found")
    await db.delete(model)
    await db.commit()
    return {"message": "Model deleted"}


# ─── Purchases / Revenue ─────────────────────────────────────
@router.get("/purchases")
async def list_purchases(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    result = await db.execute(
        select(Purchase)
        .options(selectinload(Purchase.user), selectinload(Purchase.ai_model))
        .where(Purchase.status == PurchaseStatus.completed)
        .order_by(Purchase.created_at.desc())
    )
    purchases = result.scalars().all()
    return [
        {
            "id": str(p.id),
            "amount": p.amount,
            "currency": p.currency,
            "status": p.status.value,
            "license_key": p.license_key,
            "user_id": str(p.user_id),
            "user_name": p.user.username if p.user else "Unknown",
            "user_email": p.user.email if p.user else "",
            "model_id": str(p.model_id),
            "model_name": p.ai_model.name if p.ai_model else "Deleted Model",
            "created_at": p.created_at.isoformat() if p.created_at else None,
        }
        for p in purchases
    ]


# ─── Upload History (admin view — all developers) ────────────
@router.get("/upload-history")
async def admin_upload_history(
    status: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    """View upload history for all developers (admin only)."""
    q = select(UploadHistory).options(selectinload(UploadHistory.developer))
    if status:
        q = q.where(UploadHistory.status == UploadStatus(status))
    q = q.order_by(desc(UploadHistory.created_at))
    result = await db.execute(q)
    records = result.scalars().all()
    return [
        {
            "id": str(r.id),
            "model_name": r.model_name,
            "model_id": str(r.model_id) if r.model_id else None,
            "developer_name": r.developer.username if r.developer else "Unknown",
            "developer_id": str(r.developer_id),
            "status": r.status.value,
            "error_list": r.error_list or [],
            "error_summary": r.error_summary,
            "build_log": r.build_log[:3000] if r.build_log else None,
            "run_log": r.run_log[:3000] if r.run_log else None,
            "created_at": r.created_at.isoformat() if r.created_at else None,
            "resolved_at": r.resolved_at.isoformat() if r.resolved_at else None,
        }
        for r in records
    ]


# ─── Delete User ─────────────────────────────────────────────
@router.delete("/users/{user_id}")
async def delete_user(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    if user_id == admin.id:
        raise HTTPException(400, "Cannot delete yourself")
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(404, "User not found")
    await db.delete(user)
    await db.commit()
    return {"message": "User deleted"}


# ─── Admin: All Reviews ──────────────────────────────────────
@router.get("/reviews")
async def admin_list_reviews(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    result = await db.execute(
        select(Review)
        .options(selectinload(Review.user), selectinload(Review.ai_model))
        .order_by(desc(Review.created_at))
    )
    reviews = result.scalars().all()
    return [
        {
            "id": str(r.id),
            "rating": r.rating,
            "comment": r.comment,
            "user_id": str(r.user_id),
            "user_name": r.user.username if r.user else "Unknown",
            "model_id": str(r.model_id),
            "model_name": r.ai_model.name if r.ai_model else "Deleted Model",
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }
        for r in reviews
    ]


# ─── Admin: Delete Review ────────────────────────────────────
@router.delete("/reviews/{review_id}")
async def admin_delete_review(
    review_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    result = await db.execute(select(Review).where(Review.id == review_id))
    review = result.scalar_one_or_none()
    if not review:
        raise HTTPException(404, "Review not found")
    await db.delete(review)
    await db.commit()
    return {"message": "Review deleted"}


# ─── Admin: All Reports ──────────────────────────────────────
@router.get("/reports")
async def admin_list_reports(
    status: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    q = select(Report).options(
        selectinload(Report.reporter),
        selectinload(Report.reported_user),
        selectinload(Report.ai_model),
    ).order_by(desc(Report.created_at))
    if status:
        q = q.where(Report.status == ReportStatus(status))
    result = await db.execute(q)
    reports = result.scalars().all()
    return [
        {
            "id": str(r.id),
            "reason": r.reason.value,
            "description": r.description,
            "status": r.status.value,
            "admin_note": r.admin_note,
            "reporter_id": str(r.reporter_id),
            "reporter_name": r.reporter.username if r.reporter else "Unknown",
            "model_id": str(r.model_id) if r.model_id else None,
            "model_name": r.ai_model.name if r.ai_model else None,
            "reported_user_id": str(r.reported_user_id) if r.reported_user_id else None,
            "reported_user_name": r.reported_user.username if r.reported_user else None,
            "created_at": r.created_at.isoformat() if r.created_at else None,
            "resolved_at": r.resolved_at.isoformat() if r.resolved_at else None,
        }
        for r in reports
    ]


# ─── Admin: Resolve Report ──────────────────────────────────
@router.patch("/reports/{report_id}")
async def admin_resolve_report(
    report_id: UUID,
    payload: ResolveReportPayload,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    result = await db.execute(select(Report).where(Report.id == report_id))
    report = result.scalar_one_or_none()
    if not report:
        raise HTTPException(404, "Report not found")
    report.status = ReportStatus(payload.status)
    if payload.admin_note is not None:
        report.admin_note = payload.admin_note
    report.resolved_at = datetime.utcnow()
    db.add(report)
    await db.commit()
    return {"message": f"Report {payload.status}"}


# ─── Admin: Broadcast Notification ───────────────────────────
@router.post("/notifications/broadcast")
async def broadcast_notification(
    payload: BroadcastPayload,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    users_result = await db.execute(select(User).where(User.is_active == True))
    users = users_result.scalars().all()
    for u in users:
        db.add(Notification(
            user_id=u.id,
            title=payload.title,
            message=payload.message,
            type=NotificationType.info,
        ))
    await db.commit()
    return {"message": f"Notification sent to {len(users)} users"}
