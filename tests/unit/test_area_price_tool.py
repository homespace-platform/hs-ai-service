"""Area price-level tool: pure stats, planner schema, code-only execution and search regression."""
import json
from unittest.mock import AsyncMock

import pytest

from homespace_ai.application import area_price_stats as ps
from homespace_ai.clients.listing_tool_planner import DESCRIPTIONS, ListingToolPlanner, ToolPlan
from homespace_ai.tools.listings import ListingToolError
from tests.unit.listing_fakes import ID, IDS, Conversation, c, make_assistant, search
from tests.unit.test_listing_tool_planner import CAT, TODAY, call, config, plan_with, strict

AREA = lambda **kw: ToolPlan("get_area_price_stats", {"category": "ROOM", "ward": None, "city": None, **kw})
M = 1_000_000


def rows(ids, rents, **extra):
    return {"items": [{"listingId": i, "monthlyRent": r, "missingInputs": [], **extra} for i, r in zip(ids, rents)]}


def assistant(plan, rents, ids=IDS):
    a = make_assistant(plan, ids=ids[:len(rents)] if rents else [])
    a.tools.costs = AsyncMock(return_value=rows(ids, rents))
    return a


# ---- pure stats
def test_median_odd_even_and_percentiles():
    odd = ps.compute([5 * M, 1 * M, 3 * M, 2 * M, 4 * M])
    assert (odd["median"], odd["p25"], odd["p75"], odd["min"], odd["max"]) == (3 * M, 2 * M, 4 * M, 1 * M, 5 * M)
    even = ps.compute([1 * M, 2 * M, 3 * M, 4 * M])
    assert (even["median"], even["p25"], even["p75"]) == (2.5 * M, 1 * M, 3 * M)  # ceil(.25*4)-1=0, ceil(.75*4)-1=2


def test_unit_filter_and_small_sample():
    got = ps.monthly_rents([{"monthlyRent": 3 * M, "priceUnit": "ROOM_MONTH"}, {"monthlyRent": 4 * M, "priceUnit": "MONTH"},
                            {"monthlyRent": 5 * M, "priceUnit": "PERSON_MONTH"}, {"monthlyRent": 0}, {"monthlyRent": None},
                            {"monthlyRent": 6 * M, "missingInputs": ["occupants", "motorbikes", "electricityKwh", "waterM3"]},  # real Core rows: set on every room
                            {"monthlyRent": "x"}, {"monthlyRent": 7 * M}])
    assert got == [3 * M, 4 * M, 6 * M, 7 * M]  # missingInputs limits the total cost only, never the rent
    assert ps.compute([M, 2 * M]) is None
    assert "chưa đủ tin để tổng hợp" in ps.render(None, "ROOM", "Phường A")


def test_total_note_and_wording():
    text = ps.render(ps.compute([2.2 * M, 3 * M, 4.4 * M, 5.3 * M, 7.2 * M], total=42), "ROOM", "Phường Hạnh Thông")
    assert "lấy các tin mới nhất" in text and "42" in text and "giá rao" in text.lower()
    assert "giá thị trường" not in text and "giá giao dịch" not in text
    assert "lấy các tin mới nhất" not in ps.render(ps.compute([M, 2 * M, 3 * M], total=3), "ROOM", "X")


# ---- planner
@pytest.mark.asyncio
async def test_planner_exposes_tool_and_validates_args(monkeypatch):
    plan, payload = await plan_with(monkeypatch, call("get_area_price_stats", {"category": "ROOM", "ward": "  Phường  Hạnh Thông ", "city": None}),
                                    question="phòng trọ ở phường Hạnh Thông giá bao nhiêu")
    tool = next(t for t in payload["tools"] if t["name"] == "get_area_price_stats")
    strict(tool["parameters"])
    assert tool["parameters"]["properties"]["category"]["enum"] == ["ROOM", "APARTMENT", "HOUSE"]
    assert "WITHOUT asking to find, show or recommend listings" in tool["description"] == DESCRIPTIONS["get_area_price_stats"]
    assert plan == ToolPlan("get_area_price_stats", {"category": "ROOM", "ward": "Phường Hạnh Thông", "city": None})
    from homespace_ai.clients.generative import GenerationUnavailableError
    with pytest.raises(GenerationUnavailableError):
        await plan_with(monkeypatch, call("get_area_price_stats", {"category": "VILLA", "ward": None, "city": None}))


