from datetime import date

import pytest

from homespace_ai.application import renter_search_state as rs
from homespace_ai.application.listing_catalog import SearchCatalog
from homespace_ai.application.listing_street import administrative_text, street_mentions
from homespace_ai.application.renter_criteria import normalize
from homespace_ai.application.renter_guidance import explicit_location
from homespace_ai.clients.listing_tool_planner import ToolPlan
from tests.unit.listing_fakes import CATALOG, IDS, Conversation, c, make_assistant, search


CAT = SearchCatalog(CATALOG)


@pytest.mark.parametrize("question,street", [
    ("Tìm phòng trọ đường Phan Văn Trị cho 3 người giá dưới 4 triệu", "Phan Văn Trị"),
    ("Tìm phòng trọ đường Phan Văn Trị cho 2 người giá dưới 4 triệu", "Phan Văn Trị"),
    ("tim phong tro duong Phan Van Tri cho 3 nguoi gia duoi 4 trieu", "Phan Van Tri"),
    ("Tìm phòng trọ ở đường Nguyễn Oanh, phường Gò Vấp, HCM dưới 4 triệu", "Nguyễn Oanh"),
    ("Tìm chung cư trên Đ. Lê Lợi, HCM giá tối đa 10 triệu", "Lê Lợi"),
    ("Tìm phòng đường Số 4, HCM dưới 5 triệu", "Số 4"),
    ("Tìm phòng đường 3 Tháng 2 tại TP.HCM cho 2 người dưới 4 triệu", "3 Tháng 2"),
    ("tìm phòng cho 2 người ở đường nguyễn văn bảo 2", "nguyễn văn bảo"),
])
def test_street_extraction_does_not_swallow_other_conditions(question, street):
    assert street_mentions(question)[0][0] == street


@pytest.mark.parametrize("question", ["Chỉ đường đến phòng này", "Đường đi đến trường có xa không?",
                                      "Phòng có đường truyền Internet tốt không?",
                                      "Mình làm điều dưỡng ca đêm, bạn tư vấn phòng nào hợp với mình?",
                                      "Tôi bị tiểu đường nên cần ở gần bệnh viện"])
def test_non_address_road_wording_is_not_a_street_filter(question):
    assert street_mentions(question) == []


def test_street_name_is_never_a_ward_even_when_model_puts_it_in_location():
    question = "Tìm phòng trọ đường Phan Văn Trị cho 3 người giá dưới 4 triệu"
    update = normalize(question, search(ward="Phan Văn Trị").arguments, CAT, None, date(2026, 11, 1))
    assert update["location"] is None and update["placeQuery"] is None
    assert {(x["field"], x["op"], str(x["value"])) for x in update["constraints"]} >= {
        ("street", "contains", "Phan Văn Trị"), ("category", "eq", "ROOM"),
        ("occupancy.max_occupants", "gte", "3"), ("rent.monthly_amount", "lt", "4000000")}


def test_street_named_after_a_ward_does_not_add_that_ward():
    question = "Tìm phòng trọ đường Hạnh Thông, HCM cho 2 người dưới 4 triệu"
    update = normalize(question, search(ward="Hạnh Thông").arguments, CAT, None, date(2026, 11, 1))
    assert update["location"] == {"ward": None, "city": "Thành phố Hồ Chí Minh"}
    assert "Hạnh Thông" not in administrative_text(question)
    assert explicit_location(question, []) == {"cityId": "12", "city": "Thành phố Hồ Chí Minh"}


@pytest.mark.asyncio
@pytest.mark.parametrize("plan", [search(ward="Phan Văn Trị"),
                                  ToolPlan("ask_clarification", {"missing": ["LOCATION"], "question": "Bạn tìm ở đâu?", "options": []})])
