import pytest
from httpx import AsyncClient
from uuid import uuid4
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from models.ai_model import AIModel, ModelCategory, ModelStatus
from models.user import User as UserModel

pytestmark = pytest.mark.asyncio


async def _create_model(db: AsyncSession, dev_id, name="Test Model"):
    model = AIModel(
        name=name, slug=f"tm-{uuid4().hex[:6]}",
        short_description="Test", category=ModelCategory.nlp,
        price=9.99, developer_id=dev_id, status=ModelStatus.approved,
        docker_image_tag="test:latest",
    )
    db.add(model)
    await db.flush()
    return model


class TestWishlist:
    async def test_wishlist_requires_auth(self, client: AsyncClient):
        res = await client.get("/wishlist")
        assert res.status_code == 401

    async def test_wishlist_empty(self, client: AsyncClient, regular_user):
        res = await client.get(
            "/wishlist",
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert res.status_code == 200
        assert res.json() == []

    async def test_toggle_wishlist_add_remove(
        self, client: AsyncClient, regular_user, developer_user, db_session: AsyncSession,
    ):
        dev = (await db_session.execute(select(UserModel).where(UserModel.email == "dev@test.com"))).scalar_one()
        model = await _create_model(db_session, dev.id, "WishModel")
        await db_session.commit()

        # Add
        res = await client.post(
            f"/wishlist/toggle/{model.id}",
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert res.status_code == 200
        assert res.json()["added"] is True

        # Check
        chk = await client.get(
            f"/wishlist/is-wishlisted/{model.id}",
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert chk.json()["wishlisted"] is True

        # Get list
        lst = await client.get(
            "/wishlist",
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert len(lst.json()) == 1

        # Remove
        res2 = await client.post(
            f"/wishlist/toggle/{model.id}",
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert res2.json()["added"] is False

        # Verify removed
        lst2 = await client.get(
            "/wishlist",
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert lst2.json() == []

    async def test_toggle_wishlist_model_not_found(self, client: AsyncClient, regular_user):
        res = await client.post(
            f"/wishlist/toggle/{uuid4()}",
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert res.status_code == 404


class TestUsers:
    async def test_get_me(self, client: AsyncClient, regular_user):
        res = await client.get(
            "/users/me",
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert res.status_code == 200
        assert res.json()["email"] == "user@test.com"

    async def test_get_me_unauthorized(self, client: AsyncClient):
        res = await client.get("/users/me")
        assert res.status_code == 401

    async def test_update_me(self, client: AsyncClient, regular_user):
        res = await client.patch(
            "/users/me",
            json={"full_name": "Updated Name", "bio": "New bio"},
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert res.status_code == 200
        data = res.json()
        assert data["full_name"] == "Updated Name"
        assert data["bio"] == "New bio"

    async def test_change_password_wrong_current(self, client: AsyncClient, regular_user):
        res = await client.post(
            "/users/change-password",
            json={"current_password": "wrong", "new_password": "NewPass@123"},
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert res.status_code == 400

    async def test_change_password_success(self, client: AsyncClient, regular_user):
        res = await client.post(
            "/users/change-password",
            json={"current_password": "User@1234", "new_password": "NewPass@123"},
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert res.status_code == 200

        # Login with new password
        res2 = await client.post("/auth/login", json={
            "email": "user@test.com", "password": "NewPass@123",
        })
        assert res2.status_code == 200

    async def test_become_developer(self, client: AsyncClient, regular_user):
        res = await client.patch(
            "/users/me/become-developer",
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert res.status_code == 200
        assert res.json()["role"] == "developer"

    async def test_become_developer_already(self, client: AsyncClient, developer_user):
        res = await client.patch(
            "/users/me/become-developer",
            headers={"Authorization": f"Bearer {developer_user['token']}"}
        )
        assert res.status_code == 400
