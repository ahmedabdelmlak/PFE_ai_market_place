from uuid import UUID
from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel

from database import get_db
from models.report import Report, ReportReason, ReportStatus
from models.user import User
from security import get_current_user, get_current_admin

router = APIRouter(prefix="/reports", tags=["Reports"])


# ─── Schemas ─────────────────────────────────────────────────
class ReportCreate(BaseModel):
    reason: ReportReason
    description: Optional[str] = None
    model_id: Optional[UUID] = None
    reported_user_id: Optional[UUID] = None


class ReportOut(BaseModel):
    id: UUID
    reason: ReportReason
    description: Optional[str] = None
    status: ReportStatus
    admin_note: Optional[str] = None
    reporter_id: UUID
    model_id: Optional[UUID] = None
    reported_user_id: Optional[UUID] = None
    created_at: datetime
    resolved_at: Optional[datetime] = None
    model_config = {"from_attributes": True}


class ReportResolve(BaseModel):
    status: ReportStatus
    admin_note: Optional[str] = None


# ─── User Endpoints ─────────────────────────────────────────
@router.post("", response_model=ReportOut, status_code=201)
async def create_report(
    payload: ReportCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Flag a model or user for review."""
    if not payload.model_id and not payload.reported_user_id:
        raise HTTPException(400, "Must report a model or a user")

    report = Report(
        reason=payload.reason,
        description=payload.description,
        reporter_id=current_user.id,
        model_id=payload.model_id,
        reported_user_id=payload.reported_user_id,
    )
    db.add(report)
    await db.commit()
    await db.refresh(report)
    return report


@router.get("/my", response_model=List[ReportOut])
async def my_reports(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Report).where(Report.reporter_id == current_user.id).order_by(Report.created_at.desc())
    )
    return result.scalars().all()


# ─── Admin Endpoints ────────────────────────────────────────
@router.get("", response_model=List[ReportOut])
async def list_reports(
    status: Optional[ReportStatus] = Query(None),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    """Admin: list all reports, optionally filtered by status."""
    q = select(Report).order_by(Report.created_at.desc())
    if status:
        q = q.where(Report.status == status)
    result = await db.execute(q)
    return result.scalars().all()


@router.patch("/{report_id}", response_model=ReportOut)
async def resolve_report(
    report_id: UUID,
    payload: ReportResolve,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    """Admin: update report status."""
    result = await db.execute(select(Report).where(Report.id == report_id))
    report = result.scalar_one_or_none()
    if not report:
        raise HTTPException(404, "Report not found")
    report.status = payload.status
    report.admin_note = payload.admin_note
    if payload.status in (ReportStatus.resolved, ReportStatus.dismissed):
        from datetime import datetime
        report.resolved_at = datetime.utcnow()
    db.add(report)
    await db.commit()
    await db.refresh(report)
    return report