async def test_original_question_searches_street_before_asking_for_city(plan):
    assistant = make_assistant(plan, IDS[:4])
    assistant._require_search_basics = True
    chat = Conversation(assistant)
    result = await chat.ask("Tìm phòng trọ đường Phan Văn Trị cho 3 người giá dưới 4 triệu")
    assert assistant.tools.search_calls == 1
    assert result.status == "ANSWERED" and result.listing_ids
    first = assistant.tools.payloads[0]
    assert {"field": "street", "op": "contains", "value": "Phan Văn Trị"} in first["where"]["all"]
    assert not any(x["field"] in {"city_id", "ward_id"} for x in first["where"]["all"])
    assert first["context"]["occupants"] == 3
    assert any(x["field"] == "street" for x in chat.state()["constraints"])
    assistant.planner.plan_result = search(city="HCM")
    result = await chat.ask("Ở TP.HCM nhé")
    assert result.status == "ANSWERED" and assistant.tools.search_calls == 2
    payload = assistant.tools.payloads[-1]
    leaves = payload["where"]["all"]
    assert any(x == {"field": "street", "op": "contains", "value": "Phan Văn Trị"} for x in leaves)
    assert any(x["field"] == "city_id" and x["value"] == "12" for x in leaves)
    assert not any(x["field"] == "ward_id" for x in leaves)
    assert payload["context"]["occupants"] == 3
    assistant.planner.plan_result = search()
    await chat.ask("Cho 2 người thôi, tăng lên dưới 5 triệu")
    payload = assistant.tools.payloads[-1]
    assert payload["context"]["occupants"] == 2
    assert any(x["field"] == "street" and x["value"] == "Phan Văn Trị" for x in payload["where"]["all"])
    assert any(x["field"] == "rent.monthly_amount" and x["op"] == "lt" and str(x["value"]) == "5000000"
               for x in payload["where"]["all"])


@pytest.mark.asyncio
async def test_nguyen_van_bao_search_uses_street_and_two_people_without_city():
    assistant = make_assistant(search(), IDS[:4])
    assistant._require_search_basics = True
    result = await Conversation(assistant).ask("tìm phòng cho 2 người ở đường nguyễn văn bảo")
    assert result.status == "ANSWERED" and result.listing_ids
    assert len(assistant.tools.payloads) == 1
    leaves = assistant.tools.payloads[0]["where"]["all"]
    assert {"field": "street", "op": "contains", "value": "nguyễn văn bảo"} in leaves
    assert {"field": "occupancy.max_occupants", "op": "gte", "value": 2} in leaves
    assert not any(x["field"] in {"city_id", "ward_id"} for x in leaves)


@pytest.mark.asyncio
async def test_street_search_with_no_matches_reports_no_results_without_city_intake():
    assistant = make_assistant(search(), [])
    assistant._require_search_basics = True
    result = await Conversation(assistant).ask("tìm phòng cho 2 người ở đường nguyễn văn bảo")
    assert len(assistant.tools.payloads) == 1
    assert result.status == "NO_RESULTS"
    assert "tỉnh/thành phố nào" not in result.answer


@pytest.mark.asyncio
async def test_explicit_city_street_search_runs_immediately_without_nearby_resolution():
    assistant = make_assistant(search(ward="Phan Văn Trị", place="Phan Văn Trị"), IDS[:4])
    assistant._require_search_basics = True
    result = await Conversation(assistant).ask("Tìm phòng trọ đường Phan Văn Trị, TP.HCM cho 2 người giá dưới 4 triệu")
    assert result.status == "ANSWERED" and assistant.tools.search_calls == 1
    assert assistant.tools.place_queries == []
    assert any(x["field"] == "street" for x in assistant.tools.payloads[0]["where"]["all"])


def test_switch_street_replaces_old_street_instead_of_anding_two_streets():
    first = normalize("Tìm phòng đường Phan Văn Trị, HCM", search().arguments, CAT, None, date(2026, 11, 1))
    state = rs.merge(None, first, "")
    second = normalize("Chuyển sang đường Nguyễn Oanh", search().arguments, CAT, state, date(2026, 11, 1))
    state = rs.merge(state, second, "")
    assert [x["value"] for x in state["constraints"] if x["field"] == "street"] == ["Nguyễn Oanh"]


