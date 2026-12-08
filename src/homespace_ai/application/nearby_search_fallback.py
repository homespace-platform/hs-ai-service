"""Recheck the old shortlist as explicit alternatives to an empty nearby search."""
from copy import deepcopy
from math import isfinite

from fastapi import HTTPException

from homespace_ai.application import renter_search_state as rs
from homespace_ai.application.listing_table import listing_table, _cell
from homespace_ai.application.use_cases.ask_use_cases import AskResult
from homespace_ai.tools.listings import ListingToolError


async def alternatives(assistant, request_id, criteria, persist, scope):
    target = criteria.get("target")
    if not scope or not target:
        return None
    # Relax proximity only for this comparison, never in the customer's saved search.
    comparison = deepcopy(criteria)
    comparison.update(target=None, nearby=[])
    if comparison.get("sort") == "target_distance":
        comparison["sort"] = None
    try:
        result = await assistant.tools.search_v2(rs.core_request(comparison, limit=min(20, len(scope)), scope_ids=scope[:20]))
        ids = [identifier for identifier in scope if identifier in result["listingIds"]]
        if not ids:
            return None
        listings, _ = await assistant._details(ids, request_id)
        if not listings:
            return None
        ids = [item["id"] for item in listings]
        distances = {}
        try:
            evidence = await assistant.tools.nearby(ids, target["radiusMeters"], ["TRANSPORT"], target["placeId"])
            for summary in evidence["summaries"]:
                point = summary.get("target") or {}
                meters = point.get("distanceMeters")
                if (summary.get("enabled") and point.get("placeId") == target["placeId"]
                        and isinstance(meters, (int, float)) and not isinstance(meters, bool)
                        and isfinite(meters) and meters >= 0):
                    distances[summary["listingId"]] = meters
        except (ListingToolError, HTTPException, ValueError, TypeError, KeyError):
            pass
        radius = f"{target['radiusMeters']/1000:g}".replace('.', ',')
        text = f"Mình chưa tìm được tin đáp ứng đủ yêu cầu quanh **{_cell(target['name'])}** trong {radius} km. "
        text += "Bạn vẫn có thể cân nhắc các tin vừa xem dưới đây: các điều kiện về nhà được kiểm tra lại, còn yêu cầu gần địa điểm/tiện ích chưa được đáp ứng đầy đủ."
        text += "\n\n" + listing_table(listings, scope, set())
        text += "\n\n**Khoảng cách tới địa điểm đã chọn** (đường chim bay, không phải quãng đường đi):\n"
        for item in listings:
            meters = distances.get(item["id"])
            distance = f"{meters/1000:.2f} km".replace('.', ',') if meters is not None else "chưa xác minh được khoảng cách"
            note = " (ngoài bán kính yêu cầu)" if meters is not None and meters > target["radiusMeters"] else ""
            text += f"\n- Tin {scope.index(item['id'])+1}: {distance}{note}."
        text += "\n\nĐây là phương án để cân nhắc thêm; mình vẫn giữ yêu cầu tìm kiếm bạn đã chọn."
        state = deepcopy(persist)
        state["pending"] = None
        return AskResult(answer=text, status="ANSWERED", citations=[], request_id=request_id,
                         listing_ids=ids, listing_context=assistant.context(ids, state), data_sources=["CORE_NEARBY"])
    except (ListingToolError, HTTPException, ValueError, TypeError, KeyError) as error:
        assistant._log_failure(request_id, "nearby_alternatives", error)
        return None
