import pytest
from httpx import AsyncClient
from uuid import uuid4

pytestmark = pytest.mark.asyncio


class TestModels:
    async def test_list_models_empty(self, client: AsyncClient):
        res = await client.get("/models")
        assert res.status_code == 200
        assert isinstance(res.json(), list)

    async def test_list_models_with_params(self, client: AsyncClient):
        res = await client.get("/models?search=nlp&category=nlp&limit=5")
        assert res.status_code == 200

    async def test_featured_models(self, client: AsyncClient):
        res = await client.get("/models/featured")
        assert res.status_code == 200
        assert isinstance(res.json(), list)

    async def test_trending_models(self, client: AsyncClient):
        res = await client.get("/models/trending")
        assert res.status_code == 200
        assert isinstance(res.json(), list)

    async def test_model_count(self, client: AsyncClient):
        res = await client.get("/models/count")
        assert res.status_code == 200
        assert "count" in res.json()

    async def test_get_model_not_found(self, client: AsyncClient):
        res = await client.get("/models/nonexistent-model")
        assert res.status_code == 404

    async def test_sandbox_requires_auth(self, client: AsyncClient):
        res = await client.post(f"/models/{uuid4()}/sandbox", json={"prompt": "test"})
        assert res.status_code == 401

    async def test_sandbox_model_not_found(self, client: AsyncClient, regular_user):
        res = await client.post(
            f"/models/{uuid4()}/sandbox",
            json={"prompt": "test"},
            headers={"Authorization": f"Bearer {regular_user['token']}"}
        )
        assert res.status_code == 404
