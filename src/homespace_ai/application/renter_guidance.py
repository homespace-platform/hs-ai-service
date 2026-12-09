"""Conversational intake and question suggestions. No search or provider calls live here."""
import re

from homespace_ai.application.vietnamese_text import fold_text

PERSONAS = {"STUDENT", "WORKING", "FAMILY", "REMOTE", "OTHER"}
ADVICE_GROUPS = {"EDUCATION", "HEALTHCARE", "SHOPPING", "FOOD_DRINK", "FINANCE", "TRANSPORT", "RECREATION"}
PROFILE_TERMS = {"FAMILY": {"gia dinh", "ho gia dinh"}, "STUDENT": {"sinh vien", "hoc sinh", "sv", "di hoc"},
                 "WORKING": {"nguoi di lam", "nhan vien", "cong nhan", "dan van phong", "di lam"},
                 "REMOTE": {"lam viec tu xa", "remote", "work from home"}}
MAIN_REFERENCE = re.compile(r"ban (?:uu tien|khuyen|chon)|phong (?:duoc chon|ban chon|ban uu tien)")


def occupancy_only(text: str) -> bool:
    return bool(re.fullmatch(r"\d+\s+nguoi(?:\s+o)?", fold_text(text.strip())))


def consultation_request(question: str) -> bool:
    return bool(re.search(r"\b(?:nen (?:chon|thue|can nhac)|chon (?:phong|can|nha|cho)|tu van|goi y|de xuat|phu hop|hop voi)\b", fold_text(question)))


def self_context_statement(question: str) -> bool:
    """Ask the semantic planner to collect context, instead of shortcutting to a basic table.

    This detects a conversation shape, not a finite list of occupations. The planner still
    validates all new conditions; it cannot turn a role into invented hard filters.
    """
    text = fold_text(question)
    self_description = re.search(r"\b(?:toi|minh|em|tui|bon minh|chung toi|vo chong|gia dinh|bo me|anh|chi|co|chu|bac|con)\b.{0,35}"
                                 r"\b(?:la|lam|dang|nghi|ve huu|song|vua|nuoi|du dinh|se|kinh doanh|ban hang|chay|thue cho)\b", text)
    family_plan = re.search(r"\b(?:\d+\s+)?vo chong\b.{0,65}\b(?:tuong lai|du dinh|sap|se)\b", text)
    return bool(profile_update(question) or self_description or family_plan)


def contextual_consultation(question: str, state: dict | None = None) -> bool:
    return self_context_statement(question) or consultation_request(question)


def occupation_reply(question: str, history: list[dict]) -> bool:
    previous = next((m.get("content", "") for m in reversed(history) if m.get("role") == "assistant"), "")
    text = fold_text(question).strip()
    return ("ban lam nghe gi" in fold_text(previous) and 0 < len(text) <= 120
            and '?' not in text and not re.search(r"\b(?:tim|doi|bo|khong|xem them|trieu|ngan sach|phuong|o duong)\b", text))


def quantified_context_reply(question: str) -> bool:
    """Route newly supplied usage/counts to the validated planner, never parse totals here."""
    text = fold_text(question).strip(" .!")
    if re.search(r"\b(?:neu|gia su|bao nhieu|may nguoi|nen chon)\b", text) or "?" in text:
        return False
    return bool(re.search(r"\b\d+(?:[.,]\d+)?\s*(?:nguoi|xe may|o to|kwh|khoi nuoc|m3|m³)\b", text))


def help_answer(question: str) -> tuple[str, str] | None:
    """The app's own intake questions must help the customer, not repeat an unanswerable slot."""
    text = fold_text(question).strip(" .?!")
    answers = {
        "toi chua biet nen chon khu vuc nao, ban tu van giup duoc khong": ("LOCATION",
            "Mình sẽ giúp bạn khoanh vùng theo nơi bạn thường xuyên cần đến. Bạn đang học hoặc làm ở đâu, hay muốn thuận tiện đến địa điểm nào?"),
        "toi can du tru nhung khoan nao ngoai tien thue": ("BUDGET",
            "Ngoài tiền thuê, bạn nên xem các khoản điện, nước, Internet, dịch vụ/rác và gửi xe được tin đăng công bố; tiền cọc là khoản ban đầu riêng. Bạn muốn giới hạn bao nhiêu mỗi tháng, và mức đó tính riêng tiền thuê hay gồm các khoản phí?"),
        "phong tro, can ho va nha nguyen can phu hop voi nhu cau nao": ("CATEGORY",
            "Phòng trọ thường phù hợp khi cần một không gian ở gọn; căn hộ phù hợp khi muốn bố trí nhiều khu sinh hoạt; nhà nguyên căn phù hợp khi cần sử dụng cả căn nhà. Bạn muốn không gian theo kiểu nào, hay muốn xem nhiều loại rồi so sánh?"),
        "toi nen chon dien tich phong the nao cho so nguoi o": ("OCCUPANTS",
            "Mình sẽ đối chiếu số người ở tối đa được tin đăng cho phép và không gian bạn cần cho ngủ, học hoặc làm việc. Bạn dự định ở mấy người, và có cần tách chỗ ngủ/làm việc không?"),
    }
    return answers.get(text)