@pytest.mark.asyncio
async def test_new_complete_search_drops_previous_street_and_profile():
    assistant = make_assistant(search(renterProfile={"persona": "OTHER", "quote": "2 người ở"}), [])
    assistant._require_search_basics = True
    chat = Conversation(assistant)
    await chat.ask("tìm phòng cho 2 người ở đường nguyễn văn bảo 2")
    assert chat.state()["renterProfile"] == {}
    assert assistant.tools.payloads[0]["where"]["all"][-1]["value"] == "nguyễn văn bảo"
    assistant.planner.plan_result = search(c("street", "contains", "nguyễn oanh"))
    result = await chat.ask("tìm phòng cho 2 người ở nguyễn oanh")
    assert result.status == "NO_RESULTS"
    leaves = assistant.tools.payloads[-1]["where"]["all"]
    assert {"field": "street", "op": "contains", "value": "nguyễn oanh"} in leaves
    assert not any(c["field"] == "street" and c["value"] == "nguyễn văn bảo" for c in leaves)
    assert assistant.planner.state is None


@pytest.mark.asyncio
async def test_short_new_ward_and_budget_search_drops_old_street_people_and_profile():
    old = rs.merge(None, {"constraints": [c("street", "contains", "Nguyễn Oanh"),
                                          c("occupancy.max_occupants", "gte", 2),
                                          c("rent.monthly_amount", "lte", 4000000)],
                          "context": {"occupants": 2},
                          "renterProfile": {"persona": "OTHER", "description": "2 người ở"}}, "")
    assistant = make_assistant(search(c("rent.monthly_amount", "approx", 10000000, "preference"),
                                      ward="Thạnh Mỹ Tây"), IDS[:4])
    assistant._require_search_basics = True
    result = await assistant.try_answer("phòng khoảng 10 triệu ở phường Thạnh Mỹ Tây", [], "fresh-ward", state=old)
    assert result.status == "ANSWERED" and result.listing_ids
    assert assistant.planner.state is None
    payload = assistant.tools.payloads[0]
    assert any({"field": "ward_id", "op": "eq", "value": "23308"} in item.get("any", [])
               for item in payload["where"]["all"])
    assert not any(item.get("field") in {"street", "occupancy.max_occupants", "rent.monthly_amount"}
                   for item in payload["where"]["all"])
    assert payload["context"] == {}
    assert result.listing_context["searchState"]["renterProfile"] == {}


@pytest.mark.asyncio
async def test_the_con_new_ward_search_drops_old_street_and_occupants():
    old = rs.merge(None, {"constraints": [c("street", "contains", "Nguyễn Oanh"),
                                          c("occupancy.max_occupants", "gte", 2)],
                          "context": {"occupants": 2}}, "")
    assistant = make_assistant(search(ward="Thạnh Mỹ Tây"), IDS[:4])
    assistant._require_search_basics = True
    result = await assistant.try_answer("thế còn phòng khoảng 10 triệu ở phường thạnh mỹ tây", [], "the-con", state=old)
    assert result.status == "ANSWERED" and result.listing_ids
    assert assistant.planner.state is None
    payload = assistant.tools.payloads[0]
    assert not any(item.get("field") in {"street", "occupancy.max_occupants"} for item in payload["where"]["all"])
    assert payload["context"] == {}


