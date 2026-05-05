import os

os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///./test.db"
os.environ["SECRET_KEY"] = "test-secret-key-for-testing-only"
os.environ["REDIS_URL"] = "redis://localhost:6379/0"
os.environ["STRIPE_SECRET_KEY"] = "sk_test_fake"

import asyncio
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from database import Base, get_db
from main import app
from models.user import User, UserRole
from security import hash_password, create_access_token

engine = create_async_engine(
    os.environ["DATABASE_URL"],
    echo=False,
    connect_args={"check_same_thread": False},
)
TestSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def override_get_db():
    async with TestSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


app.dependency_overrides[get_db] = override_get_db


@pytest_asyncio.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(autouse=True)
async def setup_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
        await conn.execute(__import__("sqlalchemy").text("PRAGMA journal_mode=WAL"))
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest_asyncio.fixture
async def db_session():
    async with TestSessionLocal() as session:
        yield session


def _make_token(user_id: str) -> str:
    return create_access_token({"sub": user_id})


async def _create_user(db: AsyncSession, email: str, username: str, password: str, role: UserRole = UserRole.user):
    user = User(
        email=email,
        username=username,
        full_name="Test User",
        hashed_password=hash_password(password),
        role=role,
        is_verified=True,
        is_active=True,
    )
    db.add(user)
    await db.flush()
    return user


@pytest_asyncio.fixture
async def admin_user(client, db_session: AsyncSession):
    user = await _create_user(db_session, "admin@test.com", "admin_test", "Admin@123", UserRole.admin)
    await db_session.commit()
    token = _make_token(str(user.id))
    return {"token": token, "email": "admin@test.com", "password": "Admin@123"}


@pytest_asyncio.fixture
async def developer_user(client, db_session: AsyncSession):
    user = await _create_user(db_session, "dev@test.com", "dev_test", "Dev@12345", UserRole.developer)
    await db_session.commit()
    token = _make_token(str(user.id))
    return {"token": token, "email": "dev@test.com", "password": "Dev@12345"}


@pytest_asyncio.fixture
async def regular_user(client, db_session: AsyncSession):
    user = await _create_user(db_session, "user@test.com", "user_test", "User@1234", UserRole.user)
    await db_session.commit()
    token = _make_token(str(user.id))
    return {"token": token, "email": "user@test.com", "password": "User@1234"}
