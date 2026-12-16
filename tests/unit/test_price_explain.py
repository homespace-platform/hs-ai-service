import pytest
from httpx import ASGITransport, AsyncClient

from homespace_ai.api.v1 import price
from homespace_ai.core.security import UserContext, get_current_user
from homespace_ai.main import app
from homespace_ai.pricing.estimator import PriceModelUnavailable, load_bundle
from homespace_ai.pricing.explain import explain_price

ROOM = {"ward_id": "7948", "price_unit": "MONTH", "category": "ROOM", "area_m2": 25, "lat": 10.7704, "lon": 106.6951, "furnishing_status": "BASIC"}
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
    assert bundle["model"].calls == 1 and bundle["model"].rows == 2  # original and fully furnished
    deltas = [f["deltaVnd"] for f in out["factors"]]
    assert len(deltas) == 1
    assert all(d >= 50_000 and d % 50_000 == 0 for d in deltas)
    assert deltas == sorted(deltas, reverse=True)
    assert {f["key"] for f in out["factors"]} == {"furnishing"}
    assert out["estimate"] > 0 and out["low"] < out["high"]


def test_fully_upgraded_room_has_no_factors():
    assert explain_price(FULL_ROOM, load_bundle())["factors"] == []


def test_only_furnishing_is_an_upgrade():
    apt = {f["key"] for f in explain_price(APARTMENT, load_bundle())["factors"]}
    assert not apt  # already luxury
    house = {f["key"] for f in explain_price(HOUSE, load_bundle())["factors"]}
    assert house <= {"furnishing"}


@pytest.fixture
def client_as_user():
    app.dependency_overrides[get_current_user] = lambda: UserContext(**{"X-User-Id": "u", "X-User-Role": "USER"})
    yield lambda: AsyncClient(transport=ASGITransport(app=app), base_url="http://test")
    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_explain_route_ok(client_as_user):
    async with client_as_user() as client:
        response = await client.post("/price/explain", json=ROOM)
        estimate = await client.post("/price/estimate", json=ROOM)
    assert response.status_code == estimate.status_code == 200
    assert estimate.json()["result"] == {k: v for k, v in response.json()["result"].items() if k != "factors"}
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


@pytest.mark.asyncio
@pytest.mark.parametrize("route", ["estimate", "explain"])
@pytest.mark.parametrize("override", [{"ward_id": None}, {"ward_id": "unknown"}, {"ward_id": "28428"},
                                      {"area_m2": 39}, {"price_unit": "PERSON_MONTH"}, {"furnishing_status": "LUXURY"}])
async def test_unsupported_price_is_not_returned(client_as_user, route, override):
    async with client_as_user() as client:
        response = await client.post(f"/price/{route}", json={**ROOM, **override})
    assert response.status_code == 422 and "estimate" not in response.json()


def test_minimum_counts_are_per_category():
    bundle = spied()
    bundle["wards"] = {"7948": {"samples": {"ROOM": 9, "APARTMENT": 50}}}
    with pytest.raises(price.OutsideTrainingData):
        explain_price(ROOM, bundle)
    assert bundle["model"].calls == 0
    bundle["wards"]["7948"]["samples"]["ROOM"] = 10
    assert explain_price(ROOM, bundle)["estimate"] > 0