@pytest.mark.asyncio
async def test_khong_can_duong_removes_street_even_when_planner_repeats_it():
    old = rs.merge(None, {"constraints": [c("street", "contains", "Nguyễn Oanh")],
                          "location": {"wardId": "23308", "ward": "Phường Thạnh Mỹ Tây",
                                       "cityId": "12", "city": "Thành phố Hồ Chí Minh"}}, "")
    assistant = make_assistant(search(c("street", "contains", "Nguyễn Oanh"),
                                      keyword="Nguyễn Oanh", place="Nguyễn Oanh"), IDS[:4])
    assistant._require_search_basics = True
    result = await assistant.try_answer("không cần đường Nguyễn Oanh", [], "drop-road", state=old)
    assert result.status == "ANSWERED" and result.listing_ids
    payload = assistant.tools.payloads[0]
    assert not any(item.get("field") == "street" for item in payload["where"]["all"])
    assert "keyword" not in payload
    assert assistant.tools.place_queries == []
    assert not any(item["field"] == "street" for item in result.listing_context["searchState"]["constraints"])


def test_ward_search_matches_name_when_published_address_has_old_code():
    state = rs.empty_state()
    state["location"] = {"wardId": "23308", "ward": "Phường Thạnh Mỹ Tây",
                         "cityId": "12", "city": "Thành phố Hồ Chí Minh"}
    leaves = rs.core_request(state, limit=4)["where"]["all"]
    assert {"any": [{"field": "ward_id", "op": "eq", "value": "23308"},
                    {"field": "ward", "op": "eq", "value": "Phường Thạnh Mỹ Tây"}]} in leaves
    assert {"field": "city_id", "op": "eq", "value": "12"} in leaves


def test_old_occupancy_quote_is_not_reused_as_renter_profile():
    state = rs.merge(None, {"renterProfile": {"persona": "OTHER", "description": "2 người ở"}}, "")
    assert rs.sanitize(state)["renterProfile"] == {}


@pytest.mark.asyncio
async def test_short_street_change_keeps_non_geographic_filters_and_clears_old_area():
    assistant = make_assistant(search(c("rent.monthly_amount", "lte", 4000000), city="HCM"), [])
    assistant._require_search_basics = True
    chat = Conversation(assistant)
    await chat.ask("Tìm phòng cho 2 người ở đường Nguyễn Văn Bảo, HCM dưới 4 triệu")
    assistant.planner.plan_result = search()
    await chat.ask("Đổi sang đường Nguyễn Oanh")
    leaves = assistant.tools.payloads[-1]["where"]["all"]
    assert {"field": "street", "op": "contains", "value": "Nguyễn Oanh"} in leaves
    assert not any(c.get("field") in {"city_id", "ward_id"} or c.get("value") == "Nguyễn Văn Bảo" for c in leaves)
    assert {"field": "rent.monthly_amount", "op": "lt", "value": "4000000"} in leaves
    assert {"field": "occupancy.max_occupants", "op": "gte", "value": 2} in leaves


@pytest.mark.asyncio
async def test_switching_ward_drops_incompatible_old_street_but_keeps_budget():
    assistant = make_assistant(search(c("rent.monthly_amount", "lte", 4000000), city="HCM"), [])
    assistant._require_search_basics = True
    chat = Conversation(assistant)
    await chat.ask("Tìm phòng ở đường Nguyễn Văn Bảo, HCM dưới 4 triệu")
    assistant.planner.plan_result = search(ward="An Nhơn", city="HCM")
    await chat.ask("Đổi sang phường An Nhơn, HCM")
    leaves = assistant.tools.payloads[-1]["where"]["all"]
    assert not any(c.get("field") == "street" for c in leaves)
    assert {"field": "rent.monthly_amount", "op": "lt", "value": "4000000"} in leaves
    assert any(any(ward.get("field") == "ward_id" for ward in c.get("any", [])) for c in leaves)


