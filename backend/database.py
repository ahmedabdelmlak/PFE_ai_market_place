from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from config import settings

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.APP_ENV == "development",
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)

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
        from models import user, ai_model, payment, review, upload_history, notification  # noqa: F401
        await conn.run_sync(Base.metadata.create_all)
        # Add model_params column if it doesn't exist (safe migration)
        await conn.execute(
            __import__("sqlalchemy").text(
                "ALTER TABLE ai_models ADD COLUMN IF NOT EXISTS model_params JSON DEFAULT '[]'"
            )
        )
