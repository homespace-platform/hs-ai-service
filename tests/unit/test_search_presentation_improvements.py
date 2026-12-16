from unittest.mock import AsyncMock

import pytest

from homespace_ai.application import renter_search_state as rs
from homespace_ai.application.renter_criteria import normalize
from tests.unit.listing_fakes import IDS, Conversation, c, make_assistant, room, search
from tests.unit.test_listing_tool_planner import CAT, TODAY


def test_bare_followup_budget_overrides_approx_preference_to_hard_lte():
    previous = rs.empty_state() | {"location": {"wardId": "24588", "ward": "Phường Gò Vấp", "cityId": "12", "city": "TP.HCM"}}
    args = search(c("rent.monthly_amount", "approx", "5000000", "preference")).arguments
    update = normalize("5 triệu thì sao", args, CAT, previous, TODAY)
    rent_constraints = [item for item in update["constraints"] if item["field"] == "rent.monthly_amount"]
    assert len(rent_constraints) == 1
    assert rent_constraints[0]["op"] == "lte"
    assert rent_constraints[0]["value"] == "5000000"
    assert rent_constraints[0]["strength"] == "hard"


@pytest.mark.asyncio
async def test_approx_budget_sorts_closest_first_and_moves_far_overpriced_to_same_area_links():
    ids = IDS[:4]
    assistant = make_assistant(
        search(c("rent.monthly_amount", "approx", "5000000", "preference"), ward="Gò Vấp", city="HCM"),
        ids=ids,
    )
    assistant.tools.details = {
        ids[0]: room(ids[0], title="Căn hộ 10 triệu", pricing={"amount": 10000000, "currency": "VND", "unit": "MONTH"}),
        ids[1]: room(ids[1], title="Phòng trọ 5.3 triệu", pricing={"amount": 5300000, "currency": "VND", "unit": "ROOM_MONTH"}),
        ids[2]: room(ids[2], title="Căn hộ 11 triệu", pricing={"amount": 11000000, "currency": "VND", "unit": "MONTH"}),
        ids[3]: room(ids[3], title="Phòng trọ 5.65 triệu", pricing={"amount": 5650000, "currency": "VND", "unit": "ROOM_MONTH"}),
    }
    result = await assistant.try_answer("Tìm chỗ ở khoảng 5 triệu tại Phường Gò Vấp HCM", [], "approx-split")
    assert result.listing_ids == [ids[1], ids[3]]
    assert "Phòng trọ 5.3 triệu" in result.answer
    assert "Phòng trọ 5.65 triệu" in result.answer
    assert "**Các tin khác cùng khu vực (chưa đáp ứng đủ tiêu chí):**" in result.answer
    assert f"[Căn hộ 10 triệu](/rent/{ids[0]})" in result.answer
    assert f"[Căn hộ 11 triệu](/rent/{ids[2]})" in result.answer
    assert "‘—’" not in result.answer


@pytest.mark.asyncio
async def test_remaining_matches_render_direct_links_instead_of_xem_them_prompt():
    ids = IDS[:5]
    assistant = make_assistant(search(ward="Gò Vấp", city="HCM"), ids=ids)
    for idx, identifier in enumerate(ids, 1):
        assistant.tools.details[identifier] = room(identifier, title=f"Phòng số {idx}")
    assistant.tools.extra_listings = AsyncMock(return_value=[assistant.tools.details[ids[4]]])
    result = await assistant.try_answer("Tìm phòng ở Phường Gò Vấp HCM", [], "extra-links")
    assert result.listing_ids == ids[:4]
    assert "**Các tin khác trong danh sách:**" in result.answer
    assert f"[Phòng số 5](/rent/{ids[4]})" in result.answer
    assert "Nói “xem thêm” để xem tiếp" not in result.answer


