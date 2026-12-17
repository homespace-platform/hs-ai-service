"""Native provider tool calling for public listing lookup (contract v2); never generates SQL.

The model proposes one structured step. Application code validates it against the Core catalog,
merges it into the renter's stored criteria and Core compiles the query.
"""

import json
import re
from copy import deepcopy
from dataclasses import dataclass
from datetime import date
from typing import Any
from uuid import UUID

from homespace_ai.application.listing_catalog import SearchCatalog
from homespace_ai.application.listing_context import current_scope, History
from homespace_ai.application.listing_limits import max_results
from homespace_ai.clients.generative import GenerationUnavailableError, OpenAIResponsesClient
from homespace_ai.core.business_properties import nearby_default_radius_m
from homespace_ai.core.config import Settings

PLANNER_VERSION = 2
MISSING = ["LOCATION", "TARGET", "BUDGET", "CATEGORY", "CONFLICT", "DATE", "OCCUPANTS", "CONTEXT", "OTHER"]
AREA_CATEGORIES = ["ROOM", "APARTMENT", "HOUSE"]
NEARBY_GROUPS = ["EDUCATION", "HEALTHCARE", "SHOPPING", "FOOD_DRINK", "FINANCE", "TRANSPORT", "RECREATION", "SPORTS"]
_UUID = re.compile(r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b")


@dataclass(frozen=True)
class ToolPlan:
    name: str
    arguments: dict[str, Any]


def _nullable(schema: dict[str, Any]) -> dict[str, Any]:
    result = deepcopy(schema)
    kind = result.get("type")
    result["type"] = [kind, "null"] if isinstance(kind, str) else [*kind, "null"]
    if "enum" in result:
        result["enum"] = [*result["enum"], None]
    return result


def _object(properties: dict[str, Any]) -> dict[str, Any]:
    return {"type": "object", "properties": properties, "required": list(properties), "additionalProperties": False}


def _constraint_schema(catalog: SearchCatalog) -> dict[str, Any]:
    return _object({
        "field": {"type": "string", "enum": catalog.searchable()},
        "op": {"type": "string", "enum": ["eq", "ne", "gt", "gte", "lt", "lte", "contains", "in", "approx"]},
        "value": {"type": "string", "maxLength": 160, "description": "Single value; for in use values. Money in VND digits."},
        "values": _nullable({"type": "array", "items": {"type": "string", "maxLength": 60}, "maxItems": 20}),
        "strength": {"type": "string", "enum": ["hard", "preference"]},
    })


def search_parameters(catalog: SearchCatalog, cap: int) -> dict[str, Any]:
    constraint = _constraint_schema(catalog)
    kinds = [k["code"] for k in catalog.kinds]
    return _object({
        "constraints": {"type": "array", "items": constraint, "maxItems": 24},
        "alternatives": {"type": "array", "maxItems": 4, "items": _object({
            "constraints": {"type": "array", "items": constraint, "maxItems": 10}})},
        "location": _object({"ward": _nullable({"type": "string", "maxLength": 120}),
                             "city": _nullable({"type": "string", "maxLength": 120})}),
        "nationwide": {"type": "boolean"},
        "place": _object({"query": _nullable({"type": "string", "maxLength": 160}),
                          "radiusMeters": _nullable({"type": "integer", "minimum": 100, "maximum": 5000})}),
        "nearby": {"type": "array", "maxItems": 2, "items": _object({
            "kind": _nullable({"type": "string", "enum": kinds or ["NONE"]}),
            "group": _nullable({"type": "string", "enum": NEARBY_GROUPS}),
            "radiusMeters": _nullable({"type": "integer", "minimum": 100, "maximum": 5000})})},
        "context": _object({key: _nullable({"type": "integer", "minimum": 0, "maximum": 10000})
                            for key in ("occupants", "motorbikes", "cars", "electricityKwh", "waterM3")}),
        "sort": _nullable({"type": "string", "enum": catalog.sorts}),
        "limit": _nullable({"type": "integer", "minimum": 1, "maximum": cap}),
        "keyword": _nullable({"type": "string", "maxLength": 160}),
        "removeFields": {"type": "array", "items": {"type": "string", "maxLength": 120}, "maxItems": 20},
        "moreResults": {"type": "boolean"},
        "withinDisplayed": {"type": "boolean"},
        "boundaryAdvice": _nullable({"type": "string", "enum": ["AUTO", "ALLOW", "DENY"],
            "description": "Only when this message changes willingness to see optional above-budget suggestions. Null keeps the stored policy."}),
        "needs": {"type": "array", "maxItems": 6, "items": {"type": "string", "maxLength": 220},
                  "description": "Exact short quotes of qualitative tenant needs from THIS message, e.g. prefers spacious, already owns furniture. Never invent numeric thresholds."},
        "futurePlans": {"type": "array", "maxItems": 4, "items": {"type": "string", "maxLength": 220},
                        "description": "Exact quotes of the renter's stated future household or living plans. Advice context only; never a current hard filter."},
        "renterProfile": {"type": "object", "additionalProperties": False,
                          "properties": {"persona": {"type": ["string", "null"], "enum": ["STUDENT", "WORKING", "FAMILY", "REMOTE", "OTHER", None]},
                                         "quote": {"type": ["string", "null"], "maxLength": 220},
                                         "adviceGroups": {"type": "array", "maxItems": 4, "items": {"type": "string", "enum": ["EDUCATION", "HEALTHCARE", "SHOPPING", "FOOD_DRINK", "FINANCE", "TRANSPORT", "RECREATION"]},
                                             "description": "Up to four relevant cached POI groups for consulting this renter's actual circumstances; not search filters or required nearby amenities."},
                                         "studyPlace": {"type": ["string", "null"], "maxLength": 160},
                                         "workPlace": {"type": ["string", "null"], "maxLength": 160}},
                          "required": ["persona", "quote", "adviceGroups", "studyPlace", "workPlace"]},
        "valuePriorities": {"type": "array", "maxItems": 6, "items": {"type": "object", "additionalProperties": False,
            "properties": {"field": {"type": "string", "maxLength": 120},
                           "direction": {"type": "string", "enum": ["HIGHER", "LOWER", "IGNORE"]},
                           "quote": {"type": "string", "maxLength": 220}}, "required": ["field", "direction", "quote"]},
            "description": "Qualitative value preferences only, using exact catalog field and exact quote. Prefer spacious: area_m2 HIGHER; furniture unimportant: room.furnishing_status IGNORE. Never a hard filter or numeric threshold."},
        "unsupported": {"type": "array", "maxItems": 6, "items": _object({
            "code": {"type": "string", "enum": [u["code"] for u in catalog.unsupported] or ["OTHER"]},
            "text": {"type": "string", "maxLength": 200}})},
    })


CLARIFY_PARAMETERS = _object({
    "missing": {"type": "array", "items": {"type": "string", "enum": MISSING}, "minItems": 1, "maxItems": 2},
    "question": {"type": "string", "maxLength": 400},
    "options": {"type": "array", "items": {"type": "string", "maxLength": 80}, "maxItems": 6},
})

DESCRIPTIONS = {
    "search_listings": "Search or refine current published listings with typed criteria. Core applies every hard criterion before LIMIT. Use withinDisplayed=true to filter only the displayed selection. Not for questions that only ask the price level of an area (use get_area_price_stats).",
    "ask_clarification": "Ask the customer for the one or two missing/ambiguous facts that change the result (area, exact campus, conflicting bounds, ambiguous date). Never a persona questionnaire. Never ask for a budget when the customer only asks the price level of an area.",
    "get_listing_detail": "Read all current public facts of ONE known displayed listing. Reading facts never changes search criteria.",
    "get_listing_details": "Read several known displayed listings to compare or recommend within that selection.",
    "get_area_price_stats": "Price level (typical, range, cheapest, most expensive) of ONE area computed by the app from current published listings. "
                            "Use ONLY when the customer asks how much rent is, the average, the range, the cheapest or most expensive in an area "
                            "(ward and/or city) for ROOM, APARTMENT or HOUSE, WITHOUT asking to find, show or recommend listings and WITHOUT giving a budget to search with. "
                            "ward/city exactly as written by the customer; null when not stated.",
    "get_listing_nearby_places": "Compare outside places around ALREADY DISPLAYED listings only. NOT a tool to find new rooms near a named landmark; that uses search_listings with place.query.",
}


def _instructions(catalog: SearchCatalog, settings: Settings, nearby_enabled: bool, today: date) -> str:
    kinds = "; ".join(f"{k['code']}={k.get('label', '')}" + (f" ({k['note']})" if k.get("note") else "") for k in catalog.kinds)
    unsupported = "; ".join(f"{u['code']}: {u.get('reason', '')}" for u in catalog.unsupported)
    cap = max_results(settings)
    rules = [
        "You plan ONE step for HomeSpace Vietnamese rental chat. Return at most one tool call.",
        f"TODAY={today.isoformat()} (request time, configured offset). Dates are YYYY-MM-DD.",
        "CURRENT_STATE holds the customer's confirmed criteria. Output only what this message adds or changes; "
        "anything you omit is KEPT. To drop a criterion put its field code (or location/target/keyword/nearby/context.<name>) in removeFields. "
        "'không cần thang máy' = removeFields amenity.ELEVATOR, never elevator=false. A complete new search with a new area starts "
        "from that message's criteria; a short change such as 'đổi sang đường Nguyễn Oanh' keeps compatible budget, occupants and amenities "
        "but removes the previous street, city/ward, target and area keyword. Never intersect two different streets.",
        "A short reply answers PENDING: fill exactly that slot (e.g. a ward name answers LOCATION) and keep all other criteria.",
        "Explicit conditions are hard. 'ưu tiên', 'nếu được', 'có thì tốt' are preference. 'khoảng/tầm X' is op=approx strength=preference, never a range.",
        "Qualitative needs such as 'ưu tiên phòng rộng', 'đã có giường tủ', 'nội thất không quan trọng' go to needs as exact customer quotes. "
        "Never invent area >=30 or force furnished/unfurnished to represent those phrases. needs persists on pagination. If the customer "
        "reverses an old qualitative need, removeFields=['needs'] and add only the remaining/current needs; do not let stale quotes override new hard criteria.",
        "Extract ALL explicit future circumstances as exact quotes into futurePlans, whatever the people, occupation or scenario; "
        "never limit this slot to babies or a fixed list. Preserve who/what changes and when. "
        "Keep current occupants separate from future household plans; do not infer the number/age/health of relatives. "
        "Use removeFields=['futurePlans'] only when the customer explicitly cancels that plan. A plan is advice context, not a hard constraint.",
        "Also encode explicit qualitative value priorities in valuePriorities with a real catalog field, HIGHER/LOWER/IGNORE and exact quote. "
        "For 'ưu tiên phòng rộng, nội thất không quan trọng': area_m2 HIGHER and room.furnishing_status IGNORE. These only guide optional value advice, "
        "never add numeric area constraints or require UNFURNISHED. Omitted priorities persist; reverse an old one by updating its direction or removing valuePriorities.",
        "Keep the original budget unchanged for search_listings, including pagination. The application may separately fetch a bounded "
        "boundary pool above that budget ceiling (tiered by budget range), then judge it against ALL displayed rooms and the tenant's needs. "
        "This optional pool is outside the main budget and never counts as main matches or changes CURRENT_STATE. Only genuinely worthwhile "
        "contextual advantages justify one text suggestion; a perk already available in a cheaper displayed room is not enough. "
        "boundaryAdvice=null keeps the previous policy; DENY for 'không thể tăng', 'không được vượt', budget at absolute limit, no suggestions, "
        "or only-cheapest/nearest objective. ALLOW only for an explicit willingness to consider spending more. Do not treat every ordinary "
        "'dưới/tối đa X' as DENY. 'Xem thêm' preserves policy and fetches the next main page WITHOUT another boundary lookup. Boundary is considered only on the first usable search or a changed ward/city, never for same-area budget/amenity refinements. "
        "Boundary comparison is application-managed: return search_listings normally, never emit find_value_opportunity. "
        "Use sort=newest by default unless the customer requested a different order; do not silently choose cheapest for a budget query.",
        "Budget: 'dưới X' lt, 'tối đa/không quá X' lte, 'trên X' gt, 'ít nhất/từ X trở lên' gte. Money in VND digits (3tr/3 củ = 3000000). "
        "Monthly rent uses rent.monthly_amount (per-person prices need context.occupants). 'Tổng chi phí mỗi tháng' uses cost.fixed_monthly_total "
        "with context occupants/motorbikes/cars; electricity/water usage only if the customer gave kWh/m³ (cost.estimated_monthly_total).",
        "A plain rental amount in 'cần tìm nhà 6 triệu' or a short budget refinement like '5 triệu thì sao' is a hard rent.monthly_amount lte budget (not approx). "
        "Never lose it because the message also describes a life plan or personal context. Salary/income is not rent.",
        "N people: context.occupants=N and occupancy.max_occupants gte N. Vehicles go to context. Bedrooms/people are never the result count.",
        "Category only when named: phòng trọ/nhà trọ=ROOM, căn hộ/chung cư/studio=APARTMENT, nhà nguyên căn=HOUSE. 'phòng/chỗ ở' or a persona adds no category. "
        "Several types: category in [...]; type-specific conditions go to alternatives, each with its own category.",
        "Same charge/furniture/policy predicates share one row in Core. 'Ít nhất 2 giường còn tốt' = furnishing.BED.handover_condition gte GOOD AND furnishing.BED.total_quantity gte 2.",
        "Elevator=amenity.ELEVATOR; private WC=room.restroom_type PRIVATE; free hours=room.access_hours_type FLEXIBLE; private balcony=room.balcony_type PRIVATE; "
        "gym in building=amenity.GYM, gym nearby is a nearby need. Pets: policy.petPolicy.value ALLOWED (APPROVAL_REQUIRED is not certain permission; 'có thể xin phép' may use in [ALLOWED, APPROVAL_REQUIRED]).",
        "Location: ward/city names exactly as said (no guessed codes); never the account address or the site header. "
        "Each slot contains ONE administrative name: 'phường An Nhơn, thành phố Hồ Chí Minh' means "
        "location.ward='Phường An Nhơn', location.city='Thành phố Hồ Chí Minh'; never put both names in ward. "
        "For a location clarification, a city-only reply completes the pending ward; keep all prior budget/occupant criteria. "
        "A street is NOT a ward/city: 'đường Phan Văn Trị' becomes field street, op contains, value 'Phan Văn Trị'. "
        "Only separately stated administrative names go in location. For 'Tìm phòng trọ đường Phan Văn Trị cho 3 người giá dưới 4 triệu', "
        "call search_listings with street contains Phan Văn Trị, category ROOM, occupancy.max_occupants gte 3, "
        "rent.monthly_amount lt 4000000 and context.occupants 3; leave location empty if no city/ward was stated. "
        "The application will search that street immediately even without a city, retaining the street. A short city reply or budget/count change "
        "must keep the street in CURRENT_STATE. Never pass a street as place.query or replace it with a broad keyword. "
        "For rental searches, collect ALL known criteria with search_listings even if location/budget/category/occupants are missing. "
        "The application searches immediately when it has a location; it asks for location only when no search area can be determined. "
        "Ask about optional needs after displaying matches, never before searching. Never invent a 'toàn quốc' search. "
        "Never invent category, budget or occupant count. A short reply answers the pending intake slot. Persona does not imply numeric requirements. "
        "Keep explicitly named school/workplace in renterProfile as exact customer text, not automatically a distance filter. Profile alone never implies cheap rent, children or a school. "
        "After a displayed shortlist, a renter-context/advice message (including 'tôi là sinh viên thì nên chọn phòng nào?', a night-shift nurse, retired renter, self-employed seller or a mixed study/work schedule) MUST use search_listings to COLLECT renterProfile and any explicitly changed needs/criteria, with withinDisplayed=true. Leave unchanged criteria empty/null, not copies of CURRENT_STATE; omit new numeric filters the customer did not give. The app detects an unchanged query and consults that SAME shortlist with cached Nearby, instead of searching globally. Do NOT use get_listing_details/get_listing_nearby_places alone for new personal context because those tools cannot update the profile. Plain fact/POI questions without new context still use the ordinary read tools. "
        "Recognize meaning beyond a fixed profession dictionary: STUDENT/WORKING/FAMILY/REMOTE are broad hints; OTHER covers other actual circumstances such as retirement. Preserve the exact informative self-description in quote, including a stated job, work schedule or combined situations. adviceGroups chooses up to four POI groups relevant to what was actually stated; these are advice context, NEVER hard search filters. A nurse need not work at the nearest hospital; a student need not study at any school we happen to find. Unknown priorities, exact school/workplace, children or mobility requirements must be asked, not invented. "
        "keyword is only an explicitly requested text predicate, never a renter's occupation or household description. renterProfile.persona requires an exact quote of the customer's actual renter context in THIS message; do not infer it from a generic search, someone else's example or a hypothetical. Application/admin/landlord permissions are not renter personas. "
        "Use ask_clarification for ambiguity you cannot represent, not merely missing basic search slots.",
        "Contradictory bounds in one message (e.g. từ 5 đến 4 triệu): output them exactly as said; never swap or drop.",
        "Reading a displayed listing ('phòng 2 có thang máy không?', 'phí xe phòng này') uses get_listing_detail and adds NO criteria. "
        "'Chỉ giữ phòng có thang máy' is a filter: search_listings withinDisplayed=true. 'Nếu thêm người thì sao' is hypothetical.",
        "Building amenities (WiFi, elevator, shared laundry, guards) are INSIDE the property and use listing details. "
        "'Các phòng trên có những tiện ích nào xung quanh?', 'xung quanh có gì?', 'gần đó có gì?' mean OUTSIDE POIs: "
        "get_listing_nearby_places for the existing selection, never get_listing_details. If 'tiện ích' alone is ambiguous, "
        "ask whether building facilities or surrounding places. Mixed questions require BOTH labeled sources, never call WiFi an external POI.",
        "'Xem thêm', '10 tin khác' = moreResults=true with unchanged criteria. Respect an explicit result count up to " + str(cap) + " via limit.",
        "'Quay lại', 'trang trước', 'xem lại nhóm trước' navigate previously displayed groups, NEVER moreResults=true or reset/remove criteria. The app handles plain navigation before tool planning; if a longer request ambiguously refers to an older question/area, clarify what to return to instead of pretending the search is exhausted.",
        "Quiet/safe/airy/travel time/flooding have no data: put them in unsupported, never invent numeric or boolean filters. Unsupported: " + unsupported,
        "'Mình không hút thuốc' describes the renter, not a house rule filter.",
        "'Giá phòng trọ ở phường X bao nhiêu/dao động/trung bình/rẻ nhất' asks an area price level: call get_area_price_stats, not search_listings or ask_clarification. "
        "'Tìm/cho xem/gợi ý phòng ... dưới X triệu' is a listing search: search_listings.",
        "Greetings, HomeSpace help, contracts, payments: no tool call. Never invent listing IDs, place IDs or coordinates.",
    ]
    if nearby_enabled:
        rules.append(
            "Finding rooms near a named school/hospital/workplace/campus ALWAYS uses search_listings with place.query, "
            "not get_listing_nearby_places. Core resolves it against stored POIs and inverts ONLY valid stored listing-to-POI links, "
            "then applies every listing criterion BEFORE count/order/LIMIT. Never expand to unlinked rooms just because their coordinates "
            "fall inside a geographic circle, and never ask to fetch more POIs for the chat. "
            "Keep the customer's city, branch/campus and supplied address in place.query, including a standalone place-name/address reply "
            "to pending TARGET. You may expand a standard abbreviation to its full name, but never invent its ID/coordinates or discard an address. "
            "No alias list is required for specific institutions. Ambiguous campuses must be clarified from Core candidates. "
            "A named target is already a location: do not also invent a ward/city or require an administrative location. "
            "When place.query names a specific school, hospital, supermarket, market, station or workplace, NEVER also add a redundant nearby.kind/nearby.group for that same place's category (e.g. do NOT add nearby.kind=university when place.query is already a university); only add nearby if the customer explicitly asked for an additional separate POI type. "
            "Preserve all prior criteria and target on 'xem thêm' or price/occupant refinements; do not replace the POI with a title keyword. "
            f"Default radius {settings.nearby_default_radius_m} m; honor an explicit radius up to 5000. 'Gần nhất' to that place = sort target_distance. "
            "Generic 'gần siêu thị/bệnh viện/trường đại học' uses nearby.kind (exact type, not the broad group): " + kinds +
            ". SPORTS/gym nearby is not collected: report unknown, never absent. Distances are straight-line; no travel time.")
    else:
        rules.append("Nearby/distance lookup is disabled: do not use place or nearby; say location evidence is unavailable.")
    return "\n".join(rules) + "\nFIELDS (code ; kind ; operators ; unit ; categories ; enum ; label):\n" + catalog.prompt_text()


def state_summary(state: dict[str, Any] | None, catalog: SearchCatalog | None = None) -> dict[str, Any]:
    if not state:
        return {}
    def label(c):
        return {"field": c["field"], "op": c["op"], "value": c["value"], "strength": c["strength"]}
    return {"constraints": [label(c) for c in state["constraints"]],
            "alternatives": [[label(c) for c in group] for group in state["alternatives"]],
            "location": state.get("location"), "nationwide": state.get("nationwide"),
            "target": {"name": state["target"]["name"], "radiusMeters": state["target"]["radiusMeters"]} if state.get("target") else None,
            "nearby": state.get("nearby"), "context": state.get("context"), "sort": state.get("sort"),
            "boundaryAdvice": state.get("boundaryAdvice", "AUTO"),
            "needs": state.get("needs") or [],
            "futurePlans": state.get("futurePlans") or [],
            "valuePriorities": state.get("valuePriorities") or [],
            "renterProfile": state.get("renterProfile") or {},
            "unsupported": [u["code"] for u in state.get("unsupported") or []],
            "pending": {"type": state["pending"]["type"], "question": state["pending"]["question"],
                        "candidates": [c["name"] + (" — " + c["address"] if c.get("address") else "") for c in state["pending"]["candidates"]]}
            if state.get("pending") else None}


class ListingToolPlanner:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def plan(self, question: str, history: History, catalog: SearchCatalog,
                   state: dict[str, Any] | None, today: date) -> ToolPlan | None:
        if self.settings.generation_provider != "openai":
            raise GenerationUnavailableError("Listing tool planning requires OpenAI.", retryable=False)
        nearby_enabled = bool(getattr(self.settings, "nearby_query_enabled", False))
        cap = max_results(self.settings)
        tools = [
            {"type": "function", "name": "search_listings", "description": DESCRIPTIONS["search_listings"],
             "parameters": search_parameters(catalog, cap), "strict": True},
            {"type": "function", "name": "ask_clarification", "description": DESCRIPTIONS["ask_clarification"],
             "parameters": CLARIFY_PARAMETERS, "strict": True},
            {"type": "function", "name": "get_listing_detail", "description": DESCRIPTIONS["get_listing_detail"],
             "parameters": _object({"listingId": {"type": "string"}}), "strict": True},
        ]
        tools.append({"type": "function", "name": "get_area_price_stats", "description": DESCRIPTIONS["get_area_price_stats"],
                      "parameters": _object({"category": {"type": "string", "enum": AREA_CATEGORIES},
                                             "ward": _nullable({"type": "string", "maxLength": 120}),
                                             "city": _nullable({"type": "string", "maxLength": 120})}), "strict": True})
        if cap >= 2:
            tools.append({"type": "function", "name": "get_listing_details", "description": DESCRIPTIONS["get_listing_details"],
                          "parameters": _object({"listingIds": {"type": "array", "items": {"type": "string"}, "minItems": 2, "maxItems": cap}}),
                          "strict": True})
        known_ids = sorted(set(current_scope(history)) | {value.lower() for value in _UUID.findall(question)})
        if nearby_enabled and known_ids and ((state or {}).get("pending") or {}).get("type") != "TARGET":
            tools.append({"type": "function", "name": "get_listing_nearby_places", "description": DESCRIPTIONS["get_listing_nearby_places"],
                          "parameters": _object({
                              "listingIds": {"type": "array", "items": {"type": "string", "enum": known_ids}, "minItems": 1, "maxItems": min(cap, 20)},
                              "radiusMeters": {"type": "integer", "minimum": 100, "maximum": 5000},
                              "groups": {"type": "array", "items": {"type": "string", "enum": NEARBY_GROUPS}},
                              "placeQuery": _nullable({"type": "string", "maxLength": 160})}), "strict": True})
        transport = OpenAIResponsesClient(self.settings)
        payload = transport.payload(self.settings.openai_tool_model, _instructions(catalog, self.settings, nearby_enabled, today),
                                    self._dialog(question, history, state, catalog), self.settings.openai_tool_max_output_tokens)
        payload.update({"tools": tools, "tool_choice": "auto", "parallel_tool_calls": False})
        data = await self._post(payload)
        if data.get("status") != "completed":
            raise GenerationUnavailableError("OpenAI did not complete tool planning.", retryable=False)
        try:
            output = data["output"]
            calls = [item for item in output if item.get("type") == "function_call"]
            if not calls:
                if any(part.get("type") == "refusal" for item in output for part in item.get("content", [])):
                    raise ValueError("Tool planner refused")
                text = " ".join(part.get("text", "") for item in output if item.get("type") == "message"
                                for part in item.get("content", []) if part.get("type") == "output_text").strip()
                return clarification_from_text(text)
            if len(calls) != 1:
                raise ValueError("Expected one tool call")
            emitted = "search_listings" if calls[0]["name"] == "find_listings_near_place" else calls[0]["name"]
            if emitted not in {tool["name"] for tool in tools}:
                raise ValueError("Tool is not available in this conversation state")
            return self._validated(calls[0]["name"], json.loads(calls[0]["arguments"]), question, history, nearby_enabled)
        except (KeyError, IndexError, TypeError, ValueError):
            raise GenerationUnavailableError("Malformed OpenAI tool call.", retryable=False) from None

    @staticmethod
    def _dialog(question: str, history: History, state: dict[str, Any] | None = None, catalog: SearchCatalog | None = None) -> str:
        scope = current_scope(history)
        lines = ["DISPLAYED_SELECTION (references only, NOT current facts): " + json.dumps(
                     [{"position": index, "listingId": value} for index, value in enumerate(scope, 1)]),
                 "CURRENT_STATE: " + json.dumps(state_summary(state, catalog), ensure_ascii=False, default=str)]
        # The window is for wording only; criteria older than it live in CURRENT_STATE.
        lines.extend(f"{item.get('role', 'user')}: {item.get('content', '')[:1200]}" for item in history[-8:])
        lines.append("user: " + question)
        return "\n".join(lines)

    @staticmethod
    def _validated(name: str, args: Any, question: str, history: History, nearby_enabled: bool) -> ToolPlan:
        if name == "find_listings_near_place":
            name = "search_listings"  # v1 name; the v2 search carries place/nearby itself.
        if name not in DESCRIPTIONS or not isinstance(args, dict):
            raise ValueError("Unknown listing tool")
        if name == "get_listing_nearby_places" and not nearby_enabled:
            raise ValueError("Nearby tools are disabled")
        if name == "search_listings":
            if not isinstance(args.get("constraints"), list):
                raise ValueError("Search constraints are required")
            return ToolPlan(name, args)
        if name == "get_area_price_stats":
            # Strict, trimmed, bounded: these strings only ever reach the location resolver, never SQL/paths.
            clean = {}
            for key in ("ward", "city"):
                value = args.get(key)
                if value is not None and not isinstance(value, str):
                    raise ValueError("Invalid area name")
                clean[key] = re.sub(r"\s+", " ", value).strip()[:120] or None if value else None
            if args.get("category") not in AREA_CATEGORIES:
                raise ValueError("Invalid area price category")
            return ToolPlan(name, {"category": args["category"], **clean})
        if name == "ask_clarification":
            plan = clarification_from_text(args.get("question"), args.get("missing"), args.get("options"))
            if plan is None:
                raise ValueError("Empty clarification")
            return plan
        if name in {"get_listing_detail", "get_listing_details", "get_listing_nearby_places"}:
            known = set(current_scope(history))
            known.update(match.lower() for match in _UUID.findall(question))
            ids = [args.get("listingId")] if name == "get_listing_detail" else args.get("listingIds")
            if not isinstance(ids, list) or not ids or any(str(UUID(str(value))) not in known for value in ids):
                raise ValueError("Unknown listing reference")
            if name == "get_listing_nearby_places":
                radius = args.get("radiusMeters", nearby_default_radius_m())
                groups = args.get("groups")
                if type(radius) is not int or not 100 <= radius <= 5000:
                    raise ValueError("Invalid nearby radius")
                if not isinstance(groups, list) or len(groups) > 8 or len(set(groups)) != len(groups) or any(g not in NEARBY_GROUPS for g in groups):
                    raise ValueError("Unknown nearby group")
        return ToolPlan(name, args)

    async def _post(self, payload: dict[str, Any]) -> dict[str, Any]:
        return await OpenAIResponsesClient(self.settings).create(payload, task="listing_tool_plan")


def clarification_from_text(text: Any, missing: Any = None, options: Any = None) -> ToolPlan | None:
    """Keep a meaningful model question, validated: bounded, no links, IDs or markup."""
    if not isinstance(text, str):
        return None
    clean = re.sub(r"https?://\S+|/rent/\S+", "", text)
    clean = _UUID.sub("", clean)
    clean = re.sub(r"[`*_#>|{}\[\]]", "", clean)
    clean = re.sub(r"\s+", " ", clean).strip()[:400]
    if len(clean) < 8 or "?" not in clean:
        return None
    missing = [m for m in (missing or ["OTHER"]) if m in MISSING][:2] or ["OTHER"]
    options = [re.sub(r"\s+", " ", str(o)).strip()[:80] for o in (options or []) if isinstance(o, str) and o.strip()][:6]
    return ToolPlan("ask_clarification", {"question": clean, "missing": missing, "options": options})
