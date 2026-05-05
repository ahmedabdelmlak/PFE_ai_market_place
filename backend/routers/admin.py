import json
from uuid import UUID
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query, Body, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc, and_
from sqlalchemy.orm import selectinload
from pydantic import BaseModel

from database import get_db
from models.ai_model import AIModel, ModelStatus
from models.user import User, UserRole
from models.payment import Purchase, PurchaseStatus, PurchaseType
from models.upload_history import UploadHistory, UploadStatus
from models.notification import Notification, NotificationType
from models.review import Review
from models.report import Report, ReportStatus
from models.withdraw import Withdraw, WithdrawStatus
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


class RejectModelPayload(BaseModel):
    reason: str = ""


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


RentalOption = Dict[str, Any]


@router.get("/analytics")
async def deep_analytics(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    """Deep analytics: revenue chart, top sellers, category breakdown, etc."""
    now = datetime.utcnow()
    week_ago = now - timedelta(days=7)
    month_ago = now - timedelta(days=30)
    last_month_start = now.replace(day=1) - timedelta(days=1)
    last_month_start = last_month_start.replace(day=1)

    # ── Revenue last 30 days (daily) ──────────────────────────
    revenue_rows = (await db.execute(
        select(
            func.date(Purchase.created_at).label("day"),
            func.sum(Purchase.amount).label("total"),
            func.count().label("count"),
        )
        .where(Purchase.status == PurchaseStatus.completed, Purchase.created_at >= month_ago)
        .group_by(func.date(Purchase.created_at))
        .order_by("day")
    )).all()
    revenue_chart = [
        {"date": str(r.day), "revenue": round(float(r.total or 0), 2), "txns": r.count}
        for r in revenue_rows
    ]

    # ── Purchases vs Rentals ──────────────────────────────────
    buys = (await db.execute(
        select(func.count()).where(Purchase.status == PurchaseStatus.completed, Purchase.purchase_type == PurchaseType.buy)
    )).scalar() or 0
    rents = (await db.execute(
        select(func.count()).where(Purchase.status == PurchaseStatus.completed, Purchase.purchase_type == PurchaseType.rent)
    )).scalar() or 0

    # ── Top selling models ────────────────────────────────────
    top_rows = (await db.execute(
        select(AIModel.name, func.count().label("sold"), func.sum(Purchase.amount).label("revenue"))
        .join(Purchase, Purchase.model_id == AIModel.id)
        .where(Purchase.status == PurchaseStatus.completed)
        .group_by(AIModel.id, AIModel.name)
        .order_by(func.count().desc())
        .limit(8)
    )).all()
    top_models = [
        {"name": r.name, "sales": r.sold, "revenue": round(float(r.revenue or 0), 2)}
        for r in top_rows
    ]

    # ── Top developers ────────────────────────────────────────
    dev_rows = (await db.execute(
        select(User.username, User.full_name, func.count().label("sold"), func.sum(Purchase.amount).label("revenue"))
        .join(AIModel, AIModel.developer_id == User.id)
        .join(Purchase, Purchase.model_id == AIModel.id)
        .where(Purchase.status == PurchaseStatus.completed)
        .group_by(User.id, User.username, User.full_name)
        .order_by(func.sum(Purchase.amount).desc())
        .limit(5)
    )).all()
    top_devs = [
        {"username": r.username, "name": r.full_name, "sales": r.sold, "revenue": round(float(r.revenue or 0), 2)}
        for r in dev_rows
    ]

    # ── Category breakdown ────────────────────────────────────
    cat_rows = (await db.execute(
        select(AIModel.category, func.count().label("cnt"))
        .join(Purchase, Purchase.model_id == AIModel.id)
        .where(Purchase.status == PurchaseStatus.completed)
        .group_by(AIModel.category)
        .order_by(func.count().desc())
    )).all()
    categories = [
        {"category": r.category.value if r.category else "other", "count": r.cnt}
        for r in cat_rows
    ]

    # ── New users this week ───────────────────────────────────
    new_users_week = (await db.execute(
        select(func.count()).where(User.created_at >= week_ago)
    )).scalar() or 0
    new_users_month = (await db.execute(
        select(func.count()).where(User.created_at >= month_ago)
    )).scalar() or 0

    # ── Revenue this month vs last month ──────────────────────
    rev_this = (await db.execute(
        select(func.sum(Purchase.amount)).where(
            Purchase.status == PurchaseStatus.completed,
            Purchase.created_at >= month_ago,
        )
    )).scalar() or 0
    rev_last = (await db.execute(
        select(func.sum(Purchase.amount)).where(
            Purchase.status == PurchaseStatus.completed,
            Purchase.created_at >= last_month_start,
            Purchase.created_at < month_ago,
        )
    )).scalar() or 0

    # ── Active rentals now ────────────────────────────────────
    active_rentals = (await db.execute(
        select(func.count()).where(
            Purchase.status == PurchaseStatus.completed,
            Purchase.purchase_type == PurchaseType.rent,
            Purchase.rental_expires_at > now,
        )
    )).scalar() or 0

    # ── Average transaction ───────────────────────────────────
    avg_result = (await db.execute(
        select(func.avg(Purchase.amount)).where(Purchase.status == PurchaseStatus.completed)
    ))
    avg_txn = round(float(avg_result.scalar() or 0), 2)

    # ── Total developers ──────────────────────────────────────
    total_devs = (await db.execute(
        select(func.count()).where(User.role == UserRole.developer)
    )).scalar() or 0

    return {
        "revenue_chart": revenue_chart,
        "buys": buys,
        "rents": rents,
        "active_rentals": active_rentals,
        "top_models": top_models,
        "top_developers": top_devs,
        "categories": categories,
        "new_users_week": new_users_week,
        "new_users_month": new_users_month,
        "revenue_30d": round(float(rev_this), 2),
        "revenue_last_30d": round(float(rev_last), 2),
        "avg_transaction": avg_txn,
        "total_developers": total_devs,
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
    payload: RejectModelPayload,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    result = await db.execute(select(AIModel).where(AIModel.id == model_id))
    model = result.scalar_one_or_none()
    if not model:
        raise HTTPException(404, "Model not found")
    model.status = ModelStatus.rejected
    model.rejection_reason = payload.reason.strip() or None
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

    # Notify developer with rejection reason
    reason_text = f"\n\nReason: {payload.reason.strip()}" if payload.reason.strip() else ""
    notif = Notification(
        user_id=model.developer_id,
        title="Model rejected",
        message=f"Your model '{model.name}' has been rejected by an admin.{reason_text}\n\nYou may revise and resubmit.",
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
    prompt: Optional[str] = Form(""),
    params: Optional[str] = Form("{}"),
    file: Optional[UploadFile] = File(None),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    """Admin can test any model (including pending) before approving or rejecting."""
    params_dict = json.loads(params) if params else {}
    
    result = await db.execute(select(AIModel).where(AIModel.id == model_id))
    model = result.scalar_one_or_none()
    if not model:
        raise HTTPException(404, "Model not found")
    if not model.docker_image_tag:
        raise HTTPException(400, "This model does not have a Docker image available for testing.")

    file_bytes = None
    file_name = None
    if file:
        file_bytes = await file.read()
        file_name = file.filename
        if not prompt:
            prompt = f"/sandbox/{file_name}"

    prompt_str = prompt or ""

    sandbox_result = await docker_run_sandbox(
        docker_image_tag=model.docker_image_tag,
        user_input=prompt_str,
        params=params_dict,
        input_file_bytes=file_bytes,
        input_file_name=file_name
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
            "stdout": sandbox_result.stdout,
        }

    return {
        "model": model.name,
        "input": prompt,
        "params_used": params_dict,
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
            "is_anonymous": r.is_anonymous,
            "user_id": str(r.user_id),
            "user_name": "Anonymous" if r.is_anonymous else (r.user.username if r.user else "Unknown"),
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


# ─── Withdrawals & Earnings ──────────────────────────────────

class WithdrawAction(BaseModel):
    notes: Optional[str] = None


@router.get("/withdrawals")
async def list_withdrawals(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    """List all withdrawal requests."""
    result = await db.execute(
        select(Withdraw)
        .options(selectinload(Withdraw.developer))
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
            "developer_name": w.developer.full_name or w.developer.username if w.developer else "Unknown",
            "developer_id": str(w.developer_id),
            "created_at": w.created_at.isoformat() if w.created_at else None,
            "resolved_at": w.resolved_at.isoformat() if w.resolved_at else None,
        }
        for w in withdrawals
    ]


@router.get("/withdrawals/pending")
async def list_pending_withdrawals(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    """List pending withdrawal requests."""
    result = await db.execute(
        select(Withdraw)
        .options(selectinload(Withdraw.developer))
        .where(Withdraw.status == WithdrawStatus.pending)
        .order_by(Withdraw.created_at.desc())
    )
    withdrawals = result.scalars().all()
    return [
        {
            "id": str(w.id),
            "amount": w.amount,
            "fee": w.fee,
            "net_amount": w.net_amount,
            "developer_name": w.developer.full_name or w.developer.username if w.developer else "Unknown",
            "created_at": w.created_at.isoformat() if w.created_at else None,
        }
        for w in withdrawals
    ]


@router.patch("/withdrawals/{withdraw_id}/complete")
async def complete_withdrawal(
    withdraw_id: UUID,
    payload: WithdrawAction = WithdrawAction(),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    """Mark a withdrawal as completed."""
    result = await db.execute(select(Withdraw).where(Withdraw.id == withdraw_id))
    w: Withdraw | None = result.scalar_one_or_none()
    if not w:
        raise HTTPException(404, "Withdrawal not found")
    w.status = WithdrawStatus.completed
    w.resolved_at = datetime.utcnow()
    if payload.notes:
        w.notes = payload.notes
    await db.commit()
    return {"message": "Withdrawal completed", "id": str(w.id)}


@router.patch("/withdrawals/{withdraw_id}/reject")
async def reject_withdrawal(
    withdraw_id: UUID,
    payload: WithdrawAction = WithdrawAction(),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    """Reject a withdrawal request."""
    result = await db.execute(select(Withdraw).where(Withdraw.id == withdraw_id))
    w: Withdraw | None = result.scalar_one_or_none()
    if not w:
        raise HTTPException(404, "Withdrawal not found")
    w.status = WithdrawStatus.rejected
    w.resolved_at = datetime.utcnow()
    if payload.notes:
        w.notes = payload.notes
    await db.commit()
    return {"message": "Withdrawal rejected", "id": str(w.id)}


@router.get("/earnings")
async def get_earnings(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    """Get platform earnings breakdown: total revenue, dev earnings, market earnings."""
    # Total revenue from purchases
    revenue_result = await db.execute(
        select(func.coalesce(func.sum(Purchase.amount), 0))
        .where(Purchase.status == PurchaseStatus.completed)
    )
    total_revenue = revenue_result.scalar() or 0

    # Total withdrawn (approved withdrawals - money paid to devs)
    withdrawn_result = await db.execute(
        select(func.coalesce(func.sum(Withdraw.net_amount), 0))
        .where(Withdraw.status == WithdrawStatus.completed)
    )
    total_withdrawn = withdrawn_result.scalar() or 0

    # Market earnings = fees collected
    fees_result = await db.execute(
        select(func.coalesce(func.sum(Withdraw.fee), 0))
        .where(Withdraw.status == WithdrawStatus.completed)
    )
    total_fees = fees_result.scalar() or 0

    # Pending withdrawals
    pending_result = await db.execute(
        select(func.coalesce(func.sum(Withdraw.net_amount), 0))
        .where(Withdraw.status == WithdrawStatus.pending)
    )
    pending_withdrawals = pending_result.scalar() or 0

    # Dev balance still in platform (revenue not yet withdrawn)
    dev_balance = total_revenue - total_withdrawn - total_fees

    return {
        "total_revenue": round(total_revenue, 3),
        "total_withdrawn": round(total_withdrawn, 3),
        "total_fees": round(total_fees, 3),
        "dev_balance": round(dev_balance, 3),
        "pending_withdrawals": round(pending_withdrawals, 3),
    }


# ─── Queue & Resource Management ──────────────────────────

from services.resource_manager import resource_manager


@router.get("/queue/status")
async def admin_queue_status(
    _: User = Depends(get_current_admin),
):
    """Get current queue and running model status."""
    return resource_manager.get_queue_status()


@router.post("/queue/kill-all")
async def admin_kill_all_models(
    _: User = Depends(get_current_admin),
):
    """Kill all running Docker containers and clear the queue."""
    import asyncio as _asyncio
    container_ids = resource_manager.kill_all()
    killed = []
    for cid in container_ids:
        try:
            proc = await _asyncio.create_subprocess_shell(
                f"docker rm -f {cid} 2>/dev/null",
                stdout=_asyncio.subprocess.PIPE,
                stderr=_asyncio.subprocess.PIPE,
            )
            await _asyncio.wait_for(proc.communicate(), timeout=10)
            killed.append(cid)
            resource_manager.mark_completed(cid)
        except Exception:
            pass
    resource_manager.clear_queue()
    return {"message": f"Killed {len(killed)} containers and cleared queue", "killed": killed}


@router.post("/queue/clear")
async def admin_clear_queue(
    _: User = Depends(get_current_admin),
):
    """Clear the waiting queue without stopping running models."""
    count = resource_manager.queue_size
    resource_manager.clear_queue()
    return {"message": f"Cleared {count} items from queue", "cleared": count}


@router.post("/queue/test-inject-timeout")
async def admin_test_inject_timeout(
    _: User = Depends(get_current_admin),
):
    """TEST ONLY: Inject 3 queue items with timestamps set to 105s ago for timeout testing."""
    import uuid as _uuid, time as _time
    now = _time.time()
    items = []
    for i in range(3):
        item = resource_manager.enqueue(
            model_name=f"TimeoutTestModel_{i}",
            user_id=_uuid.UUID("09ac5060-7cdc-4d82-b6fd-2e3fdad26663"),
            model_id=_uuid.UUID("09ac5060-7cdc-4d82-b6fd-2e3fdad26663"),
        )
        item.created_at = now - 105
        items.append({"id": item.id, "aged": item.is_timed_out(), "time_in_queue": item.time_in_queue()})
    return {"injected": len(items), "items": items, "note": "Wait 7s then check /admin/queue/status for timeout"}