def explicit_location(question: str, history: list[dict]) -> dict | None:
    """Keep explicit administrative names even when the model only asks a follow-up."""
    from homespace_ai.application.listing_location import catalog, key, mentioned, resolve_location_filters, LocationClarification
    from homespace_ai.application.listing_street import administrative_text
    question = administrative_text(question)
    fields = {"city_id": "TEXT", "ward_id": "TEXT"}
    resolved = resolve_location_filters([], question, history, fields)
    cities, wards, _ = catalog()
    city_id = next((item["value"] for item in resolved if item["field"] == "city_id"), None)
    names = {name for parent, name in wards.values() if (not city_id or parent == city_id) and mentioned(key(name), key(question))}
    if len(names) > 1:
        raise LocationClarification("Bạn muốn tìm tại phường/xã nào trước? Mình sẽ giữ các nhu cầu còn lại.")
    if names:
        resolved = resolve_location_filters([{"field": "ward", "op": "eq", "value": next(iter(names))}], question, history, fields)
    location = {}
    for item in resolved:
        if item["field"] == "city_id":
            location.update(cityId=item["value"], city=cities[item["value"]])
        elif item["field"] == "ward_id":
            location.update(wardId=item["value"], ward=wards[item["value"]][1])
    return location or None


def profile_update(question: str, proposed=None) -> dict:
    text = fold_text(question)
    result = {}
    if re.search(r"\bneu\b.*\bthi\b", text):
        return result
    patterns = (("FAMILY", r"(?:gia dinh (?:toi|minh|em)|(?:toi|minh|em).{0,25}cho gia dinh|vo chong (?:toi|minh|em)|\b(?:hai|2) vo chong\b)"),
                ("REMOTE", r"(?:toi|minh|em).{0,20}(?:lam (?:viec )?(?:tu xa|remote)|work from home)"),
                ("STUDENT", r"\b(?:toi|minh|em|bon minh|tui)\s+(?:(?:hien tai|hien|van|dang)\s+)?(?:la\s+)?(?:sinh vien|hoc sinh|sv)\b"),
                ("WORKING", r"\b(?:toi|minh|em|bon minh|tui)\s+(?:(?:hien tai|hien|da|dang|la)\s+){0,3}(?:nguoi di lam|di lam|dan van phong|nhan vien|cong nhan)\b"))
    for persona, pattern in patterns:
        match = re.search(pattern, text)
        if match and not re.search(r"\b(?:khong|ko|chua)\b", match[0]):
            result["persona"] = persona
            break
    if not result:
        short_answer = text.strip(" .,!?:;")
        for persona, terms in PROFILE_TERMS.items():
            if short_answer in terms:
                result["persona"] = persona
                break
    if isinstance(proposed, dict):
        quote, persona = proposed.get("quote"), proposed.get("persona")
        if (persona in PERSONAS and isinstance(quote, str) and 0 < len(quote.strip()) <= 220
                and fold_text(quote.strip()) in text
                and not occupancy_only(quote)
                and not re.search(r"\b(?:neu|gia su)\b", fold_text(quote))
                and not re.search(r"\b(?:toi|minh|em|bon minh|tui)\s+(?:khong|ko|chua)\s+(?:phai\s+)?(?:la|di lam)\b", fold_text(quote))):
            result["persona"] = persona
            result["description"] = quote.strip()
            groups = proposed.get("adviceGroups")
            if isinstance(groups, list) and len(groups) <= 4 and all(isinstance(g, str) and g in ADVICE_GROUPS for g in groups):
                result["adviceGroups"] = list(dict.fromkeys(groups))
        for field in ("studyPlace", "workPlace"):
            value = proposed.get(field)
            generic = {'truong','dai hoc','truong dai hoc','cao dang','cong ty','noi lam viec',
                       'o nha','tai nha','lam viec tai nha','lam viec tu xa','truong hoc'}
            if (isinstance(value, str) and value.strip() and len(value) <= 160
                    and fold_text(value.strip()) in text and fold_text(value.strip()) not in generic):
                result[field] = value.strip()
    return result