@pytest.mark.asyncio
async def test_filtered_search_with_no_extra_matches_shows_same_area_non_matching_links():
    ids = IDS[:3]
    assistant = make_assistant(
        search(c("rent.monthly_amount", "lte", "5000000"), ward="Gò Vấp", city="HCM"),
        ids=ids[:1],
    )
    assistant.tools.details[ids[0]] = room(ids[0], title="Phòng 4.8 triệu", pricing={"amount": 4800000, "currency": "VND", "unit": "ROOM_MONTH"})
    other = [
        room(ids[1], title="Phòng 5.3 triệu", pricing={"amount": 5300000, "currency": "VND", "unit": "ROOM_MONTH"}),
        room(ids[2], title="Căn hộ 10 triệu", pricing={"amount": 10000000, "currency": "VND", "unit": "MONTH"}),
    ]
    assistant.tools.extra_listings = AsyncMock(return_value=other)
    result = await assistant.try_answer("Tìm phòng ở Phường Gò Vấp HCM tối đa 5 triệu", [], "same-area")
    assert result.listing_ids == [ids[0]]
    assert "**Các tin khác cùng khu vực (chưa đáp ứng đủ tiêu chí):**" in result.answer
    assert f"[Phòng 5.3 triệu](/rent/{ids[1]})" in result.answer
    assert f"[Căn hộ 10 triệu](/rent/{ids[2]})" in result.answer


@pytest.mark.parametrize("ceiling,expected", [
    ("3000000", "1000000"),
    ("5000000", "1000000"),
    ("7500000", "2000000"),
    ("10000000", "2000000"),
    ("15000000", "3000000"),
    ("20000000", "3000000"),
    ("25000000", "5000000"),
])
def test_tiered_boundary_allowance_scales_by_budget_bracket(ceiling, expected):
    from decimal import Decimal
    from homespace_ai.application.listing_value_advice import max_extra_monthly
    assert max_extra_monthly(Decimal(ceiling)) == Decimal(expected)


def test_boundary_turn_retriggers_when_budget_changes_in_same_area():
    base = rs.empty_state() | {
        "location": {"wardId": "24588", "ward": "Phường Gò Vấp", "cityId": "12", "city": "TP.HCM"},
        "constraints": [c("rent.monthly_amount", "lte", "6000000")],
    }
    base["boundaryArea"] = rs.boundary_area(base)
    same = rs.empty_state() | {
        "location": base["location"],
        "constraints": [c("rent.monthly_amount", "lte", "6000000")],
    }
    changed_budget = rs.empty_state() | {
        "location": base["location"],
        "constraints": [c("rent.monthly_amount", "lte", "5000000")],
    }
    assert rs.boundary_turn(base, same, more=False, within=False) is False
    assert rs.boundary_turn(base, changed_budget, more=False, within=False) is True


@pytest.mark.asyncio
async def test_expand_boundary_candidates_uses_tiered_range_without_dropping_other_filters():
    from homespace_ai.tools.listings import ListingTools
    tool = ListingTools(AsyncMock(), None, 20)
    tool.search_v2 = AsyncMock(return_value={"listingIds": [IDS[4], IDS[5]], "total": 2, "unknownTotal": 0, "evidence": []})
    search_payload = {
        "version": 2,
        "where": {"all": [
            {"field": "ward_id", "op": "eq", "value": "24588"},
            {"field": "rent.monthly_amount", "op": "lte", "value": "5000000"},
        ]},
        "limit": 4,
    }
    boundary = {"budgetField": "rent.monthly_amount", "budgetCeiling": 5000000, "maxExtraMonthly": 500000, "candidateIds": [IDS[4]]}
    expanded = await tool.expand_boundary_candidates(search_payload, boundary, IDS[:2], [IDS[3]])
    assert expanded["maxExtraMonthly"] == 1000000
    assert expanded["candidateIds"] == [IDS[4], IDS[5]]
    sent = tool.search_v2.call_args.args[0]
    assert {"field": "ward_id", "op": "eq", "value": "24588"} in sent["where"]["all"]
    assert {"field": "rent.monthly_amount", "op": "gt", "value": "5000000"} in sent["where"]["all"]
    assert {"field": "rent.monthly_amount", "op": "lte", "value": "6000000"} in sent["where"]["all"]


def test_new_search_resets_when_fresh_request_has_leading_context_clause():
    previous = rs.empty_state() | {
        "location": {"cityId": "12", "city": "Thành phố Hồ Chí Minh"},
        "constraints": [c("policy.petPolicy.value", "eq", "ALLOWED")],
    }
    assert rs.new_search("Mình ở một mình, tìm phòng trọ ở phường Gò Vấp, TP.HCM dưới 5 triệu có bảo vệ 24/7", previous) is True
    assert rs.new_search("Hai vợ chồng, cần tìm nhà 6 triệu ở phường Gò Vấp, TP.HCM", previous) is True
    assert rs.new_search("Mình ở một mình, cần phòng rộng hơn", previous) is False
    assert rs.new_search("Tìm thêm phòng ở phường Gò Vấp", previous) is False


