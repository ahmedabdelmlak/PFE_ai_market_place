import pytest

pytestmark = pytest.mark.asyncio


class TestAuthRegister:
    async def test_register_success(self, client):
        res = await client.post("/auth/register", json={
            "email": "new@test.com", "password": "Test@1234",
        })
        assert res.status_code == 201
        data = res.json()
        assert data["email"] == "new@test.com"
        assert data["is_verified"] is False
        assert "id" in data

    async def test_register_duplicate_email(self, client, regular_user):
        res = await client.post("/auth/register", json={
            "email": "user@test.com", "password": "Test@1234",
        })
        assert res.status_code == 400
        assert "already registered" in res.json()["detail"].lower()

    async def test_register_weak_password(self, client):
        res = await client.post("/auth/register", json={
            "email": "weak@test.com", "password": "short",
        })
        assert res.status_code == 422

    async def test_register_missing_email(self, client):
        res = await client.post("/auth/register", json={"password": "Test@1234"})
        assert res.status_code == 422


class TestAuthLogin:
    async def test_login_success(self, client, regular_user):
        res = await client.post("/auth/login", json={
            "email": "user@test.com", "password": "User@1234",
        })
        assert res.status_code == 200
        data = res.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
        assert data["user"]["email"] == "user@test.com"

    async def test_login_wrong_password(self, client, regular_user):
        res = await client.post("/auth/login", json={
            "email": "user@test.com", "password": "WrongPass@1",
        })
        assert res.status_code == 401

    async def test_login_wrong_email(self, client):
        res = await client.post("/auth/login", json={
            "email": "nobody@test.com", "password": "Test@1234",
        })
        assert res.status_code == 401


class TestAuthVerifyEmail:
    async def test_verify_email(self, client, db_session):
        from models.user import User
        from security import hash_password
        import secrets
        token = secrets.token_urlsafe(32)
        user = User(email="verify@test.com", username="verify_abc", full_name="T",
                     hashed_password=hash_password("Test@1234"), is_verified=False,
                     verification_token=token)
        db_session.add(user)
        await db_session.flush()
        await db_session.commit()
        res = await client.post("/auth/verify-email", json={"token": token})
        assert res.status_code == 200
        assert "verified" in res.json()["message"].lower()

    async def test_verify_invalid_token(self, client):
        res = await client.post("/auth/verify-email", json={"token": "bad-token"})
        assert res.status_code == 400
