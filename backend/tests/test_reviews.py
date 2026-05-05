import pytest
from httpx import AsyncClient
from uuid import uuid4
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from models.ai_model import AIModel, ModelCategory, ModelStatus
from models.payment import Purchase, PurchaseStatus, PurchaseType
from models.user import User as UserModel

pytestmark = pytest.mark.asyncio


async def _create_model(db: AsyncSession, dev_id, name="Test Model"):
    model = AIModel(
        name=name, slug=f"test-model-{uuid4().hex[:6]}",
        short_description="A test model",
        category=ModelCategory.nlp, price=9.99,
        developer_id=dev_id, status=ModelStatus.approved,
        docker_image_tag="test-image:latest",
    )
    db.add(model)
    await db.flush()
    return model


async def _create_purchase(db: AsyncSession, user_id, model_id, ptype=PurchaseType.buy):
    p = Purchase(
        user_id=user_id, model_id=model_id, amount=9.99,
        purchase_type=ptype, status=PurchaseStatus.completed,
    )
    db.add(p)
    await db.flush()
    return p


class TestReviews:
    async def test_list_reviews_empty(self, client: AsyncClient):
        res = await client.get(f"/reviews/{uuid4()}")
        assert res.status_code == 200
        assert res.json() == []

    async def test_create_review_requires_auth(self, client: AsyncClient):
        res = await client.post(f"/reviews/{uuid4()}", json={"rating": 5})
        assert res.status_code == 401

    async def test_create_review_model_not_found(self, client: AsyncClient, regular_user):
        res = await client.post(
            f"/reviews/{uuid4()}",
            json={"rating": 5, "comment": "Great!"},
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert res.status_code == 404

    async def test_delete_review_not_found(self, client: AsyncClient, regular_user):
        res = await client.delete(
            f"/reviews/{uuid4()}",
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert res.status_code == 404

    async def test_full_review_flow(
        self, client: AsyncClient, regular_user, developer_user, db_session: AsyncSession,
    ):
        dev = (await db_session.execute(select(UserModel).where(UserModel.email == "dev@test.com"))).scalar_one()
        user = (await db_session.execute(select(UserModel).where(UserModel.email == "user@test.com"))).scalar_one()
        model = await _create_model(db_session, dev.id, "ReviewTest")
        await db_session.commit()
        purchase = await _create_purchase(db_session, user.id, model.id)
        await db_session.commit()

        # Create full review
        res = await client.post(
            f"/reviews/{model.id}",
            json={"rating": 5, "comment": "Amazing model!", "is_anonymous": False},
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert res.status_code == 201
        data = res.json()
        assert data["rating"] == 5
        assert data["comment"] == "Amazing model!"
        assert data["is_anonymous"] is False
        assert data["username"] == "user_test"
        review_id = data["id"]

        # List reviews
        res2 = await client.get(f"/reviews/{model.id}")
        assert res2.status_code == 200
        items = res2.json()
        assert len(items) == 1

        # Delete own review
        del_res = await client.delete(
            f"/reviews/{review_id}",
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert del_res.status_code == 200

        # Verify empty again
        res3 = await client.get(f"/reviews/{model.id}")
        assert res3.json() == []

    async def test_anonymous_review_flow(
        self, client: AsyncClient, regular_user, developer_user, db_session: AsyncSession,
    ):
        dev = (await db_session.execute(select(UserModel).where(UserModel.email == "dev@test.com"))).scalar_one()
        user = (await db_session.execute(select(UserModel).where(UserModel.email == "user@test.com"))).scalar_one()
        model = await _create_model(db_session, dev.id, "AnonModel")
        await db_session.commit()
        await _create_purchase(db_session, user.id, model.id)
        await db_session.commit()

        res = await client.post(
            f"/reviews/{model.id}",
            json={"rating": 3, "comment": "Decent", "is_anonymous": True},
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert res.status_code == 201
        data = res.json()
        assert data["is_anonymous"] is True
        assert data["username"] is None
        assert data["rating"] == 3

    async def test_review_without_purchase_blocked(
        self, client: AsyncClient, regular_user, developer_user, db_session: AsyncSession,
    ):
        dev = (await db_session.execute(select(UserModel).where(UserModel.email == "dev@test.com"))).scalar_one()
        model = await _create_model(db_session, dev.id, "NoBuyModel")
        await db_session.commit()

        res = await client.post(
            f"/reviews/{model.id}",
            json={"rating": 5},
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert res.status_code == 403
        assert "buyer" in res.json()["detail"].lower() or "purchase" in res.json()["detail"].lower()

    async def test_duplicate_review_blocked(
        self, client: AsyncClient, regular_user, developer_user, db_session: AsyncSession,
    ):
        dev = (await db_session.execute(select(UserModel).where(UserModel.email == "dev@test.com"))).scalar_one()
        user = (await db_session.execute(select(UserModel).where(UserModel.email == "user@test.com"))).scalar_one()
        model = await _create_model(db_session, dev.id, "DupReview")
        await db_session.commit()
        await _create_purchase(db_session, user.id, model.id)
        await db_session.commit()

        res1 = await client.post(
            f"/reviews/{model.id}",
            json={"rating": 4},
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert res1.status_code == 201

        res2 = await client.post(
            f"/reviews/{model.id}",
            json={"rating": 2},
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert res2.status_code == 400
        assert "already reviewed" in res2.json()["detail"].lower()

    async def test_admin_can_delete_any_review(
        self, client: AsyncClient, regular_user, developer_user, admin_user, db_session: AsyncSession,
    ):
        dev = (await db_session.execute(select(UserModel).where(UserModel.email == "dev@test.com"))).scalar_one()
        user = (await db_session.execute(select(UserModel).where(UserModel.email == "user@test.com"))).scalar_one()
        model = await _create_model(db_session, dev.id, "AdminDel")
        await db_session.commit()
        await _create_purchase(db_session, user.id, model.id)
        await db_session.commit()

        res = await client.post(
            f"/reviews/{model.id}",
            json={"rating": 5},
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert res.status_code == 201
        review_id = res.json()["id"]

        del_res = await client.delete(
            f"/reviews/{review_id}",
            headers={"Authorization": f"Bearer {admin_user['token']}"}
        )
        assert del_res.status_code == 200