def profile_only_reply(question: str) -> bool:
    """Recognize a standalone answer to the renter-purpose question.

    Only a complete, conservative grammar bypasses planning. Any remaining requirement,
    number, place, preference, pagination or literal-search request still goes to the planner.
    A persona alone must never let a model invent new mandatory listing conditions.
    """
    if not profile_update(question).get("persona"):
        return False
    text = fold_text(question).strip(" .,!?:;")
    text = re.sub(r"^(?:da|vang|a)\s*[,.:]?\s*", "", text)
    text = re.sub(r"\s+(?:nhe|nha|a|thoi)(?:\s+(?:nhe|nha|a|thoi))*$", "", text)
    # A request for advice does not change the renter's declared criteria. Strip only
    # complete advice tails, never extra budgets, locations, amenities or preferences.
    text = re.sub(r"(?:[,;:.]?\s+(?:thi\s+)?(?:(?:toi|minh|em)\s+)?nen (?:chon|thue|can nhac)\s+(?:phong|can|nha|cho)(?:\s+(?:nao|nao hon|nao nhi))?[?!.]*)$", "", text).strip(" ,;:.!?")
    terms = "|".join(re.escape(term) for term in sorted(set().union(*PROFILE_TERMS.values()), key=len, reverse=True))
    subject = r"(?:toi|minh|em|tui|bon minh|chung toi)"
    # An object such as "căn hộ" may be a category change, so it cannot be skipped.
    rental = r"(?:tim|thue|tim thue)"
    text = re.sub(rf"^{subject}\s+(?:(?:muon|can|dang)\s+)?{rental}\s*[,;]\s*", "", text)
    return bool(re.fullmatch(
        rf"(?:(?:{subject})\s+)?(?:(?:hien tai|hien|van|dang|da|se|du dinh|muon|can)\s+)*"
        rf"(?:(?:la|{rental})\s+)?(?:cho\s+)?(?:{terms})(?:\s+(?:toi|minh|em))?", text))


def profile_keyword(keyword: str | None, question: str, profile: dict | None = None) -> bool:
    """A renter's self-description is not a title/content predicate.

    Preserve an explicitly requested literal text search, even if the same utterance also
    describes the renter. This also lets old conversation state be repaired with provenance.
    """
    if not isinstance(keyword, str):
        return False
    text = fold_text(question)
    term = fold_text(keyword).strip()
    profile = profile or profile_update(question)
    description = fold_text(profile.get("description") or "")
    if term not in PROFILE_TERMS.get(profile.get("persona"), set()) and not (description and re.search(r"\b" + re.escape(term) + r"\b", description)):
        return False
    marker = r"\b(?:tieu de|mo ta|noi dung|tu khoa|cum tu|co chu|chua chu)\b"
    literal = re.search(marker + r".{0,70}" + re.escape(term) + "|" + re.escape(term) + r".{0,70}" + marker, text)
    return literal is None


def explicit_open_slots(question: str) -> list[str]:
    text = fold_text(question)
    patterns = {"CATEGORY": r"loai (?:nha |hinh )?nao cung duoc|chua (?:chot|quyet dinh) loai|khong gioi han loai",
                "BUDGET": r"chua (?:chot|gioi han|xac dinh) ngan sach|khong gioi han (?:ngan sach|gia)|chi (?:muon )?(?:khao sat|tham khao) gia",
                "OCCUPANTS": r"chua (?:chot|biet|xac dinh) so nguoi|chua biet (?:o )?may nguoi"}
    return [slot for slot, pattern in patterns.items() if re.search(pattern, text)]


def missing_basics(state: dict) -> list[str]:
    from homespace_ai.application.renter_search_state import has_scope, categories, empty_state
    state = empty_state() | state
    opened = set(state.get("intakeOpen") or [])
    constraints = state.get("constraints") or []
    missing = []
    if not has_scope(state):
        missing.append("LOCATION")
    if "BUDGET" not in opened and not any(c["field"] in {"rent.monthly_amount", "price_amount", "cost.fixed_monthly_total", "cost.estimated_monthly_total"}
                                           and (c.get("strength") == "hard" or c.get("op") == "approx") for c in constraints):
        missing.append("BUDGET")
    if "CATEGORY" not in opened and not categories(state):
        missing.append("CATEGORY")
    if "OCCUPANTS" not in opened and not (state.get("context") or {}).get("occupants"):
        missing.append("OCCUPANTS")
    return missing


def required_before_search(state: dict) -> list[str]:
    """Search when a city, ward, landmark or exact street has been supplied."""
    from homespace_ai.application.renter_search_state import has_scope
    return [] if has_scope(state) else ["LOCATION"]