def test_no_pets_reply_clears_existing_pet_policy_instead_of_adding_not_equal_filter():
    previous = rs.empty_state() | {
        "location": {"wardId": "24588", "ward": "Phường Gò Vấp", "cityId": "12", "city": "TP.HCM"},
        "constraints": [c("policy.petPolicy.value", "ne", "ALLOWED")],
    }
    args = search(c("policy.petPolicy.value", "ne", "ALLOWED")).arguments
    update = normalize("không nuôi thú cưng", args, CAT, previous, TODAY)
    assert not any(item["field"].startswith("policy.") for item in update["constraints"])
    assert "policy.petPolicy.value" in update["removeFields"]
    merged = rs.merge(previous, update, "không nuôi thú cưng")
    assert not any(item["field"].startswith("policy.") for item in merged["constraints"])


@pytest.mark.asyncio
async def test_no_results_shows_tiered_above_budget_reference_links_without_relaxing_state():
    assistant = make_assistant(
        search(c("category", "eq", "ROOM"), c("rent.monthly_amount", "lt", "5000000"),
               c("amenity.SECURITY_24_7", "eq", "true"), ward="Gò Vấp", city="HCM"),
        ids=[],
    )
    near_room = room(IDS[0], title="Phòng trọ 5.3 triệu", pricing={"amount": 5300000, "currency": "VND", "unit": "ROOM_MONTH"})
    assistant.tools.extra_listings = AsyncMock(return_value=[near_room])
    result = await assistant.try_answer("Mình ở một mình, tìm phòng trọ ở phường Gò Vấp, TP.HCM dưới 5 triệu có bảo vệ 24/7", [], "empty-ref")
    assert result.status == "NO_RESULTS" and not result.listing_ids
    assert "Mình không tự nới điều kiện" in result.answer
    assert "nhỉnh ngân sách thêm một chút" in result.answer
    assert "tối đa +1 triệu" not in result.answer
    assert f"[Phòng trọ 5.3 triệu](/rent/{IDS[0]})" in result.answer


@pytest.mark.asyncio
async def test_no_results_falls_back_to_nearby_wards_in_same_city_when_ward_has_none():
    assistant = make_assistant(
        search(c("category", "eq", "ROOM"), c("rent.monthly_amount", "lt", "5000000"), ward="Gò Vấp", city="HCM"),
        ids=[],
    )
    nearby_ward_room = room(IDS[1], title="Phòng trọ An Nhơn 4.5 triệu", pricing={"amount": 4500000, "currency": "VND", "unit": "ROOM_MONTH"})
    assistant.tools.extra_listings = AsyncMock(side_effect=[[], [nearby_ward_room]])
    result = await assistant.try_answer("Tìm phòng trọ ở phường Gò Vấp, TP.HCM dưới 5 triệu", [], "nearby-ward")
    assert result.status == "NO_RESULTS"
    assert "khu vực lân cận cùng thành phố" in result.answer
    assert f"[Phòng trọ An Nhơn 4.5 triệu](/rent/{IDS[1]})" in result.answer


def test_mixed_listing_and_procedural_question_is_detected_without_catching_listing_deposit_table_queries():
    from homespace_ai.api.v1.agent_ask import has_procedural_part, _extract_procedural_clause
    mixed = "Tìm phòng ở Gò Vấp dưới 6 triệu, sẵn cho hỏi thuê trên HomeSpace đặt cọc với ký hợp đồng thế nào?"
    assert has_procedural_part(mixed) is True
    assert "HomeSpace" in _extract_procedural_clause(mixed)
    assert "Gò Vấp" not in _extract_procedural_clause(mixed)
    assert has_procedural_part("lập bảng tiền cọc, thanh toán của 2 phòng này") is False
    assert has_procedural_part("thanh toán và tiền cọc của các phòng này thế nào") is False
    assert has_procedural_part("Tìm phòng ở Gò Vấp dưới 6 triệu") is False


