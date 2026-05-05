import pytest
from httpx import AsyncClient
from uuid import uuid4
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from models.ai_model import AIModel, ModelCategory, ModelStatus
from models.user import User as UserModel, UserRole

pytestmark = pytest.mark.asyncio


async def _create_model(db: AsyncSession, dev_id, name="Test Model", status=ModelStatus.approved):
    model = AIModel(
        name=name, slug=f"dm-{uuid4().hex[:6]}",
        short_description="Test", category=ModelCategory.nlp,
        price=19.99, developer_id=dev_id, status=status,
        docker_image_tag="test:latest",
    )
    db.add(model)
    await db.flush()
    return model


class TestDeveloper:
    async def test_my_models_empty(self, client: AsyncClient, developer_user):
        res = await client.get(
            "/developer/models",
            headers={"Authorization": f"Bearer {developer_user['token']}"}
        )
        assert res.status_code == 200
        assert isinstance(res.json(), list)

    async def test_upload_history_empty(self, client: AsyncClient, developer_user):
        res = await client.get(
            "/developer/upload-history",
            headers={"Authorization": f"Bearer {developer_user['token']}"}
        )
        assert res.status_code == 200
        assert isinstance(res.json(), list)

    async def test_regular_user_sees_empty_models(self, client: AsyncClient, regular_user):
        """Regular users can visit developer page but see empty list."""
        res = await client.get(
            "/developer/models",
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert res.status_code == 200
        assert res.json() == []

    async def test_update_own_model(
        self, client: AsyncClient, developer_user, db_session: AsyncSession,
    ):
        dev = (await db_session.execute(select(UserModel).where(UserModel.email == "dev@test.com"))).scalar_one()
        model = await _create_model(db_session, dev.id, "EditModel")
        await db_session.commit()

        res = await client.patch(
            f"/developer/models/{model.id}",
            json={"name": "Renamed Model", "price": 29.99, "sale_price": 19.99},
            headers={"Authorization": f"Bearer {developer_user['token']}"}
        )
        assert res.status_code == 200
        data = res.json()
        assert data["name"] == "Renamed Model"
        assert data["price"] == 29.99
        assert data["sale_price"] == 19.99
        # Editing approved model should set it back to pending
        assert data["status"] == "pending"

    async def test_update_rental_options(
        self, client: AsyncClient, developer_user, db_session: AsyncSession,
    ):
        dev = (await db_session.execute(select(UserModel).where(UserModel.email == "dev@test.com"))).scalar_one()
        model = await _create_model(db_session, dev.id, "RentalConfig")
        await db_session.commit()

        res = await client.patch(
            f"/developer/models/{model.id}",
            json={"rental_options": [
                {"period": "day", "price": 0.99},
                {"period": "week", "price": 4.99},
                {"period": "month", "price": 14.99},
            ]},
            headers={"Authorization": f"Bearer {developer_user['token']}"}
        )
        assert res.status_code == 200
        assert len(res.json()["rental_options"]) == 3

    async def test_update_other_developer_model_forbidden(
        self, client: AsyncClient, regular_user, developer_user, db_session: AsyncSession,
    ):
        dev = (await db_session.execute(select(UserModel).where(UserModel.email == "dev@test.com"))).scalar_one()
        model = await _create_model(db_session, dev.id, "OtherDev2")
        await db_session.commit()

        res = await client.patch(
            f"/developer/models/{model.id}",
            json={"name": "Hacked"},
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert res.status_code == 403

    async def test_delete_own_model(
        self, client: AsyncClient, developer_user, db_session: AsyncSession,
    ):
        dev = (await db_session.execute(select(UserModel).where(UserModel.email == "dev@test.com"))).scalar_one()
        model = await _create_model(db_session, dev.id, "DeleteMe")
        await db_session.commit()

        res = await client.delete(
            f"/developer/models/{model.id}",
            headers={"Authorization": f"Bearer {developer_user['token']}"}
        )
        assert res.status_code == 200
        assert "deleted" in res.json()["message"].lower()


class TestAdmin:
    async def test_stats_requires_admin(self, client: AsyncClient, regular_user):
        res = await client.get("/admin/stats", headers={"Authorization": f"Bearer {regular_user['token']}"})
        assert res.status_code == 403

    async def test_stats_as_admin(self, client: AsyncClient, admin_user):
        res = await client.get("/admin/stats", headers={"Authorization": f"Bearer {admin_user['token']}"})
        assert res.status_code == 200
        data = res.json()
        assert "total_users" in data
        assert "total_models" in data
        assert "total_revenue" in data

    async def test_analytics_as_admin(self, client: AsyncClient, admin_user):
        res = await client.get("/admin/analytics", headers={"Authorization": f"Bearer {admin_user['token']}"})
        assert res.status_code == 200
        data = res.json()
        assert "revenue_chart" in data
        assert "buys" in data
        assert "top_models" in data
        assert "top_developers" in data
        assert "categories" in data

    async def test_pending_models(self, client: AsyncClient, admin_user):
        res = await client.get("/admin/models/pending", headers={"Authorization": f"Bearer {admin_user['token']}"})
        assert res.status_code == 200

    async def test_approve_model(
        self, client: AsyncClient, admin_user, developer_user, db_session: AsyncSession,
    ):
        dev = (await db_session.execute(select(UserModel).where(UserModel.email == "dev@test.com"))).scalar_one()
        model = await _create_model(db_session, dev.id, "PendingApproval", ModelStatus.pending)
        await db_session.commit()

        res = await client.patch(
            f"/admin/models/{model.id}/approve",
            headers={"Authorization": f"Bearer {admin_user['token']}"}
        )
        assert res.status_code == 200
        assert res.json()["status"] == "approved"

    async def test_list_purchases_as_admin(self, client: AsyncClient, admin_user):
        res = await client.get("/admin/purchases", headers={"Authorization": f"Bearer {admin_user['token']}"})
        assert res.status_code == 200

    async def test_list_reviews_as_admin(self, client: AsyncClient, admin_user):
        res = await client.get("/admin/reviews", headers={"Authorization": f"Bearer {admin_user['token']}"})
        assert res.status_code == 200

    async def test_delete_review_as_admin_not_found(self, client: AsyncClient, admin_user):
        res = await client.delete(
            f"/admin/reviews/{uuid4()}",
            headers={"Authorization": f"Bearer {admin_user['token']}"}
        )
        assert res.status_code == 404
