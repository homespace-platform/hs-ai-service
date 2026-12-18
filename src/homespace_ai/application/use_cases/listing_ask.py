"""Select RAG or realtime listing tools and ground listing answers in Core API data.

Renter criteria persist in a versioned state (see renter_search_state). Every hard criterion is
compiled by Core before LIMIT; an empty result is reported and asked about, never relaxed.
"""

import asyncio
import json
import re
import time
from copy import deepcopy
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Any, Callable

from fastapi import HTTPException, Request
import structlog

from homespace_ai.application.listing_catalog import CatalogError, SearchCatalog
from homespace_ai.application.listing_context import current_scope, RECOMMENDATION, scoped_selection
from homespace_ai.application.listing_presentation import customer_listing_text, without_managed_choice
from homespace_ai.application.use_cases.ask_use_cases import AskResult
from homespace_ai.clients.generative import BaseGenerativeClient, GenerationUnavailableError
from homespace_ai.clients.gateway import GatewayApiClient
from homespace_ai.clients.listing_tool_planner import ListingToolPlanner, ToolPlan
from homespace_ai.core.config import Settings
from homespace_ai.core.business_properties import value_advice_timeout_seconds
from homespace_ai.tools.listings import ListingSearchRejected, ListingToolError, ListingTools
from homespace_ai.application.vietnamese_text import VietnamesePattern, fold_text
from homespace_ai.application.listing_location import LocationClarification, catalog as admin_catalog, resolve_location_filters, recover_location_query
from homespace_ai.application.listing_evidence import compact_search_listing
from homespace_ai.application.listing_limits import max_results, requested_count, search_limit
from homespace_ai.application.listing_table import (SHOW_REQUEST, TABLE_REQUEST, listing_link_line,
                                                    listing_summary_list, listing_table, requested_sections,
                                                    section_labels, strip_images, strip_tables)
from homespace_ai.application.nearby_listing_advice import NEARBY_INTENT, answer_nearby
from homespace_ai.application import renter_search_state as rs
from homespace_ai.application.renter_criteria import normalize, boundary_policy
from homespace_ai.application.renter_dates import request_today
from homespace_ai.application import listing_value_advice as value_advice
from homespace_ai.application import renter_guidance as guidance
from homespace_ai.application import renter_consultation as consultation
from homespace_ai.application.listing_recommendation_explanation import explain as explain_main_choice
from homespace_ai.application.amenity_intent import ambiguous_amenities
from homespace_ai.application.answer_context import listing_focus, AnswerContext
from homespace_ai.application.conversation_guidance import finish


LISTING_SIGNAL = VietnamesePattern(
    r"\b(tìm|kiếm|còn|so sánh|phòng|căn hộ|chung cư|studio|nhà|phòng trọ|nhà trọ|ở trọ|thuê trọ|chỗ ở|nơi ở|chỗ thuê|thuê|tin đăng|bài đăng|"
    r"gửi xe|nội thất|tiện ích|ngân sách|triệu|tr/tháng|giá rẻ|rẻ nhất|ở ghép|ở một mình|thang máy|ban công|"
    r"xem thêm|tin khác|không cần đường|không lọc theo đường|bỏ đường|xóa đường|loại bỏ đường)\b")
SEARCH_INTENT = VietnamesePattern(
    r"\b(tìm|(?<!tiết )kiếm|còn phòng|phòng nào|căn nào|nhà nào|so sánh|cần thuê|muốn thuê|cần tìm|muốn tìm|"
    r"chỗ ở|nơi ở|chỗ thuê|cần chỗ|kiếm chỗ|xem thêm|tin khác)\b")
MORE_PAGE = VietnamesePattern(r"xem thêm|tin khác|trang (?:sau|tiếp)|tiếp theo|thêm (?:tin|phòng|căn|nhà)\b")
SUPPORT_INTENT = VietnamesePattern(r"(homespace là|cách đăng tin|hướng dẫn đăng tin|cách đặt lịch|cách thanh toán|điều khoản sử dụng|chính sách homespace|hợp đồng điện tử)")
MAP_EVIDENCE_REQUEST = VietnamesePattern(
    r"quét.{0,40}(?:xung quanh|tiện ích)|bán kính|khoảng cách (?:đến|tới)|"
    r"tiện ích (?:xung quanh|lân cận)|"
    r"gần (?:nhất|hơn).{0,40}(?:trường|đại học|siêu thị|bệnh viện|công viên|chợ|gym)|"
    r"(?:phòng|căn|nhà|tin) nào.{0,60}gần.{0,40}(?:trường|đại học|siêu thị|bệnh viện|công viên|chợ|gym)"
    r".{0,40}(?:hơn|nhất)\b")
CONFIRM = VietnamesePattern(r"^\s*(?:ok|oke|ừ|ừm|uh|đồng ý|được|được rồi|bỏ đi|bỏ|có|vâng|dạ|chấp nhận|đúng rồi)\b")
OP_TEXT = {"eq": "", "ne": "khác", "gt": "trên", "gte": "từ", "lt": "dưới", "lte": "tối đa", "contains": "có chứa",
           "in": "thuộc", "approx": "khoảng"}
ADVICE_REQUEST = VietnamesePattern(
    r"tư vấn|gợi ý|nên (?:chọn|thuê|lấy)|phù hợp nhất|tốt nhất|phân tích|đánh giá|nhận xét|"
    r"bao nhiêu|tính (?:thế nào|giúp|tổng)|tổng chi phí|cho (?:tôi|mình|em) biết|giải thích|tại sao|vì sao|"
    r"so với|khác (?:gì|nhau)|ưu (?:điểm|nhược)")
TABLE_HINT = "Bấm tên hoặc ảnh để xem chi tiết tin."
logger = structlog.get_logger(__name__)


def vnd(value: Any) -> str:
    try:
        return f"{int(Decimal(str(value))):,}".replace(",", ".") + " đ"
    except (InvalidOperation, TypeError, ValueError):
        return str(value)


def describe(constraint: dict[str, Any], catalog: SearchCatalog | None) -> str:
    field, op, value = constraint["field"], constraint["op"], constraint["value"]
    label = catalog.label(field) if catalog else field
    if isinstance(value, bool) or str(value).lower() in {"true", "false"}:
        yes = (value is True or str(value).lower() == "true") == (op == "eq")
        text = f"{label}: {'có' if yes else 'không'}"
    else:
        if isinstance(value, list):
            shown = ", ".join(catalog.value_label(field, v) if catalog else str(v) for v in value)
        elif catalog and catalog.is_money(field):
            shown = vnd(value)
        else:
            shown = catalog.value_label(field, value) if catalog else str(value)
        text = f"{label} {OP_TEXT.get(op, op)} {shown}".replace("  ", " ")
    return text + (" (ưu tiên, không bắt buộc)" if constraint.get("strength") == "preference" else "")


def criteria_lines(state: dict[str, Any] | None, catalog: SearchCatalog | None) -> list[str]:
    if not state:
        return []
    lines = []
    location = state.get("location") or {}
    if location.get("ward") or location.get("city"):
        lines.append("Khu vực: " + ", ".join(v for v in (location.get("ward"), location.get("city")) if v))
    if state.get("target"):
        lines.append(f"Có {state['target']['name']} trong tiện ích xung quanh đã ghi nhận (tối đa {state['target']['radiusMeters']} m)")
    for item in state.get("nearby") or []:
        name = next((k.get("label") for k in (catalog.kinds if catalog else []) if k["code"] == item.get("kind")), None)
        lines.append(f"Có {name or item.get('kind') or item.get('group')} trong {item['radiusMeters']} m")
    lines.extend(describe(c, catalog) for c in state["constraints"])
    for index, group in enumerate(state.get("alternatives") or [], 1):
        lines.append(f"Lựa chọn {index}: " + "; ".join(describe(c, catalog) for c in group))
    labels = {"occupants": "người ở", "motorbikes": "xe máy", "cars": "ô tô", "electricityKwh": "kWh điện/tháng", "waterM3": "m³ nước/tháng"}
    context = {k: v for k, v in (state.get("context") or {}).items() if k in labels and v}
    if context:
        lines.append("Thông tin của bạn: " + ", ".join(f"{v} {labels[k]}" for k, v in context.items()))
    return lines


def pick_candidate(question: str, candidates: list[dict[str, Any]]) -> dict[str, Any] | None:
    """A short reply chooses one of the candidates Core returned; never a new guess."""
    if not candidates:
        return None
    text = fold_text(question)
    ordinal = re.search(r"\b(?:co so|so|thu|lua chon|cai|dia diem)?\s*(\d)\b", text)
    words = {"thu nhat": 1, "dau tien": 1, "thu hai": 2, "thu ba": 3, "thu tu": 4}
    index = next((n for w, n in words.items() if w in text), None) or (int(ordinal[1]) if ordinal and len(text) <= 40 else None)
    if index is not None and 1 <= index <= len(candidates):
        return candidates[index - 1]
    matches = [c for c in candidates if any(len(token) >= 4 and token in text for token in
               re.findall(r"[a-z0-9]+(?: [a-z0-9]+){1,2}", fold_text(c.get("address") or "")))]
    return matches[0] if len(matches) == 1 else None


