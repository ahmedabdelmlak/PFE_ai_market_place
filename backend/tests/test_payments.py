import pytest
from httpx import AsyncClient
from uuid import uuid4

pytestmark = pytest.mark.asyncio


class TestPayments:
    async def test_my_purchases_empty(self, client: AsyncClient, regular_user):
        res = await client.get(
            "/payments/my-purchases",
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert res.status_code == 200
        assert isinstance(res.json(), list)

    async def test_library_empty(self, client: AsyncClient, regular_user):
        res = await client.get(
            "/payments/library",
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert res.status_code == 200
        assert isinstance(res.json(), list)

    async def test_purchased_ids_empty(self, client: AsyncClient, regular_user):
        res = await client.get(
            "/payments/purchased-ids",
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert res.status_code == 200
        assert res.json()["model_ids"] == []

    async def test_purchase_requires_auth(self, client: AsyncClient):
        res = await client.post("/payments/purchase", json={"model_id": str(uuid4())})
        assert res.status_code == 401

    async def test_purchase_model_not_found(self, client: AsyncClient, regular_user):
        res = await client.post(
            "/payments/purchase",
            json={"model_id": str(uuid4())},
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert res.status_code == 404

    async def test_create_checkout_requires_auth(self, client: AsyncClient):
        res = await client.post("/payments/create-checkout-session", json={"model_id": str(uuid4())})
        assert res.status_code == 401

    async def test_cart_checkout_empty(self, client: AsyncClient, regular_user):
        res = await client.post(
            "/payments/cart-checkout",
            json={"model_ids": []},
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert res.status_code == 400

    async def test_verify_checkout_invalid_session(self, client: AsyncClient, regular_user):
        res = await client.post(
            "/payments/verify-checkout",
            json={"session_id": "cs_test_invalid"},
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert res.status_code == 400

    async def test_remove_rental_not_found(self, client: AsyncClient, regular_user):
        res = await client.post(
            f"/payments/remove-rental/{uuid4()}",
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert res.status_code == 404