def test_contextual_table_rows_surface_access_hours_security_and_overnight_policy_directly():
    from homespace_ai.application.listing_table import listing_table
    from homespace_ai.application.renter_consultation import validate
    sample = room(
        IDS[0],
        roomDetail={"maxOccupants": 2, "restroomType": "PRIVATE", "accessHoursType": "FLEXIBLE", "furnishingStatus": "UNFURNISHED"},
        amenities=[{"code": "SECURITY_24_7", "name": "Bảo vệ 24/7"}, {"code": "CAMERA", "name": "Camera"}],
        policies=[{"code": "overnightGuestPolicy", "label": "Khách qua đêm", "value": "APPROVAL_REQUIRED"}],
    )
    late_table = listing_table([sample], [IDS[0]], context_question="Mình hay đi làm về khuya tầm 11–12h đêm, tìm phòng ở An Nhơn")
    assert "| **★ Giờ ra vào** | **Tự do** |" in late_table
    assert "| **★ Bảo vệ 24/7** | **Có** |" in late_table
    assert "| **★ Camera** | **Có** |" in late_table
    assert late_table.index("Giờ ra vào") < late_table.index("Diện tích")

    guest_table = listing_table([sample], [IDS[0]], context_question="Cuối tuần bạn gái hay sang chơi ngủ lại, tìm phòng ở Gò Vấp")
    assert "| **★ Khách qua đêm** | **Cần chủ nhà đồng ý** |" in guest_table

    checked = validate(
        {"sourceQuotes": ["ngủ lại"], "note": "Nên lưu ý chính sách khách qua đêm.",
         "question": "Chính sách cho khách qua đêm có đáp ứng nhu cầu không?"},
        ["ngủ lại"],
    )
    assert checked is not None and checked["question"] is None


@pytest.mark.asyncio
async def test_excluded_street_does_not_become_positive_filter_and_filters_out_matching_listings():
    from homespace_ai.application.listing_street import excluded_street_mentions
    question = "Tìm phòng ở phường Gò Vấp, TP.HCM nhưng tránh đường Quang Trung ra"
    assert excluded_street_mentions(question) == ["Quang Trung"]
    update = normalize(question, search(c("street", "contains", "Quang Trung"), ward="Gò Vấp", city="HCM").arguments, CAT, None, TODAY)
    assert not any(item["field"] == "street" for item in update["constraints"])
    assert update["location"]["ward"] == "Phường Gò Vấp"

    assistant = make_assistant(search(ward="Gò Vấp", city="HCM"), ids=IDS[:2])
    assistant.tools.details = {
        IDS[0]: room(IDS[0], title="Phòng đường Quang Trung", address={"ward": "Phường Gò Vấp", "street": "Đường Quang Trung"}),
        IDS[1]: room(IDS[1], title="Phòng đường Phan Văn Trị", address={"ward": "Phường Gò Vấp", "street": "Đường Phan Văn Trị"}),
    }
    result = await assistant.try_answer(question, [], "exclude-street")
    assert result.listing_ids == [IDS[1]]
    assert "Phan Văn Trị" in result.answer and "Quang Trung" not in result.answer


def test_place_query_expands_common_vietnamese_abbreviations():
    from homespace_ai.tools.listings import place_query
    assert place_query("ĐH Văn Lang") == "Đại học Văn Lang"
    assert place_query("BV 175") == "Bệnh viện 175"
    assert place_query("KCN Tân Bình") == "Khu công nghiệp Tân Bình"


def test_colloquial_occupants_and_narrowing_followup_questions():
    from homespace_ai.application import renter_guidance as guidance
    from homespace_ai.application.renter_criteria import occupants

    assert occupants("Tụi mình 2 đứa với 1 bé mèo, tìm phòng ở TP.HCM") == 2

    broad_city = rs.empty_state() | {
        "location": {"cityId": "12", "city": "Thành phố Hồ Chí Minh"},
        "context": {"occupants": 2},
    }
    q_broad = guidance.followup_question(broad_city)
    assert q_broad and "Thành phố Hồ Chí Minh" in q_broad and "phường/khu vực cụ thể" in q_broad and "ngân sách" in q_broad

    ward_missing_budget = rs.empty_state() | {
        "location": {"wardId": "24588", "ward": "Phường Gò Vấp", "cityId": "12", "city": "Thành phố Hồ Chí Minh"},
        "context": {"occupants": 2},
    }
    q_ward = guidance.followup_question(ward_missing_budget)
    assert q_ward and "ngân sách" in q_ward and "loại hình" in q_ward

    complete = rs.empty_state() | {
        "location": {"wardId": "24588", "ward": "Phường Gò Vấp", "cityId": "12", "city": "Thành phố Hồ Chí Minh"},
        "context": {"occupants": 2},
        "constraints": [c("rent.monthly_amount", "lte", "6000000"), c("category", "eq", "ROOM")],
    }
    assert guidance.followup_question(complete) is None

    approx_complete = rs.empty_state() | {
        "location": {"wardId": "24076", "ward": "Phường Hạnh Thông", "cityId": "12", "city": "Thành phố Hồ Chí Minh"},
        "context": {"occupants": 3},
        "constraints": [c("rent.monthly_amount", "approx", "8000000", "preference"), c("category", "eq", "APARTMENT")],
    }
    assert guidance.followup_question(approx_complete) is None
    assert "và tầm ngân sách và" not in q_broad


