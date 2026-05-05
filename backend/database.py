from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from config import settings

_is_sqlite = settings.DATABASE_URL.startswith("sqlite")

engine_kwargs = dict(
    echo=settings.APP_ENV == "development",
)
if not _is_sqlite:
    engine_kwargs.update(pool_pre_ping=True, pool_size=10, max_overflow=20)

engine = create_async_engine(settings.DATABASE_URL, **engine_kwargs)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

# Standalone session factory for background tasks (no FastAPI dependency injection)
async_session = AsyncSessionLocal


class Base(DeclarativeBase):
    pass


async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def create_tables():
    async with engine.begin() as conn:
        from models import user, ai_model, payment, review, upload_history, notification, sandbox_usage, wishlist, withdraw  # noqa: F401
        await conn.run_sync(Base.metadata.create_all)
        # Add model_params column if it doesn't exist (safe migration)
        await conn.execute(
            __import__("sqlalchemy").text(
                "ALTER TABLE ai_models ADD COLUMN IF NOT EXISTS model_params JSON DEFAULT '[]'"
            )
        )
        await conn.execute(
            __import__("sqlalchemy").text(
                "ALTER TABLE ai_models ADD COLUMN IF NOT EXISTS sale_price FLOAT"
            )
        )
        await conn.execute(
            __import__("sqlalchemy").text(
                "ALTER TABLE ai_models ADD COLUMN IF NOT EXISTS sale_end TIMESTAMP"
            )
        )
        await conn.execute(
            __import__("sqlalchemy").text(
                "ALTER TABLE ai_models ADD COLUMN IF NOT EXISTS rental_options JSON DEFAULT '[]'"
            )
        )
        await conn.execute(
            __import__("sqlalchemy").text(
                "ALTER TABLE purchases ADD COLUMN IF NOT EXISTS purchase_type VARCHAR(10) DEFAULT 'buy'"
            )
        )
        await conn.execute(
            __import__("sqlalchemy").text(
                "ALTER TABLE purchases ADD COLUMN IF NOT EXISTS rental_expires_at TIMESTAMP"
            )
        )
        await conn.execute(
            __import__("sqlalchemy").text(
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS refresh_token VARCHAR(255)"
            )
        )
        await conn.execute(
            __import__("sqlalchemy").text(
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS refresh_token_expires TIMESTAMP"
            )
        )
        await conn.execute(
            __import__("sqlalchemy").text(
                "ALTER TABLE reviews ADD COLUMN IF NOT EXISTS is_anonymous BOOLEAN DEFAULT FALSE"
            )
        )
        await conn.execute(
            __import__("sqlalchemy").text(
                "ALTER TABLE ai_models ADD COLUMN IF NOT EXISTS csv_template_path VARCHAR(500)"
            )
        )