def intake_question(missing: list[str], state: dict | None = None) -> str:
    questions = {"LOCATION": "Bạn muốn thuê ở khu vực nào, hoặc gần trường/nơi làm việc nào?",
                 "BUDGET": "Ngân sách tối đa mỗi tháng của bạn là bao nhiêu: riêng tiền thuê hay gồm cả các khoản phí?",
                 "CATEGORY": "Bạn muốn tìm phòng trọ, căn hộ hay nhà nguyên căn? Nếu chưa chốt loại hình, bạn cứ nói nhé.",
                 "OCCUPANTS": "Bạn dự định ở mấy người để mình chọn phòng đủ sức chứa?"}
    street = next((c.get("value") for c in (state or {}).get("constraints", [])
                   if c.get("field") == "street" and c.get("strength") == "hard"), None)
    if street:
        questions["LOCATION"] = f"Bạn muốn tìm trên đường {street} ở tỉnh/thành phố nào? Mình đã giữ tên đường và các tiêu chí bạn đưa ra."
    return " ".join(questions[slot] for slot in missing[:2])


def followup_question(state: dict) -> str | None:
    profile = state.get("renterProfile") or {}
    persona = profile.get("persona")
    questions = []
    if persona == "STUDENT" and not profile.get("studyPlace") and not state.get("target"):
        questions.append("Bạn đang học trường nào, và có muốn ưu tiên ở gần trường không?")
    if persona == "WORKING" and not profile.get("workPlace") and not state.get("target"):
        questions.append("Bạn có muốn ưu tiên gần nơi làm việc không? Nếu có, bạn cho mình biết khu vực hoặc nơi làm nhé.")

    location = state.get("location") or {}
    has_street = any(c.get("field") == "street" for c in state.get("constraints") or [])
    broad_city = bool(location.get("city") and not location.get("ward") and not state.get("target") and not has_street)
    missing = missing_basics(state) if (location or state.get("target") or has_street) else []

    if broad_city:
        city = location["city"]
        items = ["phường/khu vực cụ thể"]
        if "BUDGET" in missing:
            items.append("tầm ngân sách")
        if "CATEGORY" in missing:
            items.append("loại hình (phòng trọ, căn hộ hay nhà nguyên căn)")
        if "OCCUPANTS" in missing:
            items.append("số người ở")
        if len(items) > 1:
            joined = ", ".join(items[:-1]) + " và " + items[-1]
            questions.append(f"Vì {city} khá rộng, bạn muốn ưu tiên {joined} nào để mình lọc sát hơn?")
        else:
            questions.append(f"Vì {city} khá rộng, bạn muốn ưu tiên phường/xã hoặc khu vực cụ thể nào để mình lọc gọn hơn?")
    elif missing:
        parts = []
        if "BUDGET" in missing:
            parts.append("ngân sách tối đa mỗi tháng")
        if "CATEGORY" in missing:
            parts.append("loại hình ưu tiên (phòng trọ, căn hộ hay nhà nguyên căn)")
        if "OCCUPANTS" in missing and len(parts) < 2:
            parts.append("số người ở")
        if parts:
            asked_items = " và ".join(parts[:2])
            questions.append(f"Để lọc sát nhu cầu hơn, bạn cho mình biết thêm {asked_items} nhé?")

    return next((q for q in questions if q not in state.get("guidanceAsked", [])), None)


def suggested_questions(state: dict | None, *, has_results=False, has_boundary=False, has_main=False, no_results=False) -> list[str]:
    state = state or {}
    missing = missing_basics(state)
    if missing and not has_results:
        result = []
        if "LOCATION" in missing:
            result.append("Tôi chưa biết nên chọn khu vực nào, bạn tư vấn giúp được không?")
        if "BUDGET" in missing:
            result.append("Ngân sách khoảng 3 triệu/tháng")
        if "CATEGORY" in missing:
            result.append("Tôi muốn thuê phòng trọ")
        if "OCCUPANTS" in missing:
            result.append("Tôi ở 1 người")
        return result[:4]
    if no_results:
        return ["Tôi nên cân nhắc điều chỉnh tiêu chí nào để có thêm lựa chọn?", "Có lựa chọn nào ở khu vực lân cận không?"]
    if not has_results:
        return []
    result = ["Vì sao bạn ưu tiên phòng được chọn?"] if has_main else ["Trong các phòng này, tôi nên cân nhắc phòng nào?"]
    result.append("Các phòng trên có những tiện ích nào xung quanh?")
    result.append("Trong các phòng này, các khoản phí hằng tháng khác nhau thế nào?")
    result.append("Xem thêm")
    return result[:4]
