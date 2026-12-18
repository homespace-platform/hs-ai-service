from datetime import date
from unittest.mock import AsyncMock

import pytest

from homespace_ai.application.listing_catalog import SearchCatalog
from homespace_ai.application.renter_criteria import normalize
from homespace_ai.application import renter_search_state as rs


def _sample_catalog() -> SearchCatalog:
    return SearchCatalog(
        {
            "version": 2,
            "fields": [
                {
                    "code": "category",
                    "kind": "ENUM",
                    "operators": ["eq", "in"],
                    "categories": [],
                    "values": [
                        {"code": "ROOM", "label": "Phòng trọ"},
                        {"code": "HOUSE", "label": "Nhà nguyên căn"},
                        {"code": "APARTMENT", "label": "Căn hộ"},
                    ],
                    "label": "Loại hình",
                }
            ],
            "sorts": ["newest", "target_distance"],
            "nearbyKinds": [
                {"code": "UNIVERSITY", "label": "Cao đẳng/Đại học", "group": "EDUCATION"},
                {"code": "SUPERMARKET", "label": "Siêu thị", "group": "SHOPPING"},
                {"code": "HOSPITAL", "label": "Bệnh viện", "group": "HEALTHCARE"},
            ],
        }
    )


def test_drops_redundant_nearby_university_when_place_is_a_named_university():
    catalog = _sample_catalog()
    update = normalize(
        "tìm phòng trọ ở gần trường đại học công nghiệp tphcm",
        {
            "constraints": [{"field": "category", "op": "eq", "value": "ROOM", "strength": "hard"}],
            "place": {"query": "Đại Học Công Nghiệp Thành Phố Hồ Chí Minh", "radiusMeters": 2000},
            "nearby": [{"kind": "UNIVERSITY", "radiusMeters": 2000}],
        },
        catalog,
        None,
        date(2026, 12, 17),
    )
    assert update["placeQuery"] == "Đại Học Công Nghiệp Thành Phố Hồ Chí Minh"
    assert update["nearby"] == []


def test_keeps_separate_nearby_kind_alongside_named_university():
    catalog = _sample_catalog()
    update = normalize(
        "tìm phòng trọ gần đại học công nghiệp tphcm và gần siêu thị",
        {
            "constraints": [{"field": "category", "op": "eq", "value": "ROOM", "strength": "hard"}],
            "place": {"query": "Đại Học Công Nghiệp Thành Phố Hồ Chí Minh", "radiusMeters": 2000},
            "nearby": [
                {"kind": "UNIVERSITY", "radiusMeters": 2000},
                {"kind": "SUPERMARKET", "radiusMeters": 2000},
            ],
        },
        catalog,
        None,
        date(2026, 12, 17),
    )
    assert update["placeQuery"] == "Đại Học Công Nghiệp Thành Phố Hồ Chí Minh"
    assert update["nearby"] == [{"kind": "SUPERMARKET", "group": None, "radiusMeters": 2000}]


@pytest.mark.asyncio
async def test_empty_target_search_widens_radius_to_5km_before_city_fallback():
    from homespace_ai.application.use_cases.listing_ask import ListingAsk

    assistant = ListingAsk.__new__(ListingAsk)
    wider_room = {
        "id": "11111111-1111-1111-1111-111111111111",
        "title": "Phòng trọ gần ĐH Công Nghiệp 3.2 triệu",
        "pricing": {"amount": 3200000, "currency": "VND", "unit": "ROOM_MONTH"},
        "areaSqm": 22,
    }
    assistant.tools = type("Tools", (), {})()
    assistant.tools.extra_listings = AsyncMock(return_value=[wider_room])

    criteria = rs.empty_state() | {
        "constraints": [{"field": "category", "op": "eq", "value": "ROOM", "strength": "hard"}],
        "location": {"cityId": "79", "city": "Thành phố Hồ Chí Minh"},
        "target": {
            "placeId": "22222222-2222-2222-2222-222222222222",
            "name": "Đại Học Công Nghiệp Thành Phố Hồ Chí Minh",
            "radiusMeters": 2000,
        },
    }
    payload = rs.core_request(criteria, limit=6)
    ref_block = await assistant._empty_reference_links(criteria, payload)

    assert "trong bán kính 5 km" in ref_block
    assert "Đại Học Công Nghiệp Thành Phố Hồ Chí Minh" in ref_block
    assert "Phòng trọ gần ĐH Công Nghiệp 3.2 triệu" in ref_block
    sent_payload = assistant.tools.extra_listings.await_args_list[0].args[0]
    assert sent_payload["nearbyAll"] == [
        {"placeId": "22222222-2222-2222-2222-222222222222", "radiusMeters": 5000}
    ]
    assert sent_payload["sort"] == "target_distance"