def test_active_pet_policy_stays_highlighted_on_followup_turn_without_repeating_pet_words():
    from homespace_ai.application.listing_table import listing_table
    sample = room(
        IDS[0],
        policies=[{"code": "petPolicy", "label": "Nuôi thú cưng", "value": "ALLOWED"}],
    )
    table = listing_table(
        [sample], [IDS[0]],
        context_question="phường hạnh thông, 3 người ở",
        active_fields={"policy.petPolicy.value"},
    )
    assert "| **★ Nuôi thú cưng** | **Cho phép** |" in table
    dropped = listing_table(
        [sample], [IDS[0]],
        context_question="Thôi tăng lên 18 triệu, nhưng bỏ điều kiện nuôi mèo đi, tụi mình không nuôi nữa",
        active_fields={"category", "rent.monthly_amount"},
    )
    assert "Nuôi thú cưng" not in dropped


def test_multi_street_exclusion_excludes_both_streets_without_keeping_second_as_positive_filter():
    from homespace_ai.application.listing_street import excluded_street_mentions
    q = "Tìm phòng trọ hoặc căn hộ ở phường Gò Vấp, TP.HCM, giá từ 4 đến 7 triệu, nhưng tránh đường Quang Trung và đường Nguyễn Oanh ra"
    assert excluded_street_mentions(q) == ["Quang Trung", "Nguyễn Oanh"]
    update = normalize(q, search(c("street", "contains", "Nguyễn Oanh"), ward="Gò Vấp", city="HCM").arguments, CAT, None, TODAY)
    assert not any(item["field"] == "street" for item in update["constraints"])


@pytest.mark.asyncio
async def test_followup_search_with_identical_single_room_uses_compact_link_instead_of_repeating_table():
    assistant = make_assistant(
        search(c("category", "eq", "ROOM"), c("rent.monthly_amount", "lt", "4000000"), ward="Gò Vấp", city="HCM"),
        ids=IDS[:1],
    )
    assistant.tools.details[IDS[0]] = room(
        IDS[0],
        title="DEMO Phòng trọ 30 m²",
        pricing={"amount": 3900000, "currency": "VND", "unit": "ROOM_MONTH"},
        areaM2=30,
        roomDetail={"maxOccupants": 3, "maxVehicles": 2, "parkingPolicy": "FREE", "restroomType": "PRIVATE"},
    )
    chat = Conversation(assistant)
    first = await chat.ask("Tìm phòng trọ phường Gò Vấp HCM dưới 4 triệu cho 3 người")
    assert "| Tiêu chí |" in first.answer

    assistant.planner.plan_result = search(c("room.max_vehicles", "gte", "2"), context={"motorbikes": 2})
    second = await chat.ask("Mình đi 2 xe máy.")
    assert second.listing_ids == IDS[:1]
    assert "| Tiêu chí |" not in second.answer
    assert "Bấm tên hoặc ảnh" not in second.answer
    assert f"[DEMO Phòng trọ 30 m²](/rent/{IDS[0]})" in second.answer
    assert "vẫn khớp đủ tiêu chí mới" in second.answer
    assert "Gửi xe máy: Tối đa 2 xe; không thu phí riêng" in second.answer


