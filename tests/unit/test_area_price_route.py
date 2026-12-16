"""Homepage price reference: public routes that run the trained model from price_model.pkl, never a 500."""
import pytest
from httpx import ASGITransport, AsyncClient

from homespace_ai.main import app
from homespace_ai.pricing import area_reference
from homespace_ai.pricing.estimator import PriceModelUnavailable, load_bundle


async def get(path: str, query: str):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        return await client.get(f"/price/area/{path}{query}")  # no auth header on purpose: guests call these


def a_ward() -> str:
    return "7948"


@pytest.mark.asyncio
async def test_defaults_are_the_typical_unit_and_carry_the_models_own_answer():
    ward = a_ward()
    response = await get("defaults", f"?wardId={ward}&category=APARTMENT")
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["wardName"] == load_bundle()["wards"][ward]["name"] and body["category"] == "APARTMENT"
    assert body["areaM2"] > 0 and body["bedroomCount"] is None and body["furnishingStatus"]
    est = body["estimate"]
    assert 0 < est["low"] <= est["estimate"] <= est["high"] and est["dataNote"] == load_bundle()["data_note"]
    assert response.headers["cache-control"] == "public, max-age=3600"
    # Asking again with exactly the pre-filled values must give the same number.
    again = await get("estimate", f"?wardId={ward}&category=APARTMENT&areaM2={body['areaM2']}&bedroomCount=9"
                                  f"&bathroomCount=8&furnishingStatus={body['furnishingStatus']}")
    assert again.status_code == 200 and again.json()["estimate"] == est["estimate"]


@pytest.mark.asyncio
async def test_a_room_has_no_bedroom_or_bathroom_fields_and_ignores_them():
    ward = a_ward()
    body = (await get("defaults", f"?wardId={ward}&category=ROOM")).json()
    assert body["bedroomCount"] is None and body["bathroomCount"] is None
    plain = (await get("estimate", f"?wardId={ward}&category=ROOM&areaM2=25")).json()["estimate"]
    odd = (await get("estimate", f"?wardId={ward}&category=ROOM&areaM2=25&bedroomCount=9&bathroomCount=9")).json()["estimate"]
    assert plain == odd


@pytest.mark.asyncio
async def test_what_the_visitor_changes_moves_the_price():
    ward = a_ward()
    base = (await get("estimate", f"?wardId={ward}&category=APARTMENT&areaM2=60")).json()["estimate"]
    bigger = (await get("estimate", f"?wardId={ward}&category=APARTMENT&areaM2=100")).json()["estimate"]
    assert bigger > base
    bare = (await get("estimate", f"?wardId={ward}&category=APARTMENT&areaM2=60&furnishingStatus=UNFURNISHED")).json()["estimate"]
    luxe = (await get("estimate", f"?wardId={ward}&category=APARTMENT&areaM2=60&furnishingStatus=LUXURY")).json()["estimate"]
    assert luxe > bare


@pytest.mark.asyncio
async def test_unknown_ward_is_404_and_bad_input_is_422():
    assert (await get("defaults", "?wardId=999999&category=ROOM")).status_code == 404
    assert (await get("estimate", "?wardId=999999&category=ROOM&areaM2=25")).status_code == 404
    ward = a_ward()
    for bad in ("0", "-5", "501", "abc"):
        assert (await get("estimate", f"?wardId={ward}&category=ROOM&areaM2={bad}")).status_code == 422, bad
    assert (await get("estimate", f"?wardId={ward}&category=VILLA&areaM2=25")).status_code == 422
    assert (await get("estimate", f"?wardId={ward}&category=ROOM&areaM2=25&furnishingStatus=ROYAL")).status_code == 422
    assert (await get("estimate", f"?wardId={ward}&category=APARTMENT&areaM2=25&bedroomCount=99")).status_code == 422
    assert (await get("defaults", "?category=ROOM")).status_code == 422


@pytest.mark.asyncio
async def test_a_model_without_ward_data_is_404_and_a_missing_model_is_503_not_500(monkeypatch):
    bundle = dict(load_bundle(), wards={}, defaults={})
    monkeypatch.setattr(area_reference, "load_bundle", lambda: bundle)
    assert (await get("defaults", "?wardId=1&category=ROOM")).status_code == 404  # an older pkl without the new keys
    monkeypatch.setattr(area_reference, "load_bundle", lambda: (_ for _ in ()).throw(PriceModelUnavailable("x")))
    assert (await get("defaults", "?wardId=1&category=ROOM")).status_code == 503


@pytest.mark.asyncio
async def test_values_outside_what_the_model_has_learned_get_a_clear_422_instead_of_a_made_up_price():
    ward = a_ward()
    r = load_bundle()["ranges"]
    lo, hi = r["APARTMENT"]["area_m2"]
    base = f"?wardId={ward}&category=APARTMENT"
    for query in (f"&areaM2={lo - 1}", f"&areaM2={hi + 1}"):
        response = await get("estimate", base + query)
        assert response.status_code == 422, query
        detail = response.json()["detail"]
        assert "căn hộ" in detail and "m²" in detail, detail
    # The edges themselves are inside the data, and a room is judged by area only.
    assert (await get("estimate", base + f"&areaM2={lo}")).status_code == 200
    assert (await get("estimate", base + f"&areaM2={hi}&bathroomCount=10")).status_code == 200
    room = await get("estimate", f"?wardId={ward}&category=ROOM&areaM2=500")
    assert room.status_code == 422 and "phòng trọ" in room.json()["detail"] and "phòng ngủ" not in room.json()["detail"]
    assert (await get("estimate", f"?wardId={ward}&category=ROOM&areaM2=25&bathroomCount=9")).status_code == 200


@pytest.mark.asyncio
async def test_a_pkl_without_ranges_fails_closed(monkeypatch):
    bundle = {k: v for k, v in load_bundle().items() if k != "ranges"}
    monkeypatch.setattr(area_reference, "load_bundle", lambda: bundle)
    assert (await get("estimate", f"?wardId={a_ward()}&category=APARTMENT&areaM2=60&bathroomCount=10")).status_code == 422


@pytest.mark.asyncio
async def test_area_and_moderation_skip_uncovered_inputs():
    from homespace_ai.application.listing_moderation_worker import price_estimate

    assert (await get("defaults", "?wardId=28428&category=APARTMENT")).status_code == 404
    assert (await get("estimate", "?wardId=7948&category=ROOM&areaM2=25&furnishingStatus=LUXURY")).status_code == 422
    item = dict(wardId="7948", category="ROOM", area=25, priceUnit="ROOM_MONTH", furnishing="BASIC")
    assert price_estimate(item)["estimate"] > 0
    for change in (dict(furnishing="LUXURY"), dict(wardId="28428"), dict(priceUnit="PERSON_MONTH"), dict(furnishing=None)):
        assert price_estimate({**item, **change}) is None