def test_short_category_followup_switches_from_apartment_to_house_and_room():
    catalog = _sample_catalog()
    prev = rs.empty_state() | {
        "constraints": [{"field": "category", "op": "eq", "value": "APARTMENT", "strength": "hard"}],
        "target": {
            "placeId": "22222222-2222-2222-2222-222222222222",
            "name": "Đại Học Công Nghiệp Thành Phố Hồ Chí Minh",
            "radiusMeters": 2000,
        },
    }
    update_house = normalize("nhà thì sao", {}, catalog, prev, date(2026, 12, 17))
    merged_house = rs.merge(prev, update_house, "nhà thì sao")
    assert rs.categories(merged_house) == {"HOUSE"}
    assert merged_house["target"]["placeId"] == "22222222-2222-2222-2222-222222222222"

    update_room = normalize("phòng thì sao?", {}, catalog, merged_house, date(2026, 12, 17))
    merged_room = rs.merge(merged_house, update_room, "phòng thì sao?")
    assert rs.categories(merged_room) == {"ROOM"}


@pytest.mark.asyncio
async def test_empty_target_search_explicitly_suggests_other_categories_when_requested_type_unavailable():
    from homespace_ai.application.use_cases.listing_ask import ListingAsk

    assistant = ListingAsk.__new__(ListingAsk)
    house_item = {
        "id": "33333333-3333-3333-3333-333333333333",
        "title": "Nhà 2 PN, 2 WC đường Hẻm 62/20 Huỳnh Khương An",
        "category": "HOUSE",
        "pricing": {"amount": 14900000, "currency": "VND", "unit": "ROOM_MONTH"},
        "areaSqm": 120,
    }
    assistant.tools = type("Tools", (), {})()
    assistant.tools.extra_listings = AsyncMock(side_effect=[[], [], [house_item]])

    criteria = rs.empty_state() | {
        "constraints": [{"field": "category", "op": "eq", "value": "APARTMENT", "strength": "hard"}],
        "location": {"cityId": "79", "city": "Thành phố Hồ Chí Minh"},
        "target": {
            "placeId": "22222222-2222-2222-2222-222222222222",
            "name": "Đại Học Công Nghiệp Thành Phố Hồ Chí Minh",
            "radiusMeters": 2000,
        },
    }
    payload = rs.core_request(criteria, limit=6)
    ref_block = await assistant._empty_reference_links(criteria, payload)

    assert "Hiện chưa có Căn hộ gần Đại Học Công Nghiệp Thành Phố Hồ Chí Minh" in ref_block
    assert "các loại hình khác (Nhà nguyên căn)" in ref_block
    assert "đổi sang tìm **Nhà nguyên căn**" in ref_block


def test_occupants_counts_speaker_plus_friends():
    from homespace_ai.application.renter_criteria import occupants

    assert occupants("tôi là sinh viên cần thuê nhà với 3 người bạn ở gần trường đại học công nghiệp tphcm") == 4
    assert occupants("mình ở cùng 2 bạn") == 3
    assert occupants("em và 1 người bạn muốn thuê phòng") == 2
    assert occupants("nhóm mình có 3 người") == 3
    assert occupants("tôi với 3 người bạn, tổng cộng là 4 người") == 4


def test_move_in_within_one_month_only_uses_upper_bound_never_excludes_earlier_available_rooms():
    from homespace_ai.application import renter_dates

    today = date(2026, 12, 18)
    assert renter_dates.resolve("1 tháng tới", today).move_in_by == date(2027, 1, 17)
    assert renter_dates.resolve("Trong vòng 1 tuần tới", today).move_in_by == date(2026, 12, 25)

    catalog = SearchCatalog(
        {
            "version": 2,
            "fields": [
                {"code": "available_from", "kind": "DATE", "operators": ["lte", "gte", "eq"], "categories": [], "label": "Ngày có thể dọn vào"}
            ],
            "sorts": ["newest"],
            "nearbyKinds": [],
        }
    )
    update = normalize(
        "1 tháng tới",
        {
            "constraints": [
                {"field": "available_from", "op": "gte", "value": "2026-12-18", "strength": "hard"},
                {"field": "available_from", "op": "lte", "value": "2027-01-18", "strength": "hard"},
            ]
        },
        catalog,
        None,
        today,
    )
    assert update["constraints"] == [
        {"field": "available_from", "op": "lte", "value": "2027-01-17", "strength": "hard"}
    ]


def test_internship_lease_months_parsed_and_table_shows_minimum_lease_months():
    from homespace_ai.application import renter_dates
    from homespace_ai.application.listing_table import listing_table

    parsed = renter_dates.resolve("tôi sắp đi thực tập khoảng 3 tháng ở phường hạnh thông nên cần tìm nhà cho thuê ít tháng", date(2026, 12, 18))
    assert parsed.lease_months == 3

    sample = {
        "id": "11111111-1111-1111-1111-111111111111",
        "title": "Phòng trọ ngắn hạn",
        "category": "ROOM",
        "pricing": {"amount": 4000000, "currency": "VND", "unit": "ROOM_MONTH", "minimumLeaseMonths": 3},
        "areaSqm": 25,
    }
    md = listing_table([sample], [sample["id"]], set())
    assert "| Thuê tối thiểu | 3 tháng |" in md
