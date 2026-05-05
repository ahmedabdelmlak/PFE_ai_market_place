import stripe
from uuid import UUID
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, and_
from sqlalchemy.orm import selectinload
from pydantic import BaseModel
from datetime import datetime, timedelta

from config import settings
from database import get_db
from models.payment import Purchase, PurchaseStatus, PurchaseType
from models.ai_model import AIModel, ModelStatus
from models.user import User
from schemas.payment import PurchaseCreate, PurchaseOut
from security import get_current_user

stripe.api_key = settings.STRIPE_SECRET_KEY

router = APIRouter(prefix="/payments", tags=["Payments"])


def get_effective_price(model: AIModel) -> float:
    if model.sale_price and model.sale_price > 0:
        if not model.sale_end or model.sale_end > datetime.utcnow():
            return model.sale_price
    return model.price


def calc_rental_expiry(period: str) -> datetime:
    now = datetime.utcnow()
    if period == "day":
        return now + timedelta(days=1)
    elif period == "week":
        return now + timedelta(weeks=1)
    elif period == "month":
        return now + timedelta(days=30)
    return now


def is_rental_active(purchase: Purchase) -> bool:
    if purchase.purchase_type != PurchaseType.rent:
        return False
    if not purchase.rental_expires_at:
        return False
    if purchase.status != PurchaseStatus.completed:
        return False
    return purchase.rental_expires_at > datetime.utcnow()


class LibraryModelOut(BaseModel):
    id: str
    name: str
    slug: str
    short_description: str
    description: Optional[str] = None
    category: str
    version: str
    price: float
    docker_image_tag: Optional[str] = None
    input_types: list = []
    output_types: list = []
    model_params: list = []
    example_input: Optional[str] = None
    example_output: Optional[str] = None
    free_trial_limit: int
    license_type: str
    average_rating: float
    total_downloads: int
    developer_name: str
    purchased_at: str
    is_free: bool
    purchase_type: str
    rental_expires_at: Optional[str] = None
    rental_active: bool = False

    model_config = {"from_attributes": True}


class CheckoutSessionRequest(BaseModel):
    model_id: UUID
    rental_period: Optional[str] = None  # "day", "week", "month" — if set, it's a rental


class CartCheckoutRequest(BaseModel):
    model_ids: List[UUID]


class CheckoutSessionResponse(BaseModel):
    url: str


class VerifyCheckoutRequest(BaseModel):
    session_id: str


