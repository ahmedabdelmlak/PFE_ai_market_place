import re
import secrets
import logging
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from slowapi import Limiter
from slowapi.util import get_remote_address
from pydantic import BaseModel, EmailStr

from database import get_db
from models.user import User, UserRole
from schemas.user import UserRegister, UserLogin, UserOut, Token
from security import hash_password, verify_password, create_access_token
from config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["Authentication"])
limiter = Limiter(key_func=get_remote_address)


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str


class VerifyEmailRequest(BaseModel):
    token: str


def _send_email(to: str, subject: str, body: str):
    """Stub: log email instead of sending. Replace with SMTP in production."""
    logger.info(f"[EMAIL STUB] To={to} | Subject={subject} | Body={body}")
    if settings.SMTP_HOST:
        # Real SMTP can be wired here
        pass


def slugify_username(username: str) -> str:
    return re.sub(r"[^a-z0-9_]", "", username.lower())


@router.post("/register", response_model=UserOut, status_code=201)
@limiter.limit("5/minute")
async def register(request: Request, payload: UserRegister, db: AsyncSession = Depends(get_db)):
    # Check existing
    existing = await db.execute(
        select(User).where((User.email == payload.email) | (User.username == payload.username))
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email or username already registered")

    role = UserRole(payload.role) if payload.role else UserRole.user
    verification_token = secrets.token_urlsafe(32)
    user = User(
        email=payload.email,
        username=payload.username,
        full_name=payload.full_name,
        hashed_password=hash_password(payload.password),
        role=role,
        is_verified=False,
        verification_token=verification_token,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    # Send verification email (stub)
    _send_email(
        to=user.email,
        subject="Verify your AI Marketplace account",
        body=f"Your verification token: {verification_token}",
    )

    return user


@router.post("/login", response_model=Token)
@limiter.limit("10/minute")
async def login(request: Request, payload: UserLogin, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == payload.email))
    user: User | None = result.scalar_one_or_none()

    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account deactivated")

    token = create_access_token({"sub": str(user.id)})
    return Token(access_token=token, user=UserOut.model_validate(user))


@router.post("/logout")
async def logout():
    return {"message": "Logged out successfully"}


@router.post("/verify-email")
async def verify_email(payload: VerifyEmailRequest, db: AsyncSession = Depends(get_db)):
    """Verify a user's email using the verification token."""
    result = await db.execute(
        select(User).where(User.verification_token == payload.token)
    )
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(400, "Invalid or expired verification token")
    user.is_verified = True
    user.verification_token = None
    db.add(user)
    await db.commit()
    return {"message": "Email verified successfully"}


@router.post("/forgot-password")
@limiter.limit("3/minute")
async def forgot_password(request: Request, payload: ForgotPasswordRequest, db: AsyncSession = Depends(get_db)):
    """Send a password reset email (stub)."""
    result = await db.execute(select(User).where(User.email == payload.email))
    user = result.scalar_one_or_none()
    if user:
        reset_token = secrets.token_urlsafe(32)
        user.reset_token = reset_token
        db.add(user)
        await db.commit()
        _send_email(
            to=user.email,
            subject="Reset your AI Marketplace password",
            body=f"Your password reset token: {reset_token}",
        )
    # Always return success to avoid email enumeration
    return {"message": "If an account exists, a reset link has been sent"}


@router.post("/reset-password")
async def reset_password(payload: ResetPasswordRequest, db: AsyncSession = Depends(get_db)):
    """Reset password using the reset token."""
    result = await db.execute(
        select(User).where(User.reset_token == payload.token)
    )
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(400, "Invalid or expired reset token")
    user.hashed_password = hash_password(payload.new_password)
    user.reset_token = None
    db.add(user)
    await db.commit()
    return {"message": "Password reset successfully"}