# ---- execution
@pytest.mark.asyncio
async def test_ward_answer_with_numbers_and_chips():
    a = assistant(AREA(ward="Hạnh Thông", city="Thành phố Hồ Chí Minh"), [2.2 * M, 3 * M, 4.4 * M, 5.3 * M, 7.2 * M])
    r = await Conversation(a).ask("phòng trọ ở phường Hạnh Thông giá bao nhiêu")
    assert r.status == "ANSWERED" and "4,4 triệu/tháng" in r.answer and "3,0 đến 5,3" in r.answer and "rẻ nhất 2,2" in r.answer
    assert len(a.tools.payloads) == 1 and a.tools.costs.await_count == 1 and a.tools.read == []
    p = a.tools.payloads[0]
    assert p["limit"] == 20 and p["sort"] == "newest" and {"field": "category", "op": "eq", "value": "ROOM"} in p["where"]["all"]
    assert any(l["field"] == "ward_id" for l in p["where"]["all"])
    assert any(q.startswith("Xem các tin phòng trọ") for q in r.suggested_questions) and all(len(q) <= 90 for q in r.suggested_questions)
    assert r.answer_context["intent"] == "AREA_PRICE"


@pytest.mark.asyncio
async def test_city_only_whole_city_and_ward_chip():
    a = assistant(AREA(category="APARTMENT", city="Thành phố Hồ Chí Minh"), [M, 2 * M, 3 * M])
    r = await Conversation(a).ask("giá căn hộ ở TP.HCM dao động thế nào")
    assert "căn hộ" in r.answer and "Hồ Chí Minh" in r.answer
    assert not any(l["field"] == "ward_id" for l in a.tools.payloads[0]["where"]["all"])
    assert any("phường" in q for q in r.suggested_questions)


@pytest.mark.asyncio
async def test_unknown_ward_and_missing_area_clarify_without_core_calls():
    for plan in (AREA(ward="Phường Không Tồn Tại Xyz", city=None), AREA()):
        a = assistant(plan, [M, 2 * M, 3 * M])
        r = await Conversation(a).ask("giá phòng trọ ở phường Không Tồn Tại Xyz")
        assert r.status == "ANSWERED" and "?" in r.answer or "nhé" in r.answer
        assert a.tools.payloads == [] and a.tools.costs.await_count == 0


@pytest.mark.asyncio
async def test_too_few_listings():
    r = await Conversation(assistant(AREA(city="Thành phố Hồ Chí Minh"), [M, 2 * M])).ask("giá phòng trọ ở TP.HCM")
    assert "chưa đủ tin để tổng hợp" in r.answer


@pytest.mark.asyncio
@pytest.mark.parametrize("fail", ["search", "costs"])
async def test_core_error_is_calm(fail):
    a = assistant(AREA(city="Thành phố Hồ Chí Minh"), [M, 2 * M, 3 * M])
    if fail == "search":
        a.tools.reject = ListingToolError("boom", status_code=500)
    else:
        a.tools.costs = AsyncMock(side_effect=ListingToolError("boom", status_code=502))
    r = await Conversation(a).ask("giá phòng trọ ở TP.HCM")
    assert r.status == "TOOL_UNAVAILABLE" and r.answer == ps.UNAVAILABLE and "boom" not in r.answer


# ---- regression: a listing search is untouched
@pytest.mark.asyncio
async def test_search_question_still_uses_search_flow():
    a = make_assistant(search(c("category", "eq", "ROOM"), c("rent.monthly_amount", "lt", 4000000), ward="Hạnh Thông", city="Thành phố Hồ Chí Minh"), ids=[ID])
    a.tools.costs = AsyncMock(side_effect=AssertionError("area stats must not run"))
    r = await Conversation(a).ask("tìm phòng dưới 4 triệu ở Hạnh Thông")
    assert r.listing_ids == [ID] and a.planner.calls == 1
    assert r.answer_context["intent"] != "AREA_PRICE" and a.tools.costs.await_count == 0
    assert a.tools.payloads[0]["limit"] != 50