@router.post("/create-checkout-session", response_model=CheckoutSessionResponse)
async def create_checkout_session(
    payload: CheckoutSessionRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a Stripe checkout session for a paid or rental model."""
    result = await db.execute(
        select(AIModel).where(
            AIModel.id == payload.model_id,
            AIModel.status == ModelStatus.approved,
        )
    )
    model: AIModel | None = result.scalar_one_or_none()
    if not model:
        raise HTTPException(404, "Model not found")

    rental_period = payload.rental_period
    is_rental = rental_period and rental_period in ("day", "week", "month")

    if is_rental:
        rental_opts = model.rental_options or []
        match = next((r for r in rental_opts if r.get("period") == rental_period), None)
        if not match:
            raise HTTPException(400, f"Rental period '{rental_period}' not available for this model")
        amount = float(match.get("price", 0))
    else:
        amount = get_effective_price(model)

    if amount <= 0:
        raise HTTPException(400, "Use /payments/purchase for free models")

    # Check if user already has an active rental or purchase for this model
    existing = await db.execute(
        select(Purchase).where(
            Purchase.user_id == current_user.id,
            Purchase.model_id == model.id,
            Purchase.status == PurchaseStatus.completed,
            or_(
                Purchase.purchase_type == PurchaseType.buy,
                and_(
                    Purchase.purchase_type == PurchaseType.rent,
                    Purchase.rental_expires_at > datetime.utcnow(),
                ),
            ),
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(400, "You already have access to this model")

    metadata = {
        "user_id": str(current_user.id),
        "model_id": str(model.id),
    }
    if is_rental:
        metadata["rental_period"] = rental_period

    label = model.name
    if is_rental:
        label = f"{model.name} ({rental_period}ly rental)"

    session = stripe.checkout.Session.create(
        mode="payment",
        line_items=[{
            "price_data": {
                "currency": "usd",
                "product_data": {
                    "name": label,
                    "description": (model.short_description or "")[:255],
                },
                "unit_amount": int(amount * 100),
            },
            "quantity": 1,
        }],
        metadata=metadata,
        success_url=f"{settings.FRONTEND_URL}/purchase-success?session_id={{CHECKOUT_SESSION_ID}}",
        cancel_url=f"{settings.FRONTEND_URL}/marketplace/{model.slug}",
    )

    return CheckoutSessionResponse(url=session.url if session.url else "")


@router.post("/cart-checkout", response_model=CheckoutSessionResponse)
async def cart_checkout(
    payload: CartCheckoutRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a Stripe checkout session for multiple models (buy only in cart)."""
    if not payload.model_ids:
        raise HTTPException(400, "Cart is empty")

    result = await db.execute(
        select(AIModel).where(
            AIModel.id.in_(payload.model_ids),
            AIModel.status == ModelStatus.approved,
        )
    )
    models = result.scalars().all()
    if not models:
        raise HTTPException(404, "No valid models found")

    models_dict = {m.id: m for m in models}
    line_items = []
    valid_ids = []

    for mid in payload.model_ids:
        model = models_dict.get(mid)
        if not model:
            continue
        effective_price = get_effective_price(model)
        if effective_price <= 0:
            continue
        existing = await db.execute(
            select(Purchase).where(
                Purchase.user_id == current_user.id,
                Purchase.model_id == model.id,
                Purchase.status == PurchaseStatus.completed,
                or_(
                    Purchase.purchase_type == PurchaseType.buy,
                    and_(
                        Purchase.purchase_type == PurchaseType.rent,
                        Purchase.rental_expires_at > datetime.utcnow(),
                    ),
                ),
            )
        )
        if existing.scalar_one_or_none():
            continue
        line_items.append({
            "price_data": {
                "currency": "usd",
                "product_data": {
                    "name": model.name,
                    "description": (model.short_description or "")[:255],
                },
                "unit_amount": int(effective_price * 100),
            },
            "quantity": 1,
        })
        valid_ids.append(str(model.id))

    if not line_items:
        raise HTTPException(400, "All items are either free or already owned")

    metadata = {
        "user_id": str(current_user.id),
        "model_ids": ",".join(valid_ids),
    }

    session = stripe.checkout.Session.create(
        mode="payment",
        line_items=line_items,
        metadata=metadata,
        success_url=f"{settings.FRONTEND_URL}/purchase-success?session_id={{CHECKOUT_SESSION_ID}}",
        cancel_url=f"{settings.FRONTEND_URL}/cart",
    )

    return CheckoutSessionResponse(url=session.url if session.url else "")


@router.post("/verify-checkout")
async def verify_checkout(
    payload: VerifyCheckoutRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Verify a completed Stripe checkout session and grant model access (buy or rent)."""
    try:
        session = stripe.checkout.Session.retrieve(payload.session_id)
    except Exception:
        raise HTTPException(400, "Invalid session ID")

    if session.payment_status != "paid":
        raise HTTPException(400, "Payment not completed")

    metadata = session.metadata or {}
    session_user_id = metadata.get("user_id")

    if session_user_id != str(current_user.id):
        raise HTTPException(403, "Session does not belong to current user")

    rental_period = metadata.get("rental_period")
    is_rental = rental_period in ("day", "week", "month")

    model_ids_str = metadata.get("model_ids")
    if model_ids_str:
        mids = [UUID(s.strip()) for s in model_ids_str.split(",") if s.strip()]
    else:
        single_id = metadata.get("model_id")
        if not single_id:
            raise HTTPException(400, "Invalid session metadata")
        mids = [UUID(single_id)]

    result = await db.execute(
        select(AIModel).where(AIModel.id.in_(mids))
    )
    models = {m.id: m for m in result.scalars().all()}

    purchased_count = 0
    model_names = []

    for mid in mids:
        model = models.get(mid)
        if not model:
            continue
        # Check if user already has active access
        existing = await db.execute(
            select(Purchase).where(
                Purchase.user_id == current_user.id,
                Purchase.model_id == model.id,
                Purchase.status == PurchaseStatus.completed,
                or_(
                    Purchase.purchase_type == PurchaseType.buy,
                    and_(
                        Purchase.purchase_type == PurchaseType.rent,
                        Purchase.rental_expires_at > datetime.utcnow(),
                    ),
                ),
            )
        )
        if existing.scalar_one_or_none():
            continue

        if is_rental:
            rental_price_opts = model.rental_options or []
            match = next((r for r in rental_price_opts if r.get("period") == rental_period), None)
            amount = float(match.get("price", 0)) if match else 0
            purchase_type = PurchaseType.rent
            expiry = calc_rental_expiry(rental_period)
        else:
            amount = get_effective_price(model)
            purchase_type = PurchaseType.buy
            expiry = None

        model_names.append(model.name)
        purchase = Purchase(
            user_id=current_user.id,
            model_id=model.id,
            amount=amount,
            currency="USD",
            purchase_type=purchase_type,
            rental_expires_at=expiry,
            transaction_id=payload.session_id,
            status=PurchaseStatus.completed,
        )
        db.add(purchase)
        model.total_downloads += 1
        model.total_revenue += amount
        db.add(model)
        purchased_count += 1

    await db.commit()

    return {
        "purchased": purchased_count,
        "models": model_names,
        "rental": is_rental,
        "rental_period": rental_period if is_rental else None,
        "redirect": "/library",
    }


@router.post("/purchase", status_code=201)
async def purchase_model(
    payload: PurchaseCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Claim a free model directly (no Stripe needed)."""
    result = await db.execute(
        select(AIModel).where(
            AIModel.id == payload.model_id,
            AIModel.status == ModelStatus.approved,
        )
    )
    model: AIModel | None = result.scalar_one_or_none()
    if not model:
        raise HTTPException(404, "Model not found")

    effective_price = get_effective_price(model)
    if effective_price > 0:
        raise HTTPException(400, "Use /payments/create-checkout-session for paid models")

    existing = await db.execute(
        select(Purchase).where(
            Purchase.user_id == current_user.id,
            Purchase.model_id == model.id,
            Purchase.status == PurchaseStatus.completed,
            or_(
                Purchase.purchase_type == PurchaseType.buy,
                and_(
                    Purchase.purchase_type == PurchaseType.rent,
                    Purchase.rental_expires_at > datetime.utcnow(),
                ),
            ),
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(400, "Model already in your library")

    purchase = Purchase(
        user_id=current_user.id,
        model_id=model.id,
        amount=0,
        purchase_type=PurchaseType.buy,
        status=PurchaseStatus.completed,
    )
    db.add(purchase)
    model.total_downloads += 1
    db.add(model)
    await db.commit()

    return {"message": "Model added to your library", "redirect": "/library"}


@router.get("/library", response_model=List[LibraryModelOut])
async def my_library(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get all models the user owns or rents with full details. Expired rentals are cleaned up."""
    result = await db.execute(
        select(Purchase)
        .options(selectinload(Purchase.ai_model).selectinload(AIModel.developer))
        .where(
            Purchase.user_id == current_user.id,
            Purchase.status == PurchaseStatus.completed,
        )
        .order_by(Purchase.created_at.desc())
    )
    purchases = result.scalars().all()

    now = datetime.utcnow()
    expired_rentals = [p for p in purchases if
                       p.purchase_type == PurchaseType.rent and
                       p.rental_expires_at and p.rental_expires_at <= now]
    for ep in expired_rentals:
        ep.status = PurchaseStatus.expired
    if expired_rentals:
        await db.commit()

    out = []
    # Re-fetch after cleanup to get updated statuses
    active_purchases = [p for p in purchases if p.status == PurchaseStatus.completed or p.purchase_type == PurchaseType.rent]
    for p in active_purchases:
        m = p.ai_model
        if not m:
            continue
        if p.status == PurchaseStatus.expired:
            continue
        out.append(LibraryModelOut(
            id=str(m.id),
            name=m.name,
            slug=m.slug,
            short_description=m.short_description,
            description=m.description,
            category=m.category.value if m.category else "other",
            version=m.version or "1.0.0",
            price=m.price,
            docker_image_tag=m.docker_image_tag,
            input_types=m.input_types or [],
            output_types=m.output_types or [],
            model_params=m.model_params or [],
            example_input=m.example_input,
            example_output=m.example_output,
            free_trial_limit=m.free_trial_limit,
            license_type=m.license_type or "Commercial",
            average_rating=m.average_rating or 0.0,
            total_downloads=m.total_downloads or 0,
            developer_name=m.developer.username if m.developer else "Unknown",
            purchased_at=p.created_at.isoformat() if p.created_at else "",
            is_free=m.price == 0,
            purchase_type=str(p.purchase_type) if p.purchase_type else "buy",
            rental_expires_at=p.rental_expires_at.isoformat() if p.rental_expires_at else None,
            rental_active=is_rental_active(p),
        ))
    return out


@router.post("/remove-rental/{model_id}")
async def remove_rental(
    model_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Remove an expired or unwanted rental from the user's library."""
    result = await db.execute(
        select(Purchase).where(
            Purchase.user_id == current_user.id,
            Purchase.model_id == model_id,
            Purchase.status.in_([PurchaseStatus.completed, PurchaseStatus.expired]),
        )
    )
    purchase = result.scalar_one_or_none()
    if not purchase:
        raise HTTPException(404, "No purchase found for this model")
    purchase.status = PurchaseStatus.expired
    await db.commit()
    return {"message": "Removed from library"}


@router.get("/purchased-ids")
async def purchased_ids(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return model IDs the user currently owns or rents (active only)."""
    result = await db.execute(
        select(Purchase).where(
            Purchase.user_id == current_user.id,
            Purchase.status == PurchaseStatus.completed,
        )
    )
    purchases = result.scalars().all()
    now = datetime.utcnow()
    ids = []
    for p in purchases:
        if p.purchase_type == PurchaseType.rent and p.rental_expires_at and p.rental_expires_at <= now:
            continue
        ids.append(str(p.model_id))
    return {"model_ids": ids}


@router.get("/my-purchases", response_model=List[PurchaseOut])
async def my_purchases(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Purchase).where(Purchase.user_id == current_user.id)
    )
    return result.scalars().all()
