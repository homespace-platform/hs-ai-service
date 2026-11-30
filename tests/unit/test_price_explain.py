import pytest
from httpx import ASGITransport, AsyncClient

from homespace_ai.api.v1 import price
from homespace_ai.core.security import UserContext, get_current_user
from homespace_ai.main import app
from homespace_ai.pricing.estimator import PriceModelUnavailable, load_bundle
from homespace_ai.pricing.explain import explain_price

ROOM = {"category": "ROOM", "area_m2": 25, "lat": 10.8203, "lon": 106.6832, "furnishing_status": "BASIC"}
FULL_ROOM = {**ROOM, "furnishing_status": "FULLY_FURNISHED", "restroom_type": "PRIVATE", "kitchen_type": "PRIVATE",
             "balcony_type": "PRIVATE", "has_window": True, "has_mezzanine": True, "amenities": ["ELEVATOR"]}
APARTMENT = {**ROOM, "category": "APARTMENT", "furnishing_status": "LUXURY", "area_m2": 60}
HOUSE = {**ROOM, "category": "HOUSE", "area_m2": 80, "has_garage": True}


class SpyModel:
    def __init__(self, model):
        self.model, self.calls, self.rows = model, 0, 0

    def predict(self, x):
        self.calls += 1
        self.rows = len(x)
        return self.model.predict(x)


def spied():
    bundle = load_bundle()
    return {**bundle, "model": SpyModel(bundle["model"])}


def test_room_factors_valid_sorted_single_predict():
    bundle = spied()
    out = explain_price(ROOM, bundle)
    assert bundle["model"].calls == 1 and bundle["model"].rows == 8  # base + 7 ROOM upgrades
    deltas = [f["deltaVnd"] for f in out["factors"]]
    assert 0 < len(deltas) <= 5
    assert all(d >= 50_000 and d % 50_000 == 0 for d in deltas)
    assert deltas == sorted(deltas, reverse=True)
    assert {f["key"] for f in out["factors"]} <= {"furnishing", "restroom", "kitchen", "balcony", "window", "mezzanine", "elevator"}
    assert out["estimate"] > 0 and out["low"] < out["high"]


def test_fully_upgraded_room_has_no_factors():
    assert explain_price(FULL_ROOM, load_bundle())["factors"] == []


def test_only_category_specific_keys():
    apt = {f["key"] for f in explain_price(APARTMENT, load_bundle())["factors"]}
    assert apt <= {"air_conditioner", "elevator", "swimming_pool"}
    house = {f["key"] for f in explain_price(HOUSE, load_bundle())["factors"]}
    assert house <= {"furnishing", "air_conditioner", "rooftop"}  # garage already true


@pytest.fixture
def client_as_user():
    app.dependency_overrides[get_current_user] = lambda: UserContext(**{"X-User-Id": "u", "X-User-Role": "USER"})
    yield lambda: AsyncClient(transport=ASGITransport(app=app), base_url="http://test")
    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_explain_route_ok(client_as_user):
    async with client_as_user() as client:
        response = await client.post("/price/explain", json=ROOM)
    assert response.status_code == 200
    result = response.json()["result"]
    assert {"estimate", "low", "high", "pricePerM2", "marginPercent", "trainedAt", "factors"} <= result.keys()


@pytest.mark.asyncio
async def test_explain_route_503_when_model_unavailable(client_as_user, monkeypatch):
    def boom():
        raise PriceModelUnavailable("x")

    monkeypatch.setattr(price, "load_bundle", boom)
    async with client_as_user() as client:
        response = await client.post("/price/explain", json=ROOM)
    assert response.status_code == 503
