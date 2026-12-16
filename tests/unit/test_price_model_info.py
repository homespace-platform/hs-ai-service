from datetime import datetime, timedelta, timezone

import pytest
from httpx import ASGITransport, AsyncClient

from homespace_ai.api.v1 import price
from homespace_ai.core.security import UserContext, get_current_user
from homespace_ai.main import app
from homespace_ai.pricing.estimator import PriceModelUnavailable, load_bundle
from homespace_ai.pricing.model_info import model_info


def as_role(role):
    app.dependency_overrides[get_current_user] = lambda: UserContext(**{"X-User-Id": "u", "X-User-Role": role})


def client():
    return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")


@pytest.fixture(autouse=True)
def _clear():
    yield
    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_admin_gets_model_info():
    as_role("ADMIN")
    async with client() as c:
        response = await c.get("/price/model-info")
    assert response.status_code == 200
    r = response.json()["result"]
    assert {"trainedAt", "daysSinceTrained", "staleAfterDays", "stale", "sklearnVersion", "trainRows", "testRows",
            "heldOutRows", "overall", "unseenWards", "byCategory", "byZone", "byWardSize"} <= r.keys()
    assert r["dataNote"] == "simulated" and r["minSamples"] == 10
    assert r["supportedWards"] == 24
    assert r["staleAfterDays"] == 30 and {"mape", "r2", "baselineMape"} == r["overall"].keys()
    assert r["byCategory"] and {"name", "rows", "mape"} == r["byCategory"][0].keys()


@pytest.mark.asyncio
async def test_user_forbidden():
    as_role("USER")
    async with client() as c:
        assert (await c.get("/price/model-info")).status_code == 403


@pytest.mark.asyncio
async def test_503_when_model_unavailable(monkeypatch):
    def boom():
        raise PriceModelUnavailable("x")

    as_role("ADMIN")
    monkeypatch.setattr(price, "load_bundle", boom)
    async with client() as c:
        assert (await c.get("/price/model-info")).status_code == 503


def test_stale_flag_and_old_bundle_tolerated():
    now = datetime.now(timezone.utc)
    fresh = {**load_bundle(), "trained_at": (now - timedelta(days=5)).isoformat()}
    old = {**load_bundle(), "trained_at": (now - timedelta(days=31, hours=1)).isoformat()}
    assert model_info(fresh)["stale"] is False
    assert model_info(old)["stale"] is True and model_info(old)["daysSinceTrained"] == 31
    minimal = {"trained_at": now.isoformat(), "metrics": {"test_ml": {"MAPE_%": 10, "R2": 0.5}}}
    info = model_info(minimal)
    assert info["unseenWards"] is None and info["byZone"] == [] and info["overall"]["baselineMape"] is None