class ListingAsk:
    def __init__(self, settings: Settings, generative_client: BaseGenerativeClient,
                 gateway: GatewayApiClient, request: Request, clock: Callable[[], datetime] | None = None) -> None:
        self.settings = settings
        self.generative_client = generative_client
        self.tools = ListingTools(gateway, request, max_results(settings))
        self.planner = ListingToolPlanner(settings)
        self.clock = clock
        self.catalog: SearchCatalog | None = None
        self._base: dict[str, Any] | None = None
        self._require_search_basics = True

    def today(self):
        return request_today(self.clock, getattr(self.settings, "listing_search_utc_offset", None))

    def context(self, ids: list[str], state: dict[str, Any] | None) -> dict[str, Any]:
        """listingContext v2 with the criteria state; the revision moves only when the state changed."""
        if state is None:
            return rs.listing_context(ids, None)
        state = deepcopy(state)
        base = self._base or rs.empty_state()
        comparable = {k: v for k, v in state.items() if k != "revision"}
        if comparable != {k: v for k, v in base.items() if k != "revision"} or self._base is None:
            state["revision"] = base["revision"] + 1
        else:
            state["revision"] = base["revision"]
        return rs.listing_context(ids, state)

    async def try_answer(self, question: str, history: list[dict[str, Any]], request_id: str,
                         state: dict[str, Any] | None = None) -> AskResult | None:
        state = rs.sanitize(state) if state is not None else rs.latest_state(history)
        self._base = deepcopy(state)
        from homespace_ai.application.listing_page_navigation import recover
        state = recover(state, history)
        state = recover_location_query(state, history)
        profile = guidance.profile_update(question)
        if profile:
            state = rs.merge(state, {"renterProfile": profile}, question)
        help_answer = guidance.help_answer(question)
        if help_answer:
            kept = deepcopy(state) if state else rs.empty_state()
            field, text = help_answer
            kept["pending"] = {**self._pending("INTAKE", text), "fields": [field]}
            result = self._ask(request_id, current_scope(history), kept, text)
            result.suggested_questions = guidance.suggested_questions(kept, has_results=bool(current_scope(history)))
            return result
        policy = boundary_policy(question)
        if policy is not None and state is not None:
            state = deepcopy(state)
            state["boundaryAdvice"] = policy  # Fact/detail shortcuts must also preserve an explicit opt-out.
        if SUPPORT_INTENT.search(question) and not SEARCH_INTENT.search(question):
            return None
        if MAP_EVIDENCE_REQUEST.search(question) and not getattr(self.settings, "nearby_query_enabled", False):
            return AskResult(
                answer="Hiện mình chưa có dữ liệu quét tiện ích xung quanh hoặc đo khoảng cách để xếp hạng phòng theo vị trí. "
                       "Mình vẫn có thể giúp tìm và so sánh phòng theo khu vực, giá thuê, diện tích và tiện nghi có trong tin đăng.",
                status="ANSWERED", citations=[], request_id=request_id,
                listing_context=self.context(current_scope(history), state))
        result = await self._listing_flow(question, history, request_id, state)
        if result is not None and not result.suggested_questions:
            context = result.listing_context or {}
            result.suggested_questions = guidance.suggested_questions(context.get("searchState"), has_results=bool(result.listing_ids),
                has_boundary=bool(context.get("valueSuggestion")), has_main=bool(context.get("mainRecommendation")), no_results=result.status == "NO_RESULTS")
        return finish(result, question, history, "LISTING")

    async def _listing_flow(self, question: str, history: list[dict[str, Any]], request_id: str,
                            state: dict[str, Any] | None) -> AskResult | None:
        if state and rs.RESET.search(question) and not LISTING_SIGNAL.search(question):
            return AskResult(answer="Đã xóa các điều kiện tìm kiếm cũ. Bạn muốn tìm ở khu vực hoặc đường nào?",
                             status="ANSWERED", citations=[], request_id=request_id,
                             listing_context=self.context([], rs.empty_state()))
        if rs.new_search(question, state):
            state, history = None, []
        scope = current_scope(history)
        selection = scoped_selection(question, history)
        from homespace_ai.application.listing_page_navigation import intent, answer as navigate
        navigation = intent(question)
        if navigation and (scope or (state or {}).get("shown", {}).get("ids")):
            response = await navigate(self, question, history, request_id, state, navigation)
            if response is not None:
                return response
        contextual = bool(scope) and guidance.quantified_context_reply(question)
        if scope and guidance.profile_only_reply(question):
            # This answers our own purpose question. Keep the shortlist and factual
            # filters; a persona does not imply children, bedrooms, amenities or keywords.
            return await self._continue_advice(question, history, request_id, scope, state)
        if scope and (guidance.self_context_statement(question) or guidance.occupation_reply(question, history)) and hasattr(self.generative_client, "generate_renter_context"):
            from homespace_ai.application.renter_context_intake import read_context
            try:
                update, criteria_changed = await read_context(self.generative_client, question, (state or {}).get("renterProfile") or {})
            except (GenerationUnavailableError, ListingToolError, TimeoutError) as error:
                self._log_failure(request_id, "renter_context", error)
                return AskResult(answer="Mình chưa nắm chắc hoàn cảnh thuê bạn vừa chia sẻ. Bạn nói thêm công việc hoặc nhu cầu sinh hoạt bạn muốn ưu tiên nhé; mình sẽ giữ nhóm phòng đang xem.",
                    status="NEEDS_CLARIFICATION", citations=[], request_id=request_id,
                    listing_context=self.context(scope, state))
            contextual = contextual or criteria_changed
            if update.get("renterProfile") or update.get("needs") or update.get("futurePlans") or update.get("removeFields"):
                state = rs.merge(state, update, question)
                if not contextual and not MORE_PAGE.search(question) and requested_count(question) is None and not rs.RESET.search(question):
                    if NEARBY_INTENT.search(question) and getattr(self.settings, "nearby_query_enabled", False):
                        return await answer_nearby(self, question, history, request_id,
                            {"listingIds": scope, "radiusMeters": self.settings.nearby_default_radius_m, "groups": []}, state=state)
                    return await self._continue_advice(question, history, request_id, scope, state)
                contextual = True  # New actual criteria still need the ordinary validated search planner.
        if scope and ambiguous_amenities(question):
            return AskResult(answer="Bạn muốn xem tiện ích trong tòa nhà (như WiFi, thang máy) hay địa điểm xung quanh (như siêu thị, trường học)?",
                status="NEEDS_CLARIFICATION", citations=[], request_id=request_id, listing_context=self.context(scope, state),
                suggested_questions=["Các phòng trên có những tiện ích nào xung quanh?", "Các phòng trên có những tiện ích tòa nhà nào?"])
        chosen = None
        if (guidance.MAIN_REFERENCE.search(fold_text(question)) or fold_text(question).strip(" .?!") in {"vi sao", "tai sao"}) and not SEARCH_INTENT.search(question):
            latest = next((item.get("listingContext") for item in reversed(history)
                           if item.get("role") == "assistant" and item.get("listingContext")), {})
            reference = latest.get("mainRecommendation") or {}
            why_topic = re.sub(r"\b(?:vì sao|tại sao)\b", "", question, flags=re.IGNORECASE)
            requested_focus = listing_focus(why_topic)
            specific = next((p for p in latest.get("priorityRecommendations", []) if p.get("focus") == requested_focus), None)
            if specific:
                reference = specific
            if reference.get("listingId") in scope:
                last_question = next((m.get("content", "") for m in reversed(history) if m.get("role") == "user"), "")
                chosen = ({**reference, "focus": "NEARBY"} if latest.get("nearby") and NEARBY_INTENT.search(last_question) else reference)
                selection = scope  # Explain against the whole shortlist, not one isolated record.
            elif latest.get("adviceFocus") == "NEARBY":
                return AskResult(answer="Ở lượt vừa rồi mình chưa ưu tiên phòng nào theo tiện ích xung quanh vì chưa có đủ khác biệt để kết luận. Bạn muốn ưu tiên gần trường học, nơi làm việc hay tiện ích cụ thể nào?",
                    status="NEEDS_CLARIFICATION", citations=[], request_id=request_id, listing_context=self.context(scope, state) | {"nearby": latest.get("nearby"), "adviceFocus": "NEARBY"})
        if value_advice.VALUE_REFERENCE.search(question) and not SEARCH_INTENT.search(question):
            latest = next((item.get("listingContext") for item in reversed(history)
                           if item.get("role") == "assistant" and item.get("listingContext")), {})
            identifier = (latest.get("valueSuggestion") or {}).get("listingId")
            if not identifier and state:
                previous_suggestions = rs.boundary_exclusions(state)
                identifier = previous_suggestions[-1] if previous_suggestions else None
            if identifier:
                selection = [identifier]  # Server-stored reference; never a fifth ordinal in the original table.
            else:
                return AskResult(answer="Bạn muốn xem tin gợi ý nào? Bạn gửi lại đường dẫn hoặc nhắc đặc điểm của tin đó nhé.",
                                 status="ANSWERED", citations=[], request_id=request_id,
                                 listing_context=self.context(scope, state))
        pending = (state or {}).get("pending")
        if selection == []:
            return self._clarify(request_id, scope, state)
        if selection is None and not contextual and not guidance.profile_update(question) and requested_count(question) is None and not LISTING_SIGNAL.search(question) and not pending and not any(
                (item.get("role") == "user" or bool(item.get("listingContext")))
                and LISTING_SIGNAL.search(item.get("content", ""))
                for item in history[-2:]):
            return None
        if pending and pending["type"] == "TARGET" and pending["candidates"]:
            choice = pick_candidate(question, pending["candidates"])
            if choice is not None:
                chosen = deepcopy(state)
                chosen["target"] = {**choice, "radiusMeters": pending.get("radiusMeters") or self.settings.nearby_default_radius_m}
                chosen["pending"] = None
                return await self._search(question, history, request_id, chosen, chosen, scope, {})
        if pending and pending["type"] == "CATEGORY_CHANGE" and pending.get("proposed") and CONFIRM.search(question):
            proposed = deepcopy(pending["proposed"])
            proposed["pending"] = None
            return await self._search(question, history, request_id, proposed, proposed, scope, {})
        if chosen:
            return await self._explain_chosen(question, request_id, chosen, scope, state, history)
        stage = "field_catalog"
        try:
            nearby_memory = next((item.get("listingContext", {}).get("nearby") for item in reversed(history)
                                  if item.get("role") == "assistant" and isinstance(item.get("listingContext"), dict)), None)
            chosen_nearby = chosen and any(f.startswith("nearby.") for f in chosen.get("fields", []))
            if chosen_nearby and nearby_memory:
                chosen = None  # Provider facts must be re-read by the nearby tool, not a detail-only explanation.
                plan = ToolPlan("get_listing_nearby_places", {**nearby_memory, "listingIds": selection})
            elif selection and not contextual and not chosen and nearby_memory and getattr(self.settings, "nearby_query_enabled", False) and RECOMMENDATION.search(question) and not NEARBY_INTENT.search(question) and not VietnamesePattern(r"giá|chi phí|rẻ|nội thất|diện tích").search(question):
                plan = ToolPlan("get_listing_nearby_places", {**nearby_memory, "listingIds": selection})
            elif selection and not contextual and not (getattr(self.settings, "nearby_query_enabled", False) and NEARBY_INTENT.search(question)) and not rs.RESET.search(question):
                # Reading known references needs neither the catalog nor a paid planner call, and never edits criteria.
                plan = ToolPlan("get_listing_detail", {"listingId": selection[0]}) if len(selection) == 1 else (
                    ToolPlan("get_listing_details", {"listingIds": selection}))
            else:
                self.catalog = SearchCatalog(await self.tools.catalog())
                stage = "tool_planning"
                plan = await self.planner.plan(question, history, self.catalog, state, self.today())
        except CatalogError as error:
            self._log_failure(request_id, stage, error, reason=error.reason)
            return self._unavailable(request_id, scope, state)
        except (ListingToolError, GenerationUnavailableError, HTTPException) as error:
            self._log_failure(request_id, stage, error)
            if LISTING_SIGNAL.search(question) or pending or any(LISTING_SIGNAL.search(item.get("content", "")) for item in history[-2:]):
                return self._unavailable(request_id, scope, state)
            return None
        if plan is None:
            logger.info("listing_plan_outcome", request_id=request_id, outcome="NO_TOOL", scope_count=len(scope))
            if SEARCH_INTENT.search(question) or pending or (scope and LISTING_SIGNAL.search(question)):
                return self._clarify(request_id, scope, state)
            return None  # Knowledge question: preserve the existing RAG behavior.

        logger.info("listing_tool_selected", request_id=request_id, tool=plan.name,
                    scope_count=len(scope), scoped_followup=bool(selection))
        if (selection and NEARBY_INTENT.search(question) and getattr(self.settings, "nearby_query_enabled", False)
                and plan.name in {"get_listing_detail", "get_listing_details"}):
            # Explicit outside-place questions cannot be answered with inside-building amenities.
            plan = ToolPlan("get_listing_nearby_places", {"listingIds": selection,
                "radiusMeters": self.settings.nearby_default_radius_m, "groups": []})
        if plan.name == "ask_clarification":
            return await self._model_clarification(question, history, request_id, scope, state, plan.arguments)
        if plan.name == "get_area_price_stats":
            return await self._area_price(question, history, request_id, scope, state, plan.arguments)
        if plan.name == "get_listing_nearby_places":
            return await answer_nearby(self, question, history, request_id, plan.arguments, state=state)
        if plan.name == "search_listings":
            try:
                update = normalize(question, plan.arguments, self.catalog, state, self.today())
            except CatalogError as error:
                self._log_failure(request_id, "plan_validation", error, plan.name, reason=error.reason)
                return self._plan_rejected(request_id, scope, state, error.reason, error.field, error.allowed)
            return await self._apply(question, history, request_id, state, update, scope)
        stage = "tool_execution"
        try:
            if plan.name == "get_listing_detail":
                evidence = {"readAt": "now", "listings": [await self.tools.detail(plan.arguments["listingId"])]}
            else:
                ids = plan.arguments["listingIds"]
                if not 2 <= len(ids) <= max_results(self.settings):
                    return AskResult(answer=f'Mỗi lượt mình có thể so sánh tối đa {max_results(self.settings)} tin. Bạn chọn một nhóm nhỏ hơn nhé.',
                                     status='ANSWERED', citations=[], request_id=request_id, listing_context=self.context(scope, state))
                listings, gone = await self._details(ids, request_id)
                if not listings:
                    return AskResult(answer="Các tin bạn chọn hiện không còn hiển thị công khai, nên mình không dùng dữ liệu cũ để trả lời. Bạn muốn tìm lại theo tiêu chí đã lưu không?",
                                     status="NO_RESULTS", citations=[], request_id=request_id, listing_context=self.context([], state))
                evidence = {"readAt": "now", "listings": listings, "unavailableListings": len(gone)}
        except (ListingToolError, HTTPException, ValueError, TypeError, KeyError) as error:
            self._log_failure(request_id, stage, error, plan.name)
            if isinstance(error, ListingToolError) and error.status_code == 404 or str(error) == "Listing is no longer public":
                return AskResult(answer="Tin này hiện không còn hiển thị công khai, nên mình không dùng thông tin cũ để trả lời.",
                                 status="NO_RESULTS", citations=[], request_id=request_id, listing_context=self.context(scope, state))
            return self._unavailable(request_id, scope, state)
        result = await self._present(question, history, request_id, plan.name, evidence, scope, state, ids=None)
        if len(evidence["listings"]) > 1:
            displayed = [item for item in evidence["listings"] if item["id"] in result.listing_ids]
            result = await self._advise_main(question, request_id, result, displayed, state)
        return result

    async def _area_price(self, question: str, history: list[dict[str, Any]], request_id: str, scope: list[str],
                          state: dict[str, Any] | None, args: dict[str, Any]) -> AskResult:
        """Area price level, code only: <= 2 Core calls (search ids, one batch costs). Never touches the stored search criteria."""
        from homespace_ai.application import area_price_stats as stats_mod
        category = args["category"]

        def reply(text: str, status: str = "ANSWERED", chips: list[str] | None = None) -> AskResult:
            result = AskResult(answer=text, status=status, citations=[], request_id=request_id,
                               listing_context=self.context(scope, state) if scope or state else None,
                               suggested_questions=chips or [])
            result.answer_context = AnswerContext("LISTING", "AREA_PRICE", [], scope).metadata()
            return result

        if not (args.get("ward") or args.get("city")):
            return reply("Bạn muốn xem giá ở khu vực nào? Cho mình phường/xã hoặc tỉnh/thành phố nhé.")
        try:
            location = self._resolve_location({"ward": args.get("ward"), "city": args.get("city")}, question, history)
        except LocationClarification as error:
            return reply(str(error))
        leaves: list[dict[str, Any]] = [{"field": "category", "op": "eq", "value": category}]
        if location.get("wardId"):
            leaves.append({"field": "ward_id", "op": "eq", "value": location["wardId"]})
        if location.get("cityId"):
            leaves.append({"field": "city_id", "op": "eq", "value": location["cityId"]})
        whole_city = not location.get("wardId")
        area = location.get("ward") or location.get("city") or "khu vực này"
        limit = min(50, getattr(self.tools, "max_results", 50))
        try:
            found = await self.tools.search_v2({"version": 2, "filters": [], "where": {"all": leaves}, "sort": "newest",
                                                "limit": limit, "context": {}, "evidence": False})
            ids = found["listingIds"][:limit]
            rows = (await self.tools.costs(ids, {})).get("items") or [] if ids else []
            stats = stats_mod.compute(stats_mod.monthly_rents(rows), found.get("total"))
        except (ListingToolError, HTTPException, ValueError, TypeError, KeyError, AttributeError) as error:
            self._log_failure(request_id, "area_price", error, "get_area_price_stats")
            return reply(stats_mod.UNAVAILABLE, "TOOL_UNAVAILABLE")
        logger.info("area_price_stats", request_id=request_id, category=category, whole_city=whole_city,
                    sample=len(ids), computed=stats is not None)
        return reply(stats_mod.render(stats, category, area), chips=stats_mod.chips(stats, category, area, whole_city=whole_city))

    async def _explain_chosen(self, question, request_id, chosen, scope, state, history):
        nearby=next((m.get("listingContext",{}).get("nearby") for m in reversed(history)
                     if m.get("role")=="assistant" and isinstance(m.get("listingContext"),dict)),None)
        try:
            async with asyncio.timeout(value_advice_timeout_seconds()):
                listings, gone = await self._details(scope, request_id)
                if not any(item["id"] == chosen["listingId"] for item in listings):
                    return AskResult(answer="Phòng được gợi ý trước đó hiện không còn hiển thị công khai. Bạn muốn mình đối chiếu lại các phòng còn lại không?",
                        status="NO_RESULTS", citations=[], request_id=request_id, listing_context=self.context(scope,state))
                if self.catalog is None:
                    self.catalog = SearchCatalog(await self.tools.catalog())
                location_facts=None
                if nearby and (chosen.get("focus") == "NEARBY" or any(field.startswith("nearby.") for field in chosen.get("fields",[]))):
                    from homespace_ai.application.nearby_table import facts as nearby_facts
                    evidence=await self.tools.nearby([item["id"] for item in listings],nearby["radiusMeters"],nearby["groups"],nearby.get("targetPlaceId"))
                    location_facts=nearby_facts(evidence["summaries"],radius=nearby["radiusMeters"],profile=(state or {}).get("renterProfile"))
                text = await explain_main_choice(question, chosen, listings,
                    (state or rs.empty_state()) | {"requestToday": self.today().isoformat()}, scope, self.catalog, self.generative_client,location_facts)
            context=self.context(scope,state) | {"mainRecommendation":chosen}
            if nearby:
                context["nearby"]=nearby
            previous = next((m.get("listingContext") for m in reversed(history) if m.get("role") == "assistant" and m.get("listingContext")), {})
            if previous.get("priorityRecommendations"):
                context["priorityRecommendations"] = previous["priorityRecommendations"]
            return AskResult(answer=text or "Bạn muốn mình giải thích rõ hơn về giá, không gian hay tiện nghi của phòng được chọn?",
                status="ANSWERED",citations=[],request_id=request_id,listing_context=context,listing_ids=[item["id"] for item in listings],
                data_sources=["CORE_NEARBY"] if location_facts is not None else [])
        except (CatalogError,ListingToolError,GenerationUnavailableError,HTTPException,TimeoutError,ValueError,TypeError,KeyError) as error:
            self._log_failure(request_id,"explain_main",error)
            return self._unavailable(request_id,scope,state)

    async def _advise_main(self, question: str, request_id: str, answer: AskResult, listings: list[dict],
                           state: dict | None, *, nearby_facts: dict | None = None,
                           recommendation_focus: str | None = None, observed_nearby: dict | None = None) -> AskResult:
        """One current-scope recommendation on follow-ups, with no boundary or provider calls."""
        if answer.status != "ANSWERED" or not listings or not hasattr(self.generative_client, "generate_value_advice"):
            return answer
        from homespace_ai.application.listing_table import only_charge_types
        if only_charge_types(question):
            return answer
        criteria = state or rs.empty_state()
        recommendation_focus = recommendation_focus or listing_focus(question)
        if recommendation_focus == "EXPLAIN_CHOICE":
            recommendation_focus = "OVERALL"
        nearby_only = recommendation_focus == "NEARBY"
        if nearby_only:
            answer.listing_context["adviceFocus"] = "NEARBY"
            if not (guidance.consultation_request(question) or RECOMMENDATION.search(question)
                    or VietnamesePattern(r"gần.{0,80}(?:hơn|nhất)\b").search(question)):
                # An inventory question asks for places, not an unsolicited room verdict.
                return answer
        main = None
        advice = None
        try:
            async with asyncio.timeout(value_advice_timeout_seconds()):
                if self.catalog is None:
                    self.catalog = SearchCatalog(await self.tools.catalog())
                advice = await value_advice.evaluate(question, criteria | {"requestToday": self.today().isoformat()}, listings,
                    [], {"candidateIds": []}, self.generative_client, self.catalog, recommend_main=True,
                    nearby_facts=nearby_facts, recommendation_focus=recommendation_focus, observed_nearby=observed_nearby,
                    compare_priorities=recommendation_focus == "COST")
            priorities = (advice or {}).get("priorities") or []
            main = (advice or {}).get("main") or next((p for p in priorities if p["focus"] == recommendation_focus), None)
            if main:
                if not priorities:
                    answer.answer += "\n\n" + value_advice.render_main(main, listings, answer.listing_context["listingIds"])
                selected = next(item for item in listings if item["id"] == main["listingId"])
                preference_note = value_advice.rent_preference_note(selected, criteria)
                if preference_note:
                    answer.answer += "\n\n" + preference_note
                answer.listing_context["mainRecommendation"] = {"listingId": main["listingId"],
                    "fields": [reason["field"] for reason in main["reasons"]], "focus": recommendation_focus}
            if priorities:
                answer.answer += "\n\n" + value_advice.render_priorities(priorities, listings, answer.listing_context["listingIds"])
                answer.listing_context["priorityRecommendations"] = [{"focus": p["focus"], "listingId": p["listingId"],
                    "fields": [r["field"] for r in p["reasons"]]} for p in priorities]
        except (CatalogError, ListingToolError, GenerationUnavailableError, HTTPException, TimeoutError, ValueError, TypeError, KeyError) as error:
            self._log_failure(request_id, "main_recommendation", error)
        if nearby_only and not main:
            answer.answer += "\n\nMình chưa có đủ khác biệt về tiện ích xung quanh để ưu tiên một phòng hơn các phòng còn lại."
        context_note, context_question = consultation.parts(advice, criteria)
        if context_note:
            answer.answer += "\n\n" + context_note
        if nearby_only:
            profile = criteria.get("renterProfile") or {}
            followup = ("Bạn muốn ưu tiên gần đúng trường nào?" if profile.get("persona") == "STUDENT" and not profile.get("studyPlace") and not criteria.get("target") else
                "Bạn muốn ưu tiên thuận tiện đến nơi làm việc nào?" if profile.get("persona") == "WORKING" and not profile.get("workPlace") and not criteria.get("target") else
                "Bạn muốn ưu tiên gần trường học, nơi làm việc, siêu thị hay tiện ích nào khác?")
            if followup in criteria.get("guidanceAsked", []):
                followup = None
        elif recommendation_focus == "COST":
            followup = None
        else:
            followup = guidance.followup_question(criteria)
        if consultation.source_quotes(criteria):
            followup = context_question
        if followup:
            answer.answer += "\n\n" + followup
            criteria = deepcopy(criteria)
            criteria["guidanceAsked"] = list(dict.fromkeys((criteria.get("guidanceAsked") or []) + [followup]))[-6:]
            references = {k: answer.listing_context[k] for k in ("mainRecommendation", "nearby", "adviceFocus", "priorityRecommendations") if k in answer.listing_context}
            answer.listing_context = self.context(answer.listing_context["listingIds"], criteria) | references
        return answer

    async def _apply(self, question: str, history: list[dict[str, Any]], request_id: str, state: dict[str, Any] | None,
                     update: dict[str, Any], scope: list[str]) -> AskResult:
        """Merge the update, resolve location/target and gate the search; nothing is searched on a guess."""
        catalog = self.catalog
        radius_default = self.settings.nearby_default_radius_m
        merged = rs.merge(state, {
            "constraints": update["constraints"], "alternatives": update["alternatives"],
            "boundaryAdvice": update.get("boundaryAdvice"),
            "needs": update.get("needs") or [], "futurePlans": update.get("futurePlans") or [], "valuePriorities": update.get("valuePriorities") or [],
            "renterProfile": update.get("renterProfile") or {}, "intakeOpen": update.get("intakeOpen") or [],
            "removeFields": update["removeFields"], "nationwide": update["nationwide"],
            "nearby": [{**n, "radiusMeters": n["radiusMeters"] or radius_default} for n in update["nearby"]],
            "context": update["context"], "sort": update["sort"], "keyword": update["keyword"],
            "unsupported": update["unsupported"], "targetRadiusMeters": update["placeRadiusMeters"],
        }, question)
        if update.get("locationClarification"):
            merged["pending"] = self._pending("LOCATION", update["locationClarification"])
            merged["pending"]["locationQuery"] = update.get("unresolvedLocation") or {}
            answer = self._ask(request_id, scope, merged, update["locationClarification"])
            answer.status = "NEEDS_CLARIFICATION"
            return answer
        if update.get("location"):
            try:
                merged["location"] = self._resolve_location(update["location"], question, history)
                merged["nationwide"] = False
            except LocationClarification as error:
                pending = {**merged, "pending": self._pending("LOCATION", str(error))}
                pending["pending"]["locationQuery"] = error.location_query
                return self._ask(request_id, scope, pending, str(error))
        if update.get("placeQuery"):
            if not getattr(self.settings, "nearby_query_enabled", False):
                return self._ask(request_id, scope, merged, "Hiện mình chưa có dữ liệu vị trí để lọc theo khoảng cách tới địa điểm. Bạn cho mình phường/xã và tỉnh/thành muốn tìm nhé.")
            radius = update["placeRadiusMeters"] or (merged["target"] or {}).get("radiusMeters") or radius_default
            try:
                candidates = await self.tools.resolve_place(update["placeQuery"])
            except (ListingToolError, HTTPException) as error:
                self._log_failure(request_id, "place_resolution", error)
                return self._unavailable(request_id, scope, state)
            if len(candidates) != 1:
                merged["target"] = None
                question_text = (f"Mình thấy {len(candidates)} địa điểm khớp “{update['placeQuery']}”. Bạn muốn tìm quanh cơ sở nào?\n"
                                 + "\n".join(f"{i}. {c['name']}" + (f" — {c['address']}" if c.get("address") else "")
                                             for i, c in enumerate(candidates, 1))) if candidates else (
                    f"Mình chưa tìm thấy “{update['placeQuery']}” trong kho địa điểm hiện có, nên chưa lọc theo khoảng cách được. "
                    "Bạn cho mình tên đầy đủ hoặc cơ sở cụ thể, hoặc phường/xã muốn tìm nhé.")
                merged["pending"] = {**self._pending("TARGET", question_text), "candidates": candidates, "radiusMeters": radius}
                return self._ask(request_id, scope, merged, question_text, data_sources=["CORE_NEARBY"])
            merged["target"] = {**candidates[0], "radiusMeters": radius}
        found = rs.conflicts(merged)
        if found:
            item = found[0]
            label = catalog.label(item["field"]) if catalog else item["field"]
            text = (f"Mình thấy hai điều kiện về {label.lower()} mâu thuẫn: {describe(item['lower'], catalog)} và {describe(item['upper'], catalog)}. "
                    "Bạn muốn chốt mức nào? Các tiêu chí khác mình vẫn giữ nguyên.")
            merged["pending"] = {**self._pending("CONFLICT", text), "fields": [item["field"]]}
            return self._ask(request_id, scope, merged, text)
        stale = rs.incompatible(merged)
        if stale:
            names = "; ".join(describe(c, catalog) for c in stale)
            text = (f"Loại hình bạn vừa chọn không áp dụng được các điều kiện: {names}. "
                    "Bạn đồng ý bỏ các điều kiện này để tìm tiếp, hay muốn giữ loại hình cũ?")
            merged["pending"] = {**self._pending("CATEGORY_CHANGE", text), "fields": [c["field"] for c in stale],
                                 "proposed": rs.without(merged, stale)}
            return self._ask(request_id, scope, merged, text)
        if update.get("dateAmbiguous") and not any(c["field"] == "available_from" for c in merged["constraints"]):
            text = "Bạn dự định dọn vào khoảng ngày nào (ví dụ đầu tháng sau hay một ngày cụ thể)? Mình lọc theo ngày có thể nhận phòng."
            merged["pending"] = self._pending("DATE", text)
            return self._ask(request_id, scope, merged, text)
        within = bool(update.get("withinDisplayed") and scope)
        if not within and not rs.has_scope(merged) and not getattr(self, "_require_search_basics", True):
            text = ("Bạn muốn tìm ở khu vực nào? Cho mình phường/xã và tỉnh/thành phố "
                    "(ví dụ: Phường Hạnh Thông, Thành phố Hồ Chí Minh), hoặc tên trường/nơi làm việc cụ thể nhé.")
            merged["pending"] = self._pending("LOCATION", text)
            return self._ask(request_id, scope, merged, text)
        persist = deepcopy(state) if update.get("hypothetical") and state else merged
        if (scope and state and (update.get("renterProfile") or guidance.consultation_request(question) and (merged.get("renterProfile") or {}).get("persona"))
                and rs.fingerprint(merged | {"sort": merged.get("sort") or "newest"}) == rs.fingerprint(state | {"sort": state.get("sort") or "newest"})
                and not update.get("moreResults") and not MORE_PAGE.search(question)
                and requested_count(question) is None and not rs.RESET.search(question)):
            # A profile answer may contain "muốn thuê". The unchanged query, not a search
            # verb alone, determines whether to keep advising on the displayed shortlist.
            return await self._continue_advice(question, history, request_id, scope, persist)
        return await self._search(question, history, request_id, merged, persist, scope, update)

    async def _continue_advice(self, question, history, request_id, scope, state):
        try:
            if (state or {}).get("renterProfile", {}).get("persona"):
                from homespace_ai.application.renter_profile_advice import answer_profile
                return await answer_profile(self, question, history, request_id, scope, state)
            listings, _ = await self._details(scope, request_id)
            if not listings:
                return AskResult(answer="Các phòng vừa xem hiện không còn hiển thị công khai. Bạn muốn mình tìm lại theo các tiêu chí đã lưu không?",
                    status="NO_RESULTS", citations=[], request_id=request_id, listing_context=self.context([], state))
            evidence = {"readAt": "now", "listings": listings}
            result = await self._present(question, history, request_id, "get_listing_details", evidence, scope, state, ids=None)
            if len(listings) > 1:
                result = await self._advise_main(question, request_id, result, listings, state)
            return result
        except (ListingToolError, GenerationUnavailableError, HTTPException) as error:
            self._log_failure(request_id, "profile_followup", error)
            return self._unavailable(request_id, scope, state)

    def _resolve_location(self, location: dict[str, Any], question: str, history: list[dict[str, Any]]) -> dict[str, str]:
        filters = [{"field": "ward", "op": "eq", "value": location["ward"]}] if location.get("ward") else []
        if location.get("city"):
            filters.append({"field": "city", "op": "eq", "value": location["city"]})
        resolved = resolve_location_filters(filters, question, history, {"ward_id": "TEXT", "city_id": "TEXT"})
        cities, wards, _ = admin_catalog()
        result: dict[str, str] = {}
        for item in resolved:
            if item["field"] == "ward_id":
                result["wardId"], result["ward"] = item["value"], wards[item["value"]][1]
            elif item["field"] == "city_id":
                result["cityId"], result["city"] = item["value"], cities[item["value"]]
        if not result:
            raise LocationClarification("Mình chưa xác định được khu vực bạn nói. Bạn cho mình phường/xã và tỉnh/thành phố nhé.")
        return result

    async def _search(self, question: str, history: list[dict[str, Any]], request_id: str, criteria: dict[str, Any],
                      persist: dict[str, Any], scope: list[str], update: dict[str, Any]) -> AskResult:
        # The page size is the customer's stated count (or the default); a model limit may only shrink it.
        limit = search_limit(question, self.settings)
        if not requested_count(question) and update.get("limit"):
            limit = min(limit, update["limit"])
        within = bool(update.get("withinDisplayed") and scope)
        if not within and getattr(self, "_require_search_basics", True):
            missing = guidance.required_before_search(criteria)
            if missing:
                pending = deepcopy(criteria)
                pending["pending"] = {**self._pending("INTAKE", ""), "fields": missing[:2]}
                answer = self._ask(request_id, scope, pending, guidance.intake_question(missing, criteria))
                answer.status = "NEEDS_CLARIFICATION"
                answer.suggested_questions = guidance.suggested_questions(pending)
                return answer
        more = bool(update.get("moreResults") or MORE_PAGE.search(question))
        current = rs.fingerprint(criteria)
        exclude = criteria["shown"]["ids"] if more and criteria["shown"]["fingerprint"] == current else []
        payload = rs.core_request(criteria, limit=limit, scope_ids=scope if within else None, exclude_ids=exclude)
        started = time.perf_counter()
        try:
            result = await self.tools.search_v2(payload)
        except ListingSearchRejected as error:
            self._log_failure(request_id, "core_search", error, "search_listings", reason=error.reason)
            if error.reason == "TARGET_UNAVAILABLE":
                retry = deepcopy(persist)
                retry["target"] = None
                text = "Địa điểm đã chọn hiện không còn hợp lệ trong kho dữ liệu, nên mình chưa lọc theo khoảng cách được. Bạn chọn lại trường/cơ sở nhé."
                retry["pending"] = self._pending("TARGET", text)
                return self._ask(request_id, scope, retry, text, data_sources=["CORE_NEARBY"])
            return self._plan_rejected(request_id, scope, self._base, error.reason, error.field, error.allowed)
        except (ListingToolError, HTTPException, ValueError, TypeError, KeyError) as error:
            self._log_failure(request_id, "core_search", error, "search_listings")
            return self._unavailable(request_id, scope, self._base)
        logger.info("listing_search_result", request_id=request_id, outcome="RESULTS" if result["listingIds"] else "NO_RESULTS",
                    filters=len(payload["where"]["all"]), nearby=len(payload.get("nearbyAll") or []), total=result["total"],
                    unknown=result["unknownTotal"], returned=len(result["listingIds"]), within_scope=within, more=more,
                    payload_bytes=len(json.dumps(payload, ensure_ascii=False).encode()), latency_ms=round((time.perf_counter() - started) * 1000))
        ids = result["listingIds"]
        if not ids:
            if not more and criteria.get("target") and scope:
                from homespace_ai.application.nearby_search_fallback import alternatives
                fallback = await alternatives(self, request_id, criteria, persist, scope)
                if fallback:
                    return fallback
            empty = self._no_results(request_id, persist, criteria, result, more=bool(exclude), scope=scope)
            if not more and hasattr(self.tools, "extra_listings"):
                ref_block = await self._empty_reference_links(criteria, payload)
                if ref_block:
                    empty.answer += "\n\n" + ref_block
            return empty
        full, gone = await self._details(ids, request_id)
        allowed = rs.categories(criteria)
        if allowed:
            full = [item for item in full if item.get("category") in allowed]
        from homespace_ai.application.listing_street import excluded_street_mentions, street_variants
        excluded_names = excluded_street_mentions(question)
        excluded_streets = [
            fold_text(variant)
            for name in excluded_names
            for variant in street_variants(name)
        ]
        def _on_excluded_street(item: dict[str, Any]) -> bool:
            if not excluded_streets:
                return False
            addr = item.get("address") or {}
            haystack = fold_text(" ".join(str(x or "") for x in (addr.get("street"), addr.get("display"), item.get("title"))))
            return any(st in haystack for st in excluded_streets)
        excluded_removed_ids: list[str] = []
        if excluded_streets:
            kept_full = []
            for item in full:
                if _on_excluded_street(item):
                    excluded_removed_ids.append(item["id"])
                else:
                    kept_full.append(item)
            full = kept_full
        other_area: list[dict[str, Any]] = []
        approx_far_only = False
        approx_target = self._approx_rent_target(criteria)
        if approx_target is not None:
            if not criteria.get("sort"):
                full.sort(key=lambda item: abs((self._listing_rent(item) or approx_target) - approx_target))
            if len(full) > 1:
                max_near = approx_target * Decimal("1.3")
                near = [item for item in full if (rent := self._listing_rent(item)) is None or rent <= max_near]
                far = [item for item in full if item not in near]
                if near and far:
                    full = near
                    other_area = far[:4]
                elif not near and far:
                    approx_far_only = True
        listings = [compact_search_listing(item) for item in full]
        if not listings:
            return self._no_results(request_id, persist, criteria, {**result, "total": 0}, changed=len(gone))
        shown_ids = [item["id"] for item in listings]
        persist = rs.record_shown(persist, shown_ids, more=more)
        all_checked = len(ids) >= result["total"]
        if all_checked and (excluded_removed_ids or other_area or gone):
            effective_total = len(listings)
        elif excluded_removed_ids or other_area:
            effective_total = max(len(listings), result["total"] - len(excluded_removed_ids) - len(other_area))
        else:
            effective_total = result["total"]
        extra_matches: list[dict[str, Any]] = []
        remaining_count = effective_total - (len(persist["shown"]["ids"]) if more else len(listings))
        if not more and not within and hasattr(self.tools, "extra_listings"):
            if remaining_count > 0:
                try:
                    excluded_extra = list(dict.fromkeys(shown_ids + excluded_removed_ids + [item["id"] for item in other_area]))
                    extra_payload = rs.core_request(criteria, limit=min(remaining_count, 4), exclude_ids=excluded_extra, evidence=False)
                    extra_full = await self.tools.extra_listings(extra_payload, limit=min(remaining_count, 4))
                    if allowed:
                        extra_full = [item for item in extra_full if item.get("category") in allowed]
                    if excluded_streets:
                        extra_full = [item for item in extra_full if not _on_excluded_street(item)]
                    if approx_target is not None:
                        max_near = approx_target * Decimal("1.3")
                        for item in extra_full:
                            rent = self._listing_rent(item)
                            if rent is not None and rent > max_near:
                                if len(other_area) < 4:
                                    other_area.append(item)
                            else:
                                extra_matches.append(item)
                    else:
                        extra_matches = extra_full[:4]
                except (ListingToolError, HTTPException, ValueError, TypeError, KeyError):
                    extra_matches = []
            elif not other_area and criteria.get("location") and (
                    any(c.get("strength") == "hard" for c in criteria.get("constraints") or [])
                    or criteria.get("target") or criteria.get("nearby") or criteria.get("alternatives")):
                try:
                    area_state = rs.empty_state() | {"location": criteria["location"]}
                    area_exclude = list(dict.fromkeys(shown_ids + excluded_removed_ids))
                    area_payload = rs.core_request(area_state, limit=4, exclude_ids=area_exclude, evidence=False)
                    area_candidates = await self.tools.extra_listings(area_payload, limit=4)
                    if excluded_streets:
                        area_candidates = [item for item in area_candidates if not _on_excluded_street(item)]
                    other_area = area_candidates[:4]
                except (ListingToolError, HTTPException, ValueError, TypeError, KeyError):
                    other_area = []
        checks = {item["listingId"]: item for item in result["evidence"]}
        for item in listings:
            proof = checks.get(item["id"])
            if proof:
                item["criteriaChecks"] = [{"criterion": self._check_label(c["fields"]), "status": c["status"], "actual": c["actual"]}
                                          for c in proof["checks"]]
                if proof.get("targetDistanceMeters") is not None:
                    item["targetDistanceMeters"] = proof["targetDistanceMeters"]
        evidence: dict[str, Any] = {
            "total": effective_total, "unknownTotal": result["unknownTotal"], "readAt": result.get("readAt"),
            "requestedCriteria": criteria_lines(criteria, self.catalog),
            "preferences": [describe(c, self.catalog) for c in criteria["constraints"] if c["strength"] == "preference"],
            "unsupportedNeeds": [next((u.get("reason") for u in (self.catalog.unsupported if self.catalog else []) if u["code"] == x["code"]), x["code"])
                                 for x in criteria.get("unsupported") or []],
            "contextMissing": result["contextMissing"], "listings": listings,
            "extraMatches": extra_matches, "otherAreaListings": other_area,
            "target": {"name": criteria["target"]["name"], "distanceType": "STRAIGHT_LINE"} if criteria.get("target") else None,
            "requestedCount": requested_count(question), "resultLimit": limit, "unavailableListings": len(gone),
            "withinDisplayed": within, "moreResults": more, "keyword": criteria.get("keyword"),
            "shownSoFar": len(persist["shown"]["ids"]) if more else len(listings),
        }
        from homespace_ai.application.search_summary import lines as summary_lines
        evidence["criteriaSummary"] = summary_lines(criteria, self.catalog)
        evidence["hasFuturePlans"] = bool(criteria.get("futurePlans"))
        evidence["approxFarOnly"] = approx_far_only
        evidence["addedFields"] = self._added_fields(self._base, criteria)
        distances = {item["id"]: item["targetDistanceMeters"] for item in listings if item.get("targetDistanceMeters") is not None}
        answer = await self._present(question, history, request_id, "search_listings", evidence, scope, persist, ids=shown_ids,
                                     table_source=full, distances=distances)
        seen_boundary = rs.boundary_exclusions(persist)
        displayed_ids = answer.listing_ids
        displayed = [item for identifier in displayed_ids for item in full if item["id"] == identifier]
        allow_boundary = rs.boundary_turn(self._base, criteria, more=more, within=within)
        if not within:
            persist["boundaryArea"] = rs.boundary_area(criteria)
            answer.listing_context = self.context(answer.listing_ids, persist)
        eligible_boundary = value_advice.eligible(question, criteria, payload, displayed, more=more, within=within)
        boundary_check = {"status": "SKIPPED", "reason": "PAGINATION" if more else "DISPLAYED_SCOPE" if within
                          else "SAME_AREA" if not allow_boundary else "INELIGIBLE" if not eligible_boundary
                          else "HISTORY_LIMIT" if len(seen_boundary) >= 40 else "GENERATOR_UNAVAILABLE"}
        advice = None
        if answer.status == "ANSWERED" and displayed and hasattr(self.generative_client, "generate_value_advice"):
            try:
                async with asyncio.timeout(value_advice_timeout_seconds()):
                    boundary, candidates = {"candidateIds": []}, []
                    if allow_boundary and len(seen_boundary) < 40 and eligible_boundary:
                        boundary_check = {"status": "CHECKING", "reason": "CANDIDATE_LOOKUP", "candidateCount": 0}
                        try:
                            boundary = await self.tools.value_opportunity(payload, displayed_ids, seen_boundary)
                            if hasattr(self.tools, "expand_boundary_candidates"):
                                boundary = await self.tools.expand_boundary_candidates(payload, boundary, displayed_ids, seen_boundary)
                            boundary_check["candidateCount"] = len(boundary["candidateIds"])
                            ceiling = value_advice.number(boundary.get("budgetCeiling") or 0)
                            maximum = value_advice.number(boundary.get("maxExtraMonthly") or 0)
                            comparable = (ceiling > 0 and 0 < maximum <= value_advice.max_extra_monthly(ceiling))
                            if comparable:
                                boundary_check["maxExtraMonthly"] = int(maximum)
                            if not comparable:
                                boundary_check.update(status="UNAVAILABLE", reason="BUDGET_NOT_COMPARABLE")
                            elif not boundary["candidateIds"]:
                                boundary_check.update(status="NO_CANDIDATES", reason="EMPTY_CANDIDATE_POOL")
                            semaphore = asyncio.Semaphore(4)
                            async def read_candidate(identifier):
                                async with semaphore:
                                    try:
                                        return await self.tools.detail(identifier)
                                    except ListingToolError as error:
                                        if error.status_code in {404, 410} or str(error) == "Listing is no longer public":
                                            return None
                                        raise
                            candidates = [item for item in await asyncio.gather(
                                *(read_candidate(identifier) for identifier in boundary["candidateIds"]))
                                if item is not None and not _on_excluded_street(item)]
                            boundary_check["readCount"] = len(candidates)
                        except (ListingToolError, HTTPException) as error:
                            self._log_failure(request_id, "boundary_candidates", error, "find_value_opportunity")
                            boundary_check.update(status="UNAVAILABLE", reason="CANDIDATE_LOOKUP_FAILED")
                            boundary, candidates = {"candidateIds": []}, []
                    advice = await value_advice.evaluate(question, criteria | {"requestToday": self.today().isoformat()}, displayed,
                        candidates, boundary, self.generative_client, self.catalog, recommend_main=True)
                main, suggestion = (advice or {}).get("main"), (advice or {}).get("boundary")
                if boundary_check["status"] == "CHECKING":
                    boundary_check.update((advice or {}).get("boundaryOutcome") or
                                          {"status": "UNAVAILABLE", "reason": "MISSING_ASSESSMENT"})
                    if boundary_check["status"] != "SUGGESTED" and len(candidates) < boundary_check["candidateCount"]:
                        boundary_check.update(status="UNAVAILABLE", reason="CANDIDATE_NO_LONGER_PUBLIC")
                if main:
                    if len(displayed) > 1:
                        answer.answer += "\n\n" + value_advice.render_main(main, displayed)
                    selected = next(item for item in displayed if item["id"] == main["listingId"])
                    preference_note = value_advice.rent_preference_note(selected, criteria)
                    if preference_note:
                        answer.answer += "\n\n" + preference_note
                    if len(displayed) > 1 or preference_note:
                        answer.listing_context["mainRecommendation"] = {"listingId": main["listingId"],
                            "fields": [reason["field"] for reason in main["reasons"]]}
                elif advice and value_advice.preferred_monthly_rent(criteria) is not None:
                    preferred = value_advice.preferred_monthly_rent(criteria)
                    closest = next(
                        (
                            item for item in displayed
                            if (rent := self._listing_rent(item)) is not None
                            and preferred is not None
                            and abs(rent - preferred) <= max(Decimal("1000000"), preferred * Decimal("0.20"))
                        ),
                        None,
                    )
                    if closest is not None:
                        preference_note = value_advice.rent_preference_note(closest, criteria)
                        if preference_note:
                            answer.answer += "\n\n" + preference_note
                    else:
                        ref_noun = "bảng trên" if "| Tiêu chí |" in answer.answer else "danh sách trên"
                        answer.answer += f"\n\nMình chưa có lựa chọn đủ thuyết phục để đề xuất so với mức thuê bạn dự kiến; {ref_noun} vẫn cho thấy giá từng tin để bạn cân nhắc."
                if suggestion:
                    answer.answer += "\n\n" + value_advice.render(suggestion, displayed, boundary)
                    persist = rs.record_boundary(persist, suggestion["listingId"])
                    answer.listing_context["valueSuggestion"] = {"listingId": suggestion["listingId"]}
                logger.info("listing_value_comparison", request_id=request_id, suggested=bool(suggestion), main_selected=bool(main), displayed=len(displayed))
            except (ListingToolError, GenerationUnavailableError, HTTPException, TimeoutError, ValueError, TypeError, KeyError) as error:
                # Optional advice failing must never discard valid main results or widen criteria.
                self._log_failure(request_id, "value_comparison", error, "find_value_opportunity")
                if boundary_check["status"] in {"CHECKING", "SUGGESTED"}:
                    boundary_check.update(status="UNAVAILABLE", reason="COMPARISON_FAILED")
            feedback = value_advice.render_no_boundary(boundary_check)
            if feedback and not consultation.source_quotes(persist):
                answer.answer += "\n\n" + feedback
            followup = guidance.followup_question(persist) if not more else None
            context_note, context_question = consultation.parts(advice, persist)
            if context_note and not more:
                answer.answer += "\n\n" + context_note
            if consultation.source_quotes(persist):
                followup = (context_question or followup) if not more else None
            if followup:
                answer.answer += "\n\n" + followup
                persist["guidanceAsked"] = list(dict.fromkeys((persist.get("guidanceAsked") or []) + [followup]))[-6:]
            references = {key: answer.listing_context[key] for key in ("mainRecommendation", "valueSuggestion") if key in answer.listing_context}
            answer.listing_context = self.context(answer.listing_ids, persist) | references
        answer.listing_context["boundaryCheck"] = boundary_check
        logger.info("listing_boundary_check", request_id=request_id, **boundary_check)
        answer.listing_context["hasMore"] = effective_total > (len(persist["shown"]["ids"]) if more else len(displayed_ids))
        answer.answer_context = AnswerContext("LISTING", "SEARCH", [], displayed_ids).metadata()
        return answer

    def _check_label(self, fields: list[str]) -> str:
        if not fields:
            return "điều kiện"
        first = fields[0]
        if first.startswith("nearby.target:"):
            return "khoảng cách tới địa điểm đã chọn"
        if first.startswith("nearby."):
            code = first.partition(".")[2]
            return next((k.get("label") for k in (self.catalog.kinds if self.catalog else []) if k["code"] == code), "tiện ích xung quanh")
        return "; ".join(self.catalog.label(f) if self.catalog else f for f in fields)

    async def _details(self, ids: list[str], request_id: str) -> tuple[list[dict[str, Any]], list[str]]:
        """Fresh public facts. A listing hidden/expired since the search is skipped, not fatal."""
        listings, gone = [], []
        for value in list(dict.fromkeys(ids)):
            try:
                listings.append(await self.tools.detail(value))
            except ListingToolError as error:
                if error.status_code in {404, 410} or str(error) == "Listing is no longer public":
                    gone.append(value)
                    continue
                raise
        if gone:
            logger.info("listing_detail_skipped", request_id=request_id, skipped=len(gone))
        return listings, gone

    async def _present(self, question: str, history: list[dict[str, Any]], request_id: str, tool: str,
                       evidence: dict[str, Any], scope: list[str], state: dict[str, Any] | None,
                       ids: list[str] | None, table_source: list[dict[str, Any]] | None = None,
                       distances: dict[str, int] | None = None) -> AskResult:
        ids = ids or [item["id"] for item in evidence["listings"]]
        is_known_selection = bool(scope) and tool != "search_listings" and all(value in scope for value in ids)
        references = scope if is_known_selection else ids
        evidence["selectionScope"] = [{"listingId": value, "position": index} for index, value in enumerate(references, 1)]
        evidence["recentUserRequests"] = [item["content"][:1200] for item in history[-8:] if item.get("role") == "user"]
        evidence["scopeOnly"] = is_known_selection
        evidence["mainRecommendationManaged"] = len(evidence["listings"]) > 1
        if state:
            evidence["confirmedCriteria"] = {key: state.get(key) for key in
                ("constraints", "context", "needs", "valuePriorities", "renterProfile")}
        result_context = self.context(references, state)
        count_notice = self._count_notice(evidence) if tool == 'search_listings' else ''

        # Tables use full public details: search previews omit rows and must not render as "không có".
        full = {item["id"]: item for item in (table_source if table_source is not None else evidence["listings"])}
        recommend = bool(RECOMMENDATION.search(question))
        wants_table = bool(TABLE_REQUEST.search(question))
        sections = requested_sections(question, search_page=tool == "search_listings")
        focus = listing_focus(question, sections)
        from homespace_ai.application.listing_table import only_charge_types
        charge_types = only_charge_types(question)
        answer_meta = AnswerContext("LISTING", "SEARCH" if tool == "search_listings" else focus, sections, references).metadata()
        # Multiple results are always tabular on follow-up comparisons/advice; for follow-up
        # searches, only render a fresh full table when the result set changed substantially.
        more_search = bool(evidence.get("moreResults") or MORE_PAGE.search(question))
        if tool == "search_listings":
            show_table = self._should_render_search_table(
                ids, scope, more=more_search, wants_table=wants_table, sections=sections,
            )
        else:
            show_table = len(full) > 1 or bool(full) and wants_table

        active_fields = {c.get("field") for c in (state or {}).get("constraints") or [] if isinstance(c, dict) and c.get("field")}
        added_fields = set(evidence.get("addedFields") or ())

        def table_for(selected: list[str]) -> str:
            rows = [full[value] for value in selected if value in full] or [full[value] for value in ids if value in full]
            return listing_table(rows, references, sections, distances, compact=tool != "search_listings" and bool(sections), charge_types=charge_types, context_question=question, active_fields=active_fields) if show_table else ""

        def summary_for(selected: list[str]) -> str:
            rows = [full[value] for value in selected if value in full] or [full[value] for value in ids if value in full]
            return listing_summary_list(
                rows, references, previous_scope=scope, distances=distances,
                context_question=question, active_fields=active_fields, added_fields=added_fields,
            )

        # Every search page (first hit, "xem thêm", refinements) uses deterministic presentation;
        # follow-up refinements with little/no result change use concise links instead of repeating the full table.
        if tool == "search_listings" and not recommend and (
                evidence.get("moreResults") or MORE_PAGE.search(question) or not ADVICE_REQUEST.search(question)):
            body = table_for(ids) if show_table else summary_for(ids)
            return AskResult(answer=self._browse_answer(question, evidence, body, compact_links=not show_table, previous_scope=scope),
                             status="ANSWERED", citations=[], request_id=request_id, listing_context=result_context, listing_ids=ids)
        if tool != "search_listings" and show_table:
            evidence["tableRendered"] = section_labels(sections) or ["Thông tin chính"]
            return AskResult(answer=self._table_answer(sections, len(full), table_for(ids)), status="ANSWERED",
                             citations=[], request_id=request_id, listing_context=result_context, listing_ids=ids, answer_context=answer_meta)
        parking_answer = None if recommend else self._parking_answer(question, evidence["listings"], references)
        if parking_answer is not None:
            if count_notice:
                parking_answer = count_notice + '\n' + parking_answer
            if show_table:
                parking_answer += "\n\n" + table_for(ids)
            elif tool == "search_listings":
                parking_answer += "\n\n" + summary_for(ids)
            return AskResult(answer=parking_answer, status="ANSWERED", citations=[], request_id=request_id,
                             listing_context=result_context, listing_ids=ids)
        if show_table:
            evidence["tableRendered"] = section_labels(sections) or ["Thông tin chính"]
        try:
            generated = await self.generative_client.generate_listing_answer(question=question, evidence=evidence)
            if any(value not in ids for value in generated.listing_ids):
                raise GenerationUnavailableError("Unknown listing reference.", retryable=False)
            raw = customer_listing_text(generated.answer)
            if show_table:
                raw = strip_tables(raw)
            if evidence["mainRecommendationManaged"]:
                raw = without_managed_choice(raw)
            selected_ids = list(dict.fromkeys(generated.listing_ids))
            if show_table:
                selected_ids = ids  # A follow-up comparison keeps every current column; advice is separate.
            if tool == 'search_listings' and requested_count(question) is not None:
                selected_ids = ids  # Explicit page size applies to cards too, not just model prose references.
            raw = re.sub(r"\[([^\]]+)\]\(/rent/[0-9a-fA-F-]{36}\)", r"\1", raw)
            raw = re.sub(r"(?:https?://[^\s/]+)?/rent/[0-9a-fA-F-]{36}", "", strip_images(raw))
        except GenerationUnavailableError as error:
            self._log_failure(request_id, "answer_generation", error, tool)
            return AskResult(answer="Mình đã kiểm tra tin đăng, nhưng chưa thể tạo câu trả lời trọn vẹn lúc này. "
                                    "Bạn thử lại hoặc hỏi ít tiêu chí hơn nhé.",
                             status="GENERATION_UNAVAILABLE", citations=[], request_id=request_id, listing_context=result_context)
        if show_table:
            raw += "\n\n" + table_for(selected_ids)
        elif tool == "search_listings":
            raw += "\n\n" + summary_for(selected_ids or ids)
        if count_notice:
            raw = count_notice + '\n' + raw
        return AskResult(answer=raw.strip(), status="ANSWERED", citations=[], request_id=request_id,
                         listing_context=result_context, listing_ids=selected_ids)

    # ------------------------------------------------------------------ outcomes

    @staticmethod
    def _pending(kind: str, question: str) -> dict[str, Any]:
        return {"type": kind, "question": question[:600], "fields": [], "candidates": [], "radiusMeters": None, "proposed": None}

    def _ask(self, request_id: str, scope: list[str], state: dict[str, Any], text: str,
             data_sources: list[str] | None = None) -> AskResult:
        from homespace_ai.application.search_summary import lines as summary_lines
        noted = summary_lines(state, self.catalog)
        if noted and state.get("pending", {}) and state["pending"]["type"] in {"LOCATION", "TARGET", "DATE"}:
            text += "\nMình đã ghi nhận: " + "; ".join(noted) + "."
        logger.info("listing_plan_outcome", request_id=request_id, outcome="CLARIFY", pending=(state.get("pending") or {}).get("type"))
        return AskResult(answer=text, status="ANSWERED", citations=[], request_id=request_id,
                         listing_context=self.context(scope, state), data_sources=data_sources or [])

    async def _model_clarification(self, question: str, history: list[dict], request_id: str, scope: list[str], state: dict[str, Any] | None,
                             arguments: dict[str, Any]) -> AskResult:
        kept = deepcopy(state) if state else rs.empty_state()
        missing = arguments.get("missing") or ["OTHER"]
        if self.catalog:
            # Model tool choice never determines whether already-stated facts are remembered.
            update = normalize(question, {"constraints": [], "context": {}, "location": {}}, self.catalog, state, self.today())
            if not update.get("hypothetical"):
                kept = rs.merge(kept, update, question)
            try:
                location = (self._resolve_location(update["location"], question, history) if update.get("location")
                            else guidance.explicit_location(question, history))
                if location:
                    kept["location"] = location
            except LocationClarification as error:
                kept["pending"] = self._pending("LOCATION", str(error))
                kept["pending"]["locationQuery"] = error.location_query
                result = self._ask(request_id, scope, kept, str(error))
                result.status = "NEEDS_CLARIFICATION"
                return result
            if getattr(self, "_require_search_basics", True):
                needed = guidance.required_before_search(kept)
                if needed:
                    text = guidance.intake_question(needed, kept)
                    kept["pending"] = {**self._pending("INTAKE", text), "fields": needed[:2]}
                    result = self._ask(request_id, scope, kept, text)
                    result.status = "NEEDS_CLARIFICATION"
                    return result
                if set(missing) <= {"LOCATION", "CATEGORY", "BUDGET", "OCCUPANTS", "CONTEXT"}:
                    return await self._apply(question, history, request_id, kept, update, scope)
        kind = "LOCATION" if "LOCATION" in missing else "TARGET" if "TARGET" in missing else "DATE" if "DATE" in missing else "MODEL"
        text = arguments["question"]
        if arguments.get("options"):
            text += "\n" + "\n".join(f"- {option}" for option in arguments["options"])
        kept["pending"] = self._pending(kind, text)
        return self._ask(request_id, scope, kept, text)

    def _plan_rejected(self, request_id: str, scope: list[str], state: dict[str, Any] | None, reason: str,
                       field: str | None, allowed: list[str]) -> AskResult:
        label = self.catalog.label(field) if self.catalog and field else "một điều kiện"
        if reason in {"NEARBY_UNAVAILABLE"}:
            text = "Dữ liệu tiện ích xung quanh hiện chưa sẵn sàng cho điều kiện này, nên mình không lọc thay bằng tiêu chí khác. Bạn muốn tìm theo khu vực và các điều kiện còn lại không?"
        elif reason in {"TOO_COMPLEX"}:
            text = "Yêu cầu có quá nhiều điều kiện cùng lúc để lọc chính xác. Bạn ưu tiên giữ những điều kiện nào trước?"
        elif reason == "INVALID_VALUE" and allowed and self.catalog and field:
            options = ", ".join(self.catalog.value_label(field, value) for value in allowed[:8])
            text = f"Mình chưa hiểu đúng giá trị cho “{label}”. Các lựa chọn hợp lệ: {options}. Bạn chọn giúp mình nhé?"
        else:
            text = f"Mình chưa chuyển được điều kiện “{label}” thành bộ lọc chính xác, nên chưa tìm để tránh trả kết quả sai. Bạn diễn đạt lại điều kiện này giúp mình nhé?"
        logger.info("listing_plan_outcome", request_id=request_id, outcome="PLAN_REJECTED", reason=reason, field=field)
        return AskResult(answer=text, status="ANSWERED", citations=[], request_id=request_id,
                         listing_context=self.context(scope, state))

    def _no_results(self, request_id: str, persist: dict[str, Any], criteria: dict[str, Any], result: dict[str, Any],
                    *, more: bool = False, changed: int = 0, scope: list[str] | None = None) -> AskResult:
        from homespace_ai.application.search_summary import lines as summary_lines
        lines = summary_lines(criteria, self.catalog)
        if more:
            text = "Mình đã hiển thị hết các tin khớp đủ tiêu chí hiện tại; không còn tin khác để xem thêm."
        else:
            text = "Mình chưa thấy tin đang hiển thị nào khớp đủ các điều kiện bạn đặt"
            text += (":\n" + "\n".join("- " + line for line in lines)) if lines else "."
        if changed:
            text += f"\n{changed} tin vừa tìm thấy đã đổi trạng thái hoặc không còn công khai, nên mình không đưa ra."
        if result.get("unknownTotal"):
            text += (f"\nCó {result['unknownTotal']} tin chưa đủ dữ liệu để xác nhận một số điều kiện (ví dụ chưa khai báo hoặc chưa có dữ liệu xung quanh), "
                     "nên mình không xếp chúng là phù hợp.")
        missing = {"occupants": "số người ở", "motorbikes": "số xe máy", "cars": "số ô tô", "electricityKwh": "lượng điện dùng mỗi tháng",
                   "waterM3": "lượng nước dùng mỗi tháng"}
        if result.get("contextMissing"):
            text += "\nĐể tính đúng chi phí, bạn cho mình biết thêm " + ", ".join(missing.get(m, m) for m in result["contextMissing"]) + "."
        if criteria.get("unsupported"):
            text += "\nMột số mong muốn (như yên tĩnh, an ninh) chưa có dữ liệu để lọc, mình chỉ ghi nhận chứ không dùng để loại tin."
        if not more:
            text += "\n\nMình không tự nới điều kiện. Bạn muốn đổi điều kiện nào (ví dụ tăng ngân sách, bỏ một tiện ích hay mở rộng khu vực)? Các điều kiện còn lại mình giữ nguyên."
        state = deepcopy(persist)
        if more:
            state["pending"] = None
            nav = state.get("pageHistory") or {}
            pages = nav.get("pages") or []
            references = pages[nav["index"]] if pages and nav.get("fingerprint") == rs.fingerprint(state) else scope or []
            return AskResult(answer=text + "\nBạn có thể nói “quay lại” để xem nhóm trước hoặc “xem lại nhóm phòng đầu tiên”.",
                status="ANSWERED", citations=[], request_id=request_id, listing_context=self.context(references, state) | {"hasMore": False},
                answer_context=AnswerContext("LISTING", "PAGE_END", [], references).metadata(),
                suggested_questions=["Quay lại", "Xem lại nhóm phòng đầu tiên", "Các phòng trên có những tiện ích nào xung quanh?"])
        state["pending"] = self._pending("EMPTY_RESULT", "Bạn muốn đổi điều kiện nào?")
        logger.info("listing_plan_outcome", request_id=request_id, outcome="NO_RESULTS", unknown=result.get("unknownTotal"))
        return AskResult(answer=text, status="NO_RESULTS", citations=[], request_id=request_id,
                         listing_context=self.context([], state))

    def _clarify(self, request_id: str, scope: list[str], state: dict[str, Any] | None) -> AskResult:
        answer = (f"Bạn đang muốn chọn trong {len(scope)} tin vừa xem, hay tìm thêm tin mới? "
                  "Nếu hỏi một tin cụ thể, bạn cho mình số thứ tự trong danh sách nhé." if scope else
                  "Bạn cho mình biết khu vực muốn tìm (phường/xã, tỉnh/thành hoặc trường/nơi làm việc cụ thể) và nhu cầu chính nhé, để mình kiểm tra đúng tin đăng.")
        return AskResult(answer=answer, status="ANSWERED", citations=[], request_id=request_id,
                         listing_context=self.context(scope, state))

    @staticmethod
    def _log_failure(request_id: str, stage: str, error: Exception, tool: str | None = None, reason: str | None = None) -> None:
        # Do not log prompts, bearer tokens, provider bodies, user history or public listing data.
        logger.warning("listing_request_failed", request_id=request_id, stage=stage,
                       error_type=type(error).__name__, tool=tool, reason=reason,
                       http_status=getattr(error, "status_code", None))

    def _unavailable(self, request_id: str, scope: list[str] | None = None, state: dict[str, Any] | None = None) -> AskResult:
        return AskResult(answer="Mình chưa kiểm tra được tin đăng trực tiếp lúc này, nên không muốn đoán thông tin cho bạn. Bạn thử lại sau ít phút nhé.",
                         status="TOOL_UNAVAILABLE", citations=[], request_id=request_id,
                         listing_context=self.context(scope or [], state) if scope or state else None)

    # ------------------------------------------------------------------ templates

    @staticmethod
    def _is_browse_query(question: str) -> bool:
        return bool(VietnamesePattern(r"\s*(?:tìm|kiếm|cho (?:tôi|mình) xem)\b").match(question)) and not bool(
            VietnamesePattern(r"so sánh|bao nhiêu|cho (?:tôi|mình) biết|chi tiết|đặt cọc|tiền cọc|\bphí\b|"
                              r"nội thất|tiện ích|điều kiện thuê|lịch xem|tính thế nào|nên chọn|tư vấn|gợi ý|phù hợp nhất").search(question))

    @staticmethod
    def _table_answer(sections: list[str], count: int, table: str) -> str:
        if sections:
            intro = "Mình đối chiếu " + ", ".join(label.lower() for label in section_labels(sections)) + \
                    (" của các tin đang xét:" if count > 1 else " của tin này:")
        else:
            intro = f"Mình đặt {count} tin cạnh nhau để bạn dễ xem điểm khác biệt:" if count > 1 else "Thông tin chính của tin này:"
        return intro + "\n\n" + table

    @staticmethod
    def _count_notice(evidence: dict[str, Any]) -> str:
        requested = evidence.get('requestedCount')
        if not requested:
            return ''
        shown = len(evidence['listings'])
        limit = evidence.get('resultLimit', shown)
        if requested > limit:
            return f'Bạn yêu cầu {requested} tin; mỗi lượt hiện tối đa {limit} tin, nên mình hiển thị {shown} tin trước.'
        total = evidence.get('total', shown)
        if total < requested:
            return f'Bạn yêu cầu {requested} tin nhưng hiện chỉ có {total} tin khớp các tiêu chí.'
        return ''

    async def _empty_reference_links(self, criteria: dict[str, Any], payload: dict[str, Any]) -> str:
        """On NO_RESULTS, suggest up to 4 reference links (slightly above budget, nearby wards, or same area)."""
        blocks: list[str] = []
        seen_ids: set[str] = set()
        if criteria.get("boundaryAdvice") != "DENY":
            budget_c = next(
                (c for c in criteria.get("constraints") or []
                 if c.get("strength") == "hard" and c.get("op") in {"lt", "lte"}
                 and c.get("field") in {"rent.monthly_amount", "price_amount"}),
                None,
            )
            if budget_c:
                ceiling = value_advice.number(budget_c.get("value") or 0)
                extra = value_advice.max_extra_monthly(ceiling)
                leaves = (payload.get("where") or {}).get("all")
                if ceiling > 0 and extra > 0 and isinstance(leaves, list):
                    new_leaves = [deepcopy(l) for l in leaves
                                  if not (isinstance(l, dict) and l.get("field") == budget_c["field"]
                                          and l.get("op") in {"lt", "lte"})]
                    new_leaves.append({"field": budget_c["field"], "op": "gte" if budget_c["op"] == "lt" else "gt",
                                       "value": str(int(ceiling))})
                    new_leaves.append({"field": budget_c["field"], "op": "lte", "value": str(int(ceiling + extra))})
                    near_payload = {**deepcopy(payload), "where": {"all": new_leaves}, "limit": 4, "evidence": False}
                    try:
                        near_items = await self.tools.extra_listings(near_payload, limit=4)
                        if near_items:
                            seen_ids.update(item["id"] for item in near_items)
                            header = "**Nếu bạn có thể cân nhắc nhỉnh ngân sách thêm một chút, các lựa chọn sau vẫn đáp ứng đầy đủ những yêu cầu còn lại:**"
                            blocks.append("\n".join([header] + [listing_link_line(item) for item in near_items[:4]]))
                    except (ListingToolError, HTTPException, ValueError, TypeError, KeyError):
                        pass
        cat_labels = {"ROOM": "Phòng trọ", "APARTMENT": "Căn hộ", "HOUSE": "Nhà nguyên căn"}

        def _requested_cat_text(cat_list: list[dict[str, Any]]) -> str:
            vals: list[str] = []
            for c in cat_list:
                v = c.get("value")
                items = v if isinstance(v, list) else [v]
                for code in items:
                    label = cat_labels.get(str(code).upper())
                    if label and label not in vals:
                        vals.append(label)
            return "/".join(vals)

        def _found_cat_text(items: list[dict[str, Any]]) -> str:
            vals: list[str] = []
            for item in items:
                label = cat_labels.get(str(item.get("category") or "").upper())
                if label and label not in vals:
                    vals.append(label)
            return ", ".join(vals)

        target = criteria.get("target")
        if not blocks and target and target.get("placeId"):
            old_r = target.get("radiusMeters") or 2000
            old_r_label = f"{old_r / 1000:g}".replace(".", ",")
            target_name = target.get("name", "địa điểm bạn chọn")
            if old_r < 5000:
                try:
                    wider = deepcopy(criteria)
                    wider["target"]["radiusMeters"] = 5000
                    wider["nearby"] = []
                    wider["sort"] = "target_distance"
                    wider_items = [item for item in await self.tools.extra_listings(rs.core_request(wider, limit=4, evidence=False), limit=4)
                                   if item["id"] not in seen_ids]
                    if wider_items:
                        seen_ids.update(item["id"] for item in wider_items)
                        header = f"**Trong bán kính {old_r_label} km quanh {target_name} chưa có tin khớp, bạn có thể tham khảo các tin phù hợp trong bán kính 5 km:**"
                        blocks.append("\n".join([header] + [listing_link_line(item) for item in wider_items[:4]]))
                except (ListingToolError, HTTPException, ValueError, TypeError, KeyError):
                    pass
            if not blocks:
                try:
                    cat_constraints = [deepcopy(c) for c in (criteria.get("constraints") or []) if c.get("field") == "category"]
                    switched_category = False
                    relaxed_target = rs.empty_state() | {
                        "target": {**deepcopy(target), "radiusMeters": max(old_r, 5000)},
                        "constraints": cat_constraints,
                        "sort": "target_distance",
                    }
                    near_target_items = [item for item in await self.tools.extra_listings(rs.core_request(relaxed_target, limit=4, evidence=False), limit=4)
                                         if item["id"] not in seen_ids]
                    if not near_target_items and cat_constraints:
                        switched_category = True
                        relaxed_any = rs.empty_state() | {
                            "target": {**deepcopy(target), "radiusMeters": max(old_r, 5000)},
                            "sort": "target_distance",
                        }
                        near_target_items = [item for item in await self.tools.extra_listings(rs.core_request(relaxed_any, limit=4, evidence=False), limit=4)
                                             if item["id"] not in seen_ids]
                    if near_target_items:
                        seen_ids.update(item["id"] for item in near_target_items)
                        req_cat = _requested_cat_text(cat_constraints)
                        found_cats = _found_cat_text(near_target_items)
                        if switched_category and req_cat:
                            other_part = f" ({found_cats})" if found_cats else ""
                            header = f"**Hiện chưa có {req_cat} gần {target_name} (trong bán kính 5 km). Bạn có thể tham khảo các loại hình khác{other_part} gần khu vực này:**"
                            tail = f"\nNếu bạn muốn đổi sang tìm **{found_cats or 'loại hình khác'}** gần {target_name}, cứ nhắn mình nhé!"
                            blocks.append("\n".join([header] + [listing_link_line(item) for item in near_target_items[:4]]) + tail)
                        else:
                            header = f"**Một số tin khác gần {target_name} (trong bán kính 5 km) bạn có thể tham khảo thêm (chưa đáp ứng đủ toàn bộ tiêu chí):**"
                            blocks.append("\n".join([header] + [listing_link_line(item) for item in near_target_items[:4]]))
                except (ListingToolError, HTTPException, ValueError, TypeError, KeyError):
                    pass
        location = criteria.get("location") or {}
        if not blocks and location.get("wardId") and location.get("cityId"):
            try:
                city_criteria = deepcopy(criteria)
                city_criteria["location"] = {"cityId": location["cityId"], "city": location.get("city", "")}
                city_payload = rs.core_request(city_criteria, limit=4, evidence=False)
                nearby_ward_items = [item for item in await self.tools.extra_listings(city_payload, limit=4)
                                     if item["id"] not in seen_ids]
                if nearby_ward_items:
                    header = "**Tại khu vực bạn chọn hiện chưa có tin khớp, bạn có thể tham khảo các tin đáp ứng đúng tiêu chí ở khu vực lân cận cùng thành phố:**"
                    blocks.append("\n".join([header] + [listing_link_line(item) for item in nearby_ward_items[:4]]))
            except (ListingToolError, HTTPException, ValueError, TypeError, KeyError):
                pass
        if not blocks and location:
            try:
                cat_constraints = [deepcopy(c) for c in (criteria.get("constraints") or []) if c.get("field") == "category"]
                switched_category = False
                area_items = []
                if cat_constraints:
                    cat_area_state = rs.empty_state() | {"location": location, "constraints": cat_constraints}
                    area_items = await self.tools.extra_listings(rs.core_request(cat_area_state, limit=4, evidence=False), limit=4)
                if not area_items:
                    switched_category = bool(cat_constraints)
                    area_state = rs.empty_state() | {"location": location}
                    area_payload = rs.core_request(area_state, limit=4, evidence=False)
                    area_items = await self.tools.extra_listings(area_payload, limit=4)
                if not area_items and location.get("wardId") and location.get("cityId"):
                    switched_category = False
                    city_only = rs.empty_state() | {"location": {"cityId": location["cityId"], "city": location.get("city", "")}, "constraints": cat_constraints}
                    area_items = await self.tools.extra_listings(rs.core_request(city_only, limit=4, evidence=False), limit=4)
                if area_items:
                    req_cat = _requested_cat_text(cat_constraints)
                    found_cats = _found_cat_text(area_items)
                    if switched_category and req_cat:
                        other_part = f" ({found_cats})" if found_cats else ""
                        header = f"**Hiện chưa có {req_cat} tại khu vực này. Bạn có thể tham khảo các loại hình khác{other_part} cùng khu vực:**"
                        tail = f"\nNếu bạn muốn đổi sang tìm **{found_cats or 'loại hình khác'}** tại khu vực này, cứ nhắn mình nhé!"
                        blocks.append("\n".join([header] + [listing_link_line(item) for item in area_items[:4]]) + tail)
                    else:
                        header = "**Một số tin khác cùng khu vực bạn có thể tham khảo thêm (chưa đáp ứng đủ toàn bộ tiêu chí):**"
                        blocks.append("\n".join([header] + [listing_link_line(item) for item in area_items[:4]]))
            except (ListingToolError, HTTPException, ValueError, TypeError, KeyError):
                pass
        return "\n\n".join(blocks)

    @staticmethod
    def _approx_rent_target(criteria: dict[str, Any]) -> Decimal | None:
        for c in criteria.get("constraints") or []:
            if c.get("op") == "approx" and c.get("field") in {"rent.monthly_amount", "price_amount", "cost.fixed_monthly_total"}:
                try:
                    value = Decimal(str(c["value"]))
                    if value > 0:
                        return value
                except (InvalidOperation, ValueError, TypeError):
                    return None
        return None

    @staticmethod
    def _listing_rent(item: dict[str, Any]) -> Decimal | None:
        amount = (item.get("pricing") or {}).get("amount")
        if amount is None or isinstance(amount, bool):
            return None
        try:
            value = Decimal(str(amount))
            return value if value > 0 else None
        except (InvalidOperation, ValueError, TypeError):
            return None

    @staticmethod
    def _should_render_search_table(
        ids: list[str], scope: list[str], *, more: bool, wants_table: bool, sections: list[str],
    ) -> bool:
        """Render a full comparison table on initial/paginated/explicit-table searches or substantial result changes."""
        if not scope or more or wants_table or sections:
            return True
        if len(ids) < 2:
            return False
        prev = set(scope)
        new_count = sum(1 for item_id in ids if item_id not in prev)
        return new_count >= 2 and new_count * 2 >= len(ids)

    @staticmethod
    def _added_fields(previous: dict[str, Any] | None, current: dict[str, Any]) -> list[str]:
        """Constraint or context fields newly introduced/updated on this turn (for compact link highlights)."""
        prev_constraints = {
            (c.get("field"), c.get("op"), str(c.get("value")))
            for c in (previous or {}).get("constraints") or []
            if isinstance(c, dict) and c.get("field")
        }
        added: list[str] = []
        for c in current.get("constraints") or []:
            if not isinstance(c, dict) or not c.get("field"):
                continue
            sig = (c.get("field"), c.get("op"), str(c.get("value")))
            if sig not in prev_constraints and c["field"] not in added:
                added.append(c["field"])
        prev_ctx = (previous or {}).get("context") or {}
        curr_ctx = current.get("context") or {}
        ctx_map = {"motorbikes": "room.max_vehicles", "cars": "max_car_count", "occupants": "room.max_occupants"}
        for key, field in ctx_map.items():
            if curr_ctx.get(key) is not None and curr_ctx.get(key) != prev_ctx.get(key) and field not in added:
                added.append(field)
        return added

    @staticmethod
    def _browse_answer(
        question: str,
        evidence: dict[str, Any],
        table: str = "",
        *,
        compact_links: bool = False,
        previous_scope: list[str] | None = None,
    ) -> str:
        listings = evidence["listings"]
        first = listings[0]
        categories = {item.get("category") for item in listings}
        category_name = {"ROOM": "phòng trọ", "HOUSE": "nhà nguyên căn", "APARTMENT": "căn hộ"}.get(
            first.get("category"), "tin đăng") if len(categories) == 1 else "tin đăng"
        wards = {item.get("address", {}).get("ward") for item in listings}
        ward = next(iter(wards)) if len(wards) == 1 else None
        total = evidence.get("total") or len(listings)
        keyword = evidence.get("keyword")
        target = (evidence.get("target") or {}).get("name")
        where = (f" có {target} trong danh sách tiện ích xung quanh" if target else f" có nhắc đến “{keyword}”" if keyword
                 else f" tại {ward}" if ward else "")
        more = bool(evidence.get("moreResults"))
        if more:
            lines = [f"**{len(listings)} {category_name}** tiếp theo:"]
        else:
            shown = f", dưới đây là {len(listings)} tin" if total > len(listings) else ""
            if evidence.get("approxFarOnly"):
                lines = [f"Hiện chưa có {category_name} nào gần mức giá bạn dự kiến{where}; dưới đây là **{len(listings)} tin** khớp các tiêu chí còn lại."]
            elif compact_links and previous_scope:
                match_label = "đáp ứng tiêu chí tìm kiếm hiện tại" if evidence.get("hasFuturePlans") else "khớp đủ tiêu chí mới"
                prev_set = set(previous_scope)
                curr_ids = [item["id"] for item in listings]
                kept_count = sum(1 for item_id in curr_ids if item_id in prev_set)
                new_count = len(curr_ids) - kept_count
                extra_total = f" (tổng cộng **{total} tin**)" if total > len(listings) else ""
                ward_phrase = f" tại {ward}" if ward and not target and not keyword else ""
                if new_count == 0 and set(curr_ids) == prev_set:
                    if len(listings) == 1:
                        cap = category_name[0].upper() + category_name[1:]
                        lines = [f"**{cap}** vừa xem{ward_phrase} vẫn {match_label}{extra_total}."]
                    else:
                        lines = [f"Cả **{len(listings)} {category_name}** vừa xem{ward_phrase} vẫn {match_label}{extra_total}."]
                elif new_count == 0:
                    lines = [f"Trong các tin vừa xem, còn **{len(listings)} {category_name}**{ward_phrase} {match_label}{extra_total}."]
                elif kept_count > 0:
                    lines = [f"Có **{kept_count} tin** giữ lại từ nhóm vừa xem và **{new_count} tin mới**{ward_phrase} {match_label}{extra_total}."]
                else:
                    lines = [f"Mình tìm thấy **{total} {category_name}** {match_label}{where}{shown}."]
            else:
                match_label = "đáp ứng tiêu chí tìm kiếm hiện tại" if evidence.get("hasFuturePlans") else "khớp đủ tiêu chí"
                lines = [f"Mình tìm thấy **{total} {category_name}** {match_label}{where}{shown}."]
            criteria = evidence.get("criteriaSummary", evidence.get("requestedCriteria")) or []
            if criteria:
                lines.append("**Tiêu chí đang áp dụng:** " + " · ".join(criteria))
        notice = ListingAsk._count_notice(evidence)
        if notice and not more:
            lines.append(notice)
        if evidence.get("unknownTotal") and not more:
            lines.append(f"Ngoài ra có {evidence['unknownTotal']} tin chưa đủ dữ liệu để xác nhận một số tiêu chí nên chưa được liệt kê.")
        if evidence.get("unavailableListings"):
            lines.append(f"{evidence['unavailableListings']} tin vừa đổi trạng thái nên không hiển thị.")
        if table:
            lines.append(table)
        extra_matches = evidence.get("extraMatches") or []
        other_area = evidence.get("otherAreaListings") or []
        remaining = total - (evidence.get("shownSoFar") or len(listings))
        if extra_matches:
            block = ["**Các tin khác trong danh sách:**"] + [listing_link_line(item) for item in extra_matches[:4]]
            lines.append("\n".join(block))
            unshown = remaining - len(extra_matches[:4])
            if unshown > 0:
                lines.append(f"Còn **{unshown} tin** khác. Nói “xem thêm” để xem tiếp.")
        elif remaining > 0 and not other_area:
            lines.append(f"Còn **{remaining} tin**. Nói “xem thêm” để xem tiếp.")
        if other_area:
            block = ["**Các tin khác cùng khu vực (chưa đáp ứng đủ tiêu chí):**"] + [listing_link_line(item) for item in other_area[:4]]
            lines.append("\n".join(block))
        if not more and not compact_links:
            lines.append(TABLE_HINT)
        return "\n\n".join(lines)

    @staticmethod
    def _parking_answer(question: str, listings: list[dict[str, Any]], references: list[str] | None = None) -> str | None:
        if not re.search(r"(gửi xe|để xe|đỗ xe|gara)", question, re.IGNORECASE):
            return None
        lines = ["Mình vừa kiểm tra thông tin chỗ để xe trong các tin này:"]
        references = references or [item["id"] for item in listings]
        for item in listings:
            name = f"Tin {references.index(item['id']) + 1}"
            room = item.get("roomDetail") or {}
            house = item.get("houseDetail") or {}
            charges = item.get("charges") or []
            motorbike = next((charge for charge in charges if charge.get("chargeType") == "MOTORBIKE_PARKING"), None)
            car = next((charge for charge in charges if charge.get("chargeType") == "CAR_PARKING"), None)
            facts = []
            policy = room.get("parkingPolicy")
            if policy == "NONE":
                facts.append("không hỗ trợ gửi xe máy")
            elif policy == "FREE":
                facts.append("gửi xe máy không thu phí riêng")
            elif policy == "PAID":
                facts.append("gửi xe máy có thu phí")
            if motorbike is not None:
                if motorbike.get("includedInRent") is True:
                    facts.append("phí gửi xe máy đã gồm trong giá thuê")
                elif motorbike.get("amount") is not None:
                    try:
                        amount = f"{int(Decimal(str(motorbike['amount']))):,}".replace(",", ".")
                        facts.append(f"phí xe máy {amount} đ/{motorbike.get('unit') or 'xe/tháng'}")
                    except (InvalidOperation, ValueError):
                        facts.append("tin chưa có mức phí gửi xe máy hợp lệ")
            elif policy is None:
                facts.append("tin chưa khai báo phí gửi xe máy")
            if item.get("maxMotorbikeCount") is not None:
                facts.append(f"tối đa {item['maxMotorbikeCount']} xe máy")
            if house.get("hasGarage") is not None:
                facts.append("có gara" if house["hasGarage"] else "không có gara")
            if item.get("maxCarCount") is not None:
                facts.append(f"tối đa {item['maxCarCount']} ô tô")
            if car is not None:
                if car.get("includedInRent") is True:
                    facts.append("phí gửi ô tô đã gồm trong giá thuê")
                elif car.get("amount") is not None:
                    try:
                        amount = f"{int(Decimal(str(car['amount']))):,}".replace(",", ".")
                        facts.append(f"phí ô tô {amount} đ/{car.get('unit') or 'xe/tháng'}")
                    except (InvalidOperation, ValueError):
                        facts.append("tin chưa có mức phí gửi ô tô hợp lệ")
            lines.append(f"- {name}: " + "; ".join(facts) + ".")
        lines.append("Nếu bạn cần, mình có thể lọc tiếp theo mức phí hoặc số xe bạn muốn gửi nhé.")
        return "\n".join(lines)
