import re
import secrets
import logging
import smtplib
from datetime import timedelta, datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from fastapi import APIRouter, Depends, HTTPException, status, Request, Body
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from slowapi import Limiter
from slowapi.util import get_remote_address
from pydantic import BaseModel, EmailStr

from database import get_db
from models.user import User, UserRole
from schemas.user import UserRegister, UserLogin, UserOut, Token
from security import hash_password, verify_password, create_access_token, create_refresh_token, verify_refresh_token, get_current_user
from config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["Authentication"])
limiter = Limiter(key_func=get_remote_address)


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str


class VerifyEmailRequest(BaseModel):
    email: str
    otp: str


class RefreshRequest(BaseModel):
    refresh_token: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut
    refresh_token: str
    expires_in: int  # seconds


def _send_email(to: str, subject: str, html_body: str):
    """Send an email via SMTP. Falls back to logging if SMTP is unavailable."""
    try:
        if not settings.SMTP_HOST or not settings.SMTP_USER:
            logger.info(f"[EMAIL STUB] To={to} | Subject={subject}")
            return

        msg = MIMEMultipart("alternative")
        msg["From"] = settings.EMAILS_FROM
        msg["To"] = to
        msg["Subject"] = subject
        msg.attach(MIMEText(html_body, "html"))

        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASS)
            server.sendmail(settings.EMAILS_FROM, to, msg.as_string())

        logger.info(f"[EMAIL SENT] To={to} | Subject={subject}")
    except Exception as e:
        logger.error(f"[EMAIL FAILED] To={to} | Error={e}")
        if settings.APP_ENV == "development":
            logger.info(f"[EMAIL FALLBACK] Token visible in logs: {html_body[:300]}")


def _verification_email(otp_code: str) -> str:
    return f"""<div style="max-width:480px;margin:0 auto;font-family:Arial,sans-serif;background:#0e0e1a;border-radius:12px;padding:32px;color:#e2e8f0">
<h2 style="color:#a78bfa">Verify your email</h2>
<p>Welcome to <strong>AI Marketplace</strong>. Use the code below to verify your email address.</p>
<div style="background:#1e1e2e;border-radius:8px;padding:20px;text-align:center;margin:16px 0">
<span style="font-size:36px;font-weight:bold;letter-spacing:8px;color:#a78bfa;font-family:monospace">{otp_code}</span>
</div>
<p style="font-size:12px;color:#64748b">This code expires in 10 minutes.</p>
</div>"""


def _reset_email(token: str) -> str:
    link = f"{settings.FRONTEND_URL}/auth/reset-password?token={token}"
    return f"""<div style="max-width:480px;margin:0 auto;font-family:Arial,sans-serif;background:#0e0e1a;border-radius:12px;padding:32px;color:#e2e8f0">
<h2 style="color:#a78bfa">Reset your password</h2>
<p>You requested a password reset for your <strong>AI Marketplace</strong> account. Click the button below to set a new password.</p>
<a href="{link}" style="display:inline-block;background:#7c3aed;color:#fff;padding:12px 28px;border-radius:8px;text-decoration:none;font-weight:bold;margin:16px 0">Reset Password</a>
<p style="font-size:12px;color:#64748b">If you didn't request this, you can safely ignore this email.</p>
<p style="font-size:12px;color:#64748b">Or copy this link: {link}</p>
</div>"""


def make_username(email: str) -> str:
    prefix = re.sub(r"[^a-z0-9]", "", email.split("@")[0].lower())
    suffix = secrets.token_hex(4)
    return f"{prefix}_{suffix}"


@router.post("/register", status_code=201)
@limiter.limit("5/minute")
async def register(request: Request, payload: UserRegister, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(User).where(User.email == payload.email))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")

    username = make_username(payload.email)
    role = UserRole(payload.role) if payload.role else UserRole.user
    otp_code = f"{secrets.randbelow(1000000):06d}"  # 6-digit OTP
    user = User(
        email=payload.email,
        username=username,
        full_name=payload.full_name,
        hashed_password=hash_password(payload.password),
        role=role,
        is_verified=False,
        verification_token=otp_code,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    _send_email(
        to=user.email,
        subject="Verify your AI Marketplace account",
        html_body=_verification_email(otp_code),
    )

    return {"message": "Account created. Check your email for the verification code.", "email": user.email}


@router.post("/login", response_model=TokenResponse)
@limiter.limit("10/minute")
async def login(request: Request, payload: UserLogin, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == payload.email))
    user: User | None = result.scalar_one_or_none()

    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account deactivated")

    access_token = create_access_token({"sub": str(user.id)})

    refresh_token = create_refresh_token()
    user.refresh_token = refresh_token
    user.refresh_token_expires = __import__("datetime").datetime.utcnow() + timedelta(days=7)
    db.add(user)
    await db.commit()

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user=UserOut.model_validate(user),
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_access_token(payload: RefreshRequest, db: AsyncSession = Depends(get_db)):
    """Get a new access token using a valid refresh token (7-day session)."""
    if not payload.refresh_token:
        raise HTTPException(status_code=400, detail="Refresh token required")

    result = await db.execute(
        select(User).where(User.refresh_token == payload.refresh_token)
    )
    user: User | None = result.scalar_one_or_none()

    if not user or not verify_refresh_token(user, payload.refresh_token):
        raise HTTPException(status_code=401, detail="Invalid or expired refresh token. Please sign in again.")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account deactivated")

    new_access_token = create_access_token({"sub": str(user.id)})

    new_refresh_token = create_refresh_token()
    user.refresh_token = new_refresh_token
    user.refresh_token_expires = __import__("datetime").datetime.utcnow() + timedelta(days=7)
    db.add(user)
    await db.commit()

    return TokenResponse(
        access_token=new_access_token,
        refresh_token=new_refresh_token,
        user=UserOut.model_validate(user),
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post("/logout")
async def logout(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Invalidate the current refresh token, ending the session."""
    current_user.refresh_token = None
    current_user.refresh_token_expires = None
    db.add(current_user)
    await db.commit()
    return {"message": "Logged out successfully"}


@router.post("/verify-email", response_model=TokenResponse)
async def verify_email(payload: VerifyEmailRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(User).where(
            User.email == payload.email,
            User.verification_token == payload.otp,
        )
    )
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(400, "Invalid or expired verification code")
    
    user.is_verified = True
    user.verification_token = None
    db.add(user)
    await db.flush()

    # Auto-login: generate tokens and return them
    access_token = create_access_token({"sub": str(user.id)})
    refresh_token = create_refresh_token()
    user.refresh_token = refresh_token
    user.refresh_token_expires = datetime.utcnow() + timedelta(days=7)
    await db.commit()

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user=UserOut.model_validate(user),
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post("/forgot-password")
@limiter.limit("3/minute")
async def forgot_password(request: Request, payload: ForgotPasswordRequest, db: AsyncSession = Depends(get_db)):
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
            html_body=_reset_email(reset_token),
        )
    return {"message": "If an account exists with that email, a reset link has been sent"}


@router.post("/reset-password")
async def reset_password(payload: ResetPasswordRequest, db: AsyncSession = Depends(get_db)):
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
    return {"message": "Password reset successfully. You can now sign in."}