def test_new_search_needs_a_complete_request_and_respects_continuation():
    previous = rs.empty_state()
    assert rs.new_search("tìm phòng cho 2 người ở nguyễn oanh", previous)
    assert rs.new_search("phòng khoảng 10 triệu ở phường Thạnh Mỹ Tây", previous)
    assert rs.new_search("thế còn phòng khoảng 10 triệu ở phường Thạnh Mỹ Tây", previous)
    assert rs.new_search("tìm lại từ đầu ở HCM", previous)
    assert not rs.new_search("Đổi sang đường Nguyễn Oanh", previous)
    assert not rs.new_search("Tìm thêm phòng ở Nguyễn Oanh", previous)
    assert not rs.new_search("Tìm phòng khác ở Phường An Nhơn", previous)
    assert not rs.new_search("Trong các phòng vừa tìm, mình ở một người, nên chọn phòng nào?", previous)
    assert not rs.new_search("Phòng số 2 ở phường nào?", previous)
    assert not rs.new_search("Cho 2 người thôi", previous)


@pytest.mark.asyncio
async def test_reset_command_clears_saved_search_without_a_model_call():
    assistant = make_assistant(search(), IDS[:4])
    assistant._require_search_basics = True
    chat = Conversation(assistant)
    await chat.ask("Tìm phòng cho 2 người ở đường Nguyễn Văn Bảo")
    calls = assistant.planner.calls
    result = await chat.ask("reset")
    assert result.status == "ANSWERED"
    assert result.listing_ids == []
    assert chat.state()["constraints"] == [] and chat.state()["context"] == {}
    assert assistant.planner.calls == calls


def test_on_street_does_not_require_the_title_to_contain_the_street_name():
    update = normalize("Tìm phòng trọ đường Phan Văn Trị, HCM", search(
        c("title", "contains", "Phan Văn Trị"), keyword="Phan Văn Trị").arguments,
        CAT, None, date(2026, 11, 1))
    assert update["keyword"] is None
    assert not any(c["field"] == "title" for c in update["constraints"])
    assert any(c["field"] == "street" for c in update["constraints"])


def test_near_a_street_is_not_reinterpreted_as_on_that_street():
    update = normalize("Tìm phòng gần đường Phan Văn Trị, HCM", search(place="Phan Văn Trị").arguments,
                       CAT, None, date(2026, 11, 1))
    assert not any(c["field"] == "street" for c in update["constraints"])
    assert update["placeQuery"] == "Phan Văn Trị"


def test_street_abbreviation_cmt8_expands_to_canonical_and_matches_both_word_and_digit_variants():
    from homespace_ai.application.listing_street import street_mentions, street_variants

    assert [name for name, _, _ in street_mentions("tìm giúp tôi nhà ở đường CMT8")] == ["Cách Mạng Tháng Tám"]
    assert [name for name, _, _ in street_mentions("tìm phòng đường ĐBP, TP.HCM")] == ["Điện Biên Phủ"]
    assert [name for name, _, _ in street_mentions("tìm căn hộ đường 3/2")] == ["3 Tháng 2"]
    assert street_variants("CMT8") == ["Cách Mạng Tháng Tám", "Cách Mạng Tháng 8"]

    previous = rs.empty_state() | {
        "location": {"wardId": "27490", "ward": "Phường Tân Thuận", "cityId": "12", "city": "TP.HCM"},
        "constraints": [c("category", "eq", "ROOM"), c("rent.monthly_amount", "lt", "4000000")],
    }
    assert rs.new_search("tìm giúp tôi nhà ở đường CMT8", previous) is True

    update = normalize("tìm giúp tôi nhà ở đường CMT8", search(c("street", "contains", "CMT8")).arguments,
                       CAT, None, date(2026, 11, 1))
    street_constraints = [item for item in update["constraints"] if item["field"] == "street"]
    assert len(street_constraints) == 1
    assert street_constraints[0]["value"] == "Cách Mạng Tháng Tám"

    merged = rs.merge(None, update, "tìm giúp tôi nhà ở đường CMT8")
    payload = rs.core_request(merged, limit=4)
    assert {
        "any": [
            {"field": "street", "op": "contains", "value": "Cách Mạng Tháng Tám"},
            {"field": "street", "op": "contains", "value": "Cách Mạng Tháng 8"},
        ]
    } in payload["where"]["all"]