@pytest.mark.asyncio
async def test_followup_search_renders_links_for_small_changes_and_table_only_for_substantial_changes():
    assistant = make_assistant(search(c("category", "eq", "ROOM"), ward="Gò Vấp", city="HCM"), ids=IDS[:4])
    for idx, identifier in enumerate(IDS[:7], 1):
        assistant.tools.details[identifier] = room(
            identifier,
            title=f"Phòng số {idx}",
            roomDetail={"maxOccupants": 3, "maxVehicles": 2, "parkingPolicy": "FREE", "restroomType": "PRIVATE", "furnishingStatus": "BASIC"},
        )
    chat = Conversation(assistant)
    first = await chat.ask("Tìm phòng trọ phường Gò Vấp HCM dưới 4 triệu")
    assert "| Tiêu chí |" in first.answer and first.listing_ids == IDS[:4]

    # Narrowed subset (4 -> 2 same rooms): compact links, no table.
    assistant.tools.ids = IDS[:2]
    assistant.planner.plan_result = search(c("room.max_vehicles", "gte", "2"))
    narrowed = await chat.ask("Mình đi 2 xe máy")
    assert "| Tiêu chí |" not in narrowed.answer and narrowed.listing_ids == IDS[:2]
    assert "Trong các tin vừa xem, còn **2 phòng trọ**" in narrowed.answer
    assert f"[Phòng số 1](/rent/{IDS[0]})" in narrowed.answer and f"[Phòng số 2](/rent/{IDS[1]})" in narrowed.answer

    # Small swap (2 same + 1 new room = 33% new): compact links with (mới) badge, no table.
    assistant.tools.ids = [IDS[0], IDS[1], IDS[4]]
    assistant.planner.plan_result = search(c("rent.monthly_amount", "lte", "4500000"))
    small_swap = await chat.ask("Tăng ngân sách lên 4,5 triệu")
    assert "| Tiêu chí |" not in small_swap.answer and small_swap.listing_ids == [IDS[0], IDS[1], IDS[4]]
    assert "(mới)" in small_swap.answer and f"[Phòng số 5](/rent/{IDS[4]})" in small_swap.answer

    # Substantial change (1 same + 3 new rooms = 75% new): full comparison table again.
    assistant.tools.ids = [IDS[0], IDS[4], IDS[5], IDS[6]]
    assistant.planner.plan_result = search(c("rent.monthly_amount", "lte", "6000000"))
    big_change = await chat.ask("Tăng ngân sách lên 6 triệu")
    assert "| Tiêu chí |" in big_change.answer and big_change.listing_ids == [IDS[0], IDS[4], IDS[5], IDS[6]]

    # Explicit table request on unchanged follow-up still renders the comparison table.
    assistant.planner.plan_result = search(c("room.restroom_type", "eq", "PRIVATE"))
    explicit = await chat.ask("Lọc WC riêng rồi lập bảng so sánh")
    assert "| Tiêu chí |" in explicit.answer


@pytest.mark.asyncio
async def test_excluded_streets_are_not_leaked_into_extra_matches_or_total_count_and_single_room_skips_main_advice():
    question = "Tìm phòng trọ hoặc căn hộ ở phường Gò Vấp, TP.HCM, giá từ 4 đến 7 triệu, nhưng tránh đường Quang Trung và đường Nguyễn Oanh ra"
    assistant = make_assistant(search(ward="Gò Vấp", city="HCM"), ids=IDS[:3])
    assistant.tools.details = {
        IDS[0]: room(IDS[0], title="DEMO Phòng trọ 30 m² tại Đường Phan Văn Trị, Phường Gò Vấp",
                     address={"ward": "Phường Gò Vấp", "street": "Đường Phan Văn Trị"}),
        IDS[1]: room(IDS[1], title="DEMO Phòng trọ 30 m² tại Đường Nguyễn Oanh, Phường Gò Vấp",
                     address={"ward": "Phường Gò Vấp", "street": "Đường Nguyễn Oanh"}),
        IDS[2]: room(IDS[2], title="Phòng dịch vụ đầy đủ nội thất tại Gò Vấp",
                     address={"ward": "Phường Gò Vấp", "street": "Nguyễn Oanh"}),
    }
    assistant.tools.extra_listings = AsyncMock(return_value=[assistant.tools.details[IDS[1]], assistant.tools.details[IDS[2]]])
    result = await assistant.try_answer(question, [], "exclude-no-leak")
    assert result.listing_ids == [IDS[0]]
    assert "Mình tìm thấy **1 phòng trọ**" in result.answer
    assert "Nguyễn Oanh" not in result.answer
    assert "Quang Trung" not in result.answer
    assert "Phòng dịch vụ đầy đủ nội thất" not in result.answer
    assert "Các tin khác trong danh sách" not in result.answer
    assert "Mình gợi ý bạn cân nhắc" not in result.answer
    assert result.listing_context["hasMore"] is False











