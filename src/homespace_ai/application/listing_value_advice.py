"""Contextual boundary advice: model judges value, application verifies every displayed fact.

The hard-budget results are never edited. Core supplies a bounded candidate pool using the only
allowed relaxation: at most 500k above the customer's budget ceiling, not a displayed room's rent.
"""
import json
import re
from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Any
from uuid import UUID

from homespace_ai.application.vietnamese_text import VietnamesePattern
from homespace_ai.tools.listings import ListingToolError

VALUE_REFERENCE = VietnamesePattern(r"(?:căn|phòng|nhà|tin|chỗ)\s+(?:được |vừa )?(?:gợi ý thêm|gợi ý|đề xuất thêm|đề xuất|tăng thêm|nâng cấp)")
DECLINED = VietnamesePattern(r"không (?:cần |muốn )?(?:gợi ý|đề xuất|tăng|thêm tiền|nâng ngân sách)|không thể (?:tăng|vượt)|tuyệt đối không (?:tăng|vượt)|chỉ (?:xem|lấy|hiện|đúng)\s*\d+\s*(?:tin|phòng|căn)")
CHEAPEST_ONLY = VietnamesePattern(r"(?:chỉ|duy nhất).{0,25}(?:rẻ nhất|gần nhất)|không (?:được |thể )?vượt ngân sách")
_LABELS = {"areaM2": "Diện tích", "availableFrom": "Ngày có thể nhận", "maxMotorbikeCount": "Số xe máy tối đa",
           "maxCarCount": "Số ô tô tối đa", "bedroomCount": "Phòng ngủ", "bathroomCount": "Phòng tắm/WC",
           "maxOccupants": "Số người ở tối đa", "restroomType": "Nhà vệ sinh", "kitchenType": "Bếp",
           "balconyType": "Ban công", "hasWindow": "Cửa sổ", "hasMezzanine": "Gác lửng",
           "furnishingStatus": "Nội thất", "floorNumber": "Tầng", "accessHoursType": "Giờ giấc ra vào",
           "accessType": "Lối đi", "electricMeterType": "Đồng hồ điện", "waterMeterType": "Đồng hồ nước",
           "parkingPolicy": "Chính sách gửi xe", "totalFloors": "Số tầng", "hasRooftop": "Sân thượng",
           "hasGarage": "Gara", "minimumLeaseMonths": "Thời hạn thuê tối thiểu", "depositMonths": "Số tháng cọc",
           "depositAmount": "Tiền cọc cố định", "paymentCycle": "Chu kỳ thanh toán", "includedInRent": "Đã gồm trong tiền thuê",
           "managementFeeIncluded": "Phí quản lý đã gồm trong giá",
           "negotiable": "Có thể thương lượng"}
_ENUMS = {"PRIVATE": "Riêng", "SHARED": "Chung", "NONE": "Không có", "UNFURNISHED": "Không nội thất",
          "BASIC": "Cơ bản", "PARTIALLY_FURNISHED": "Một phần", "FULLY_FURNISHED": "Đầy đủ", "LUXURY": "Cao cấp",
          "FLEXIBLE": "Tự do", "CURFEW": "Có giờ giới hạn", "SEPARATE": "Riêng biệt", "COMMON": "Dùng chung",
          "INDIVIDUAL": "Riêng", "PAID": "Có thu phí", "FREE": "Không thu phí riêng", "NOT_AVAILABLE": "Không có",
          "ALLOWED": "Cho phép", "NOT_ALLOWED": "Không cho phép", "APPROVAL_REQUIRED": "Cần thỏa thuận",
          "MONTHLY": "Hằng tháng", "EVERY_2_MONTHS": "2 tháng/lần", "QUARTERLY": "3 tháng/lần",
          "EVERY_6_MONTHS": "6 tháng/lần", "NEGOTIABLE": "Thỏa thuận"}
_CHARGE_LABELS = {"ELECTRICITY": "Tiền điện", "WATER": "Tiền nước", "MANAGEMENT": "Phí quản lý", "INTERNET": "Internet",
                  "SERVICE_OR_GARBAGE": "Phí dịch vụ/rác", "MOTORBIKE_PARKING": "Phí gửi xe máy", "CAR_PARKING": "Phí gửi ô tô",
                  "OVERTIME_AIR_CONDITIONING": "Phí máy lạnh ngoài giờ"}
_BILLING_UNITS = {"PER_KWH": "đ/kWh", "PER_M3": "đ/m³", "PER_PERSON_MONTH": "đ/người/tháng", "PER_MONTH": "đ/tháng",
                  "PER_M2_MONTH": "đ/m²/tháng", "PER_VEHICLE_MONTH": "đ/xe/tháng", "PER_HOUR": "đ/giờ"}
_HIGH = {"areaM2", "bedroomCount", "bathroomCount", "maxOccupants", "maxMotorbikeCount", "maxCarCount"}
_PRIVATE_USE = {"PRIVATE", "SEPARATE"}
_SHARED_USE = {"SHARED", "COMMON"}
_RANKS = {"restroomType": {"SHARED": 0, "PRIVATE": 1}, "kitchenType": {"NONE": 0, "SHARED": 1, "PRIVATE": 2},
          "balconyType": {"NONE": 0, "SHARED": 1, "PRIVATE": 2},
          "furnishingStatus": {"UNFURNISHED": 0, "BASIC": 1, "PARTIALLY_FURNISHED": 1, "FULLY_FURNISHED": 2, "LUXURY": 3}}


BOUNDARY_EXTRA_RATIO = Decimal("0.20")


def max_extra_monthly(ceiling: Decimal) -> Decimal:
    """Tiered above-budget allowance: <=5M: +1M, <=10M: +2M, <=20M: +3M, >20M: +20% (min +4M)."""
    if ceiling <= 0:
        return Decimal(0)
    if ceiling <= Decimal("5000000"):
        return Decimal("1000000")
    if ceiling <= Decimal("10000000"):
        return Decimal("2000000")
    if ceiling <= Decimal("20000000"):
        return Decimal("3000000")
    return max(Decimal("4000000"), (ceiling * BOUNDARY_EXTRA_RATIO).quantize(Decimal("1")))


def number(value: Any) -> Decimal:
    if isinstance(value, bool):
        raise ListingToolError("Invalid boundary number")
    try:
        result = Decimal(str(value))
        if not result.is_finite():
            raise ValueError
        return result
    except (InvalidOperation, ValueError):
        raise ListingToolError("Invalid boundary number") from None


def eligible(question: str, criteria: dict, payload: dict, listings: list[dict], *, more: bool, within: bool) -> bool:
    if more or within or payload.get("scopeIds") is not None or not 1 <= len(listings) <= 4:
        return False
    if criteria.get("boundaryAdvice") == "DENY" or DECLINED.search(question) or CHEAPEST_ONLY.search(question):
        return False
    if not any(c.get("strength") == "hard" and c.get("field") in {"rent.monthly_amount", "price_amount"}
               and c.get("op") in {"lt", "lte"} for c in criteria.get("constraints") or []):
        return False
    for item in listings:
        pricing = item.get("pricing") or {}
        try:
            if (pricing.get("unit") not in {"MONTH", "ROOM_MONTH"} or pricing.get("currency") != "VND"
                    or number(pricing.get("amount")) <= 0):
                return False
        except ListingToolError:
            return False
    return True


def formatted(value: Any) -> str:
    result = number(value)
    return f"{result:,.0f}".replace(",", ".") if result == result.to_integral() else format(result.normalize(), "f").replace(".", ",")


def preferred_monthly_rent(criteria: dict) -> Decimal | None:
    for item in reversed(criteria.get("constraints") or []):
        if (item.get("field") in {"rent.monthly_amount", "price_amount"}
                and item.get("op") == "approx" and item.get("strength") == "preference"):
            amount = number(item.get("value"))
            return amount if amount > 0 else None
    return None


def rent_preference_note(item: dict, criteria: dict) -> str:
    preferred = preferred_monthly_rent(criteria)
    price = item.get("pricing") or {}
    if preferred is None or price.get("currency") != "VND" or price.get("unit") not in {"MONTH", "ROOM_MONTH"}:
        return ""
    try:
        rent = number(price.get("amount"))
    except ListingToolError:
        return ""
    if rent == preferred:
        return "Giá thuê đúng mức dự kiến; các khoản phí khác cần xem riêng."
    direction = "cao hơn" if rent > preferred else "thấp hơn"
    return (f"Giá thuê {formatted(rent)}đ/tháng, {direction} {formatted(abs(rent - preferred))}đ/tháng "
            f"so với mức dự kiến {formatted(preferred)}đ/tháng; chưa tính các khoản phí khác.")


def _snake(value: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "_", value).lower()


def _clean(value: str) -> str:
    return re.sub(r"[\[\]_*`<>\\\r\n]", " ", value)[:120].strip()


def _scalar(value: Any) -> bool:
    return value is not None and isinstance(value, (str, int, float, bool)) and not (isinstance(value, str) and len(value) > 100)


def _facts(item: dict, catalog=None, today: date | None = None) -> dict[str, dict]:
    """Dynamic public structured facts, catalog labels, no marketing or invented absence.

    Directions verify obvious factual comparisons, not quality weights or thresholds. The model
    decides whether a difference is material for the customer's context and worth the overrun.
    """
    result: dict[str, dict] = {}

    def add(path, value, code, leaf, unit=None, label=None):
        if not _scalar(value):
            return
        spec = (catalog.fields.get(code) or {}) if catalog else {}
        if isinstance(value, str) and spec.get("kind") in {"INTEGER", "NUMBER"}:
            try:
                numeric = number(value)
                value = int(numeric) if numeric == numeric.to_integral() else float(numeric)
            except ListingToolError:
                return
        if isinstance(value, str) and spec.get("kind") == "TEXT" and leaf != "availableFrom":
            return
        choices = {str(v.get("code")): str(v.get("label")) for v in spec.get("values") or [] if isinstance(v, dict)}
        shown = choices.get(str(value), _ENUMS.get(str(value))) if isinstance(value, str) else None
        if isinstance(value, str) and shown is None and leaf != "availableFrom":
            return
        direction = "HIGHER" if leaf in _HIGH else "LOWER" if leaf == "availableFrom" and today else "CONTEXT"
        if isinstance(value, bool):
            direction = "HIGHER" if (leaf.startswith("has") or path.startswith("amenities.")
                                     or leaf in {"includedInRent", "managementFeeIncluded"}) else "CONTEXT"
        if leaf in _RANKS:
            direction = "ORDERED"
        result[path] = {"value": value, "display": shown or value,
                        "label": _clean(label or spec.get("label") or _LABELS.get(leaf, leaf)),
                        "unit": unit or spec.get("unit"), "direction": direction, "leaf": leaf, "code": code}
        if leaf == "availableFrom" and today:
            try:
                result[path]["effectiveDate"] = max(date.fromisoformat(str(value)), today).isoformat()
            except ValueError:
                result.pop(path)

    for key in ("areaM2", "availableFrom", "maxMotorbikeCount", "maxCarCount"):
        add(key, item.get(key), _snake(key), key, "m²" if key == "areaM2" else None)
    for detail, prefix in (("roomDetail", "room"), ("houseDetail", "house"), ("apartmentDetail", "apartment")):
        for key, raw in (item.get(detail) or {}).items():
            add(detail + "." + key, raw, prefix + "." + _snake(key), key)
    pricing = item.get("pricing") or {}
    for key in ("minimumLeaseMonths", "depositMonths", "depositAmount", "paymentCycle", "negotiable", "managementFeeIncluded"):
        add("pricing." + key, pricing.get(key), _snake(key), key)
    for row in item.get("charges") or []:
        kind = row.get("chargeType") if isinstance(row, dict) else None
        if kind not in _CHARGE_LABELS:
            continue  # Multiple OTHER rows have no stable identity; never compare unrelated custom fees.
        label, method = _CHARGE_LABELS[kind], row.get("billingMethod")
        prefix = "charges." + kind
        add(prefix + ".includedInRent", row.get("includedInRent"), "charge." + kind + ".included_in_rent", "includedInRent",
            label=label + " đã gồm trong tiền thuê")
        if method in _BILLING_UNITS and row.get("includedInRent") is False and row.get("amount") is not None:
            add(prefix + ".amount", row["amount"], "charge." + kind + ".amount", "amount", _BILLING_UNITS[method], label)
            if prefix + ".amount" in result:
                result[prefix + ".amount"]["direction"] = "LOWER"
                result[prefix + ".amount"]["comparisonKey"] = [method, row.get("unit"), False]
    for row in item.get("amenities") or []:
        if isinstance(row, dict) and re.fullmatch(r"[A-Z0-9_]{1,60}", str(row.get("code") or "")):
            code = row["code"]
            add("amenities." + code, True, "amenity." + code, code, label=row.get("name"))
    for row in item.get("furnishings") or []:
        code = row.get("itemCode") if isinstance(row, dict) else None
        if isinstance(code, str) and re.fullmatch(r"[A-Z0-9_]{1,60}", code) and isinstance(row.get("quantity"), (int, float)):
            path = "furnishings." + code + ".quantity"
            total = row["quantity"] + (result.get(path) or {}).get("value", 0)
            add(path, total, "furnishing." + code + ".total_quantity", "quantity", "cái", row.get("assetName"))
            result[path]["direction"] = "HIGHER"
    for row in item.get("policies") or []:
        if not isinstance(row, dict):
            continue
        code = row.get("code") or row.get("policyCode")
        if isinstance(code, str) and re.fullmatch(r"[a-zA-Z0-9_]{1,60}", code):
            raw = row.get("value") if "value" in row else row.get("policyValue")
            add("policies." + code, raw, "policy." + code + ".value", code)
    # The complete structured offer participates; evaluate() bounds total bytes instead
    # of silently dropping policies/equipment near the end of a detailed listing.
    return result


def _comparison(candidate: dict, main: dict) -> int | None:
    a, b = candidate["value"], main["value"]
    if candidate.get("unit") != main.get("unit") or candidate.get("comparisonKey") != main.get("comparisonKey"):
        return None
    if a == b:
        return 0
    if a in _PRIVATE_USE | _SHARED_USE and b in _PRIVATE_USE | _SHARED_USE:
        return (a in _PRIVATE_USE) - (b in _PRIVATE_USE)
    leaf = candidate["leaf"]
    try:
        if candidate["direction"] == "ORDERED":
            ranks = _RANKS[leaf]
            return (ranks[a] > ranks[b]) - (ranks[a] < ranks[b])
        if leaf == "availableFrom":
            if candidate.get("effectiveDate") is None or main.get("effectiveDate") is None:
                return 2
            x, y = date.fromisoformat(candidate["effectiveDate"]), date.fromisoformat(main["effectiveDate"])
            return (y > x) - (y < x)
        if candidate["direction"] in {"HIGHER", "LOWER"}:
            x, y = (int(a), int(b)) if isinstance(a, bool) and isinstance(b, bool) else (number(a), number(b))
            result = (x > y) - (x < y)
            return result if candidate["direction"] == "HIGHER" else -result
    except (KeyError, ValueError, ListingToolError):
        return None
    return 2  # Context-dependent difference; render only verified values, not an invented quality claim.


def _proofs(raw, chosen: dict, mains: dict, *, advantage: bool) -> list[dict]:
    if not isinstance(raw, list) or len(raw) > 3:
        raise ListingToolError("Invalid boundary proofs")
    result, seen = [], set()
    for proof in raw:
        if not isinstance(proof, dict) or not isinstance(proof.get("field"), str) or proof["field"] in seen:
            raise ListingToolError("Invalid boundary proof")
        path, ids = proof.get("field"), proof.get("againstIds")
        if path not in chosen or not isinstance(ids, list) or not ids or len(ids) != len(set(ids)) or any(i not in mains for i in ids):
            raise ListingToolError("Unknown boundary fact or comparison")
        changes = []
        for identifier in ids:
            original = mains[identifier].get(path)
            if original is None:
                continue  # Unknown cannot prove either an advantage or a disadvantage.
            change = _comparison(chosen[path], original)
            if change is None or change == 0 or (change != 2 and (change <= 0 if advantage else change >= 0)):
                continue  # Keep only comparisons proven by Core, never the model's assertion.
            changes.append({"listingId": identifier, "fact": original})
        if changes:
            result.append({"field": path, "fact": chosen[path], "comparisons": changes})
        seen.add(path)
    return result


def _whole_page_advantages(facts: dict, mains: dict, criteria: dict) -> list[str]:
    """Factual eligibility, not a score: a highlight must improve on EVERY main.

    An unknown value cannot prove absence. A private WC already offered by even
    one cheaper main is not a novel benefit, regardless of gains in other fields.
    The judge still decides relevance, materiality, tradeoffs and whether to abstain.
    """
    result = []
    for path, fact in facts.items():
        if _ignored(fact, criteria) or shared_use(fact):
            continue
        changes = []
        for previous in mains.values():
            if path not in previous:
                changes.append(None)
                continue
            change = _comparison(fact, previous[path])
            if change == 2 and not _context_improves(fact, previous[path], criteria):
                change = None
            changes.append(change)
        if changes and all(change in {1, 2} for change in changes):
            result.append(path)
    return result


def _context_improves(fact: dict, previous: dict, criteria: dict) -> bool:
    """A context-only difference must actually meet a stated need the main misses.

    'Floor2' is not an upgrade over floor4 when the customer asked for floor4.
    Complex alternatives and free text stay in the judge's full matrix, but cannot
    alone be presented as a verified universal upgrade.
    """
    code = fact["code"]
    aliases = {code, "detail." + code.partition(".")[2]} if code.startswith(("room.", "house.", "apartment.")) else {code}
    conditions = [c for c in criteria.get("constraints") or [] if isinstance(c, dict) and c.get("field") in aliases]
    if not conditions:
        return False

    def matches(raw, condition):
        target, op = condition.get("value"), condition.get("op")
        if isinstance(raw, bool):
            if isinstance(target, str) and target.lower() in {"true", "false"}:
                target = target.lower() == "true"
            if not isinstance(target, bool):
                return None
        if op in {"eq", "ne"}:
            equal = str(raw).casefold() == str(target).casefold()
            return equal if op == "eq" else not equal
        if op == "in" and isinstance(target, list):
            return str(raw).casefold() in {str(v).casefold() for v in target}
        if op in {"lt", "lte", "gt", "gte"}:
            try:
                x, y = number(raw), number(target)
                return {"lt": x < y, "lte": x <= y, "gt": x > y, "gte": x >= y}[op]
            except ListingToolError:
                return None
        return None

    before = [matches(previous["value"], c) for c in conditions]
    after = [matches(fact["value"], c) for c in conditions]
    return all(v is True for v in after) and any(v is False for v in before)


def _ignored(fact: dict, criteria: dict) -> bool:
    fields = {p["field"] for p in criteria.get("valuePriorities") or [] if p.get("direction") == "IGNORE"}
    return fact["code"] in fields or (fact["code"].startswith("furnishing.")
                                      and any(field.endswith(".furnishing_status") for field in fields))


def _context_facts(item: dict, criteria: dict, catalog, today) -> dict:
    facts = _facts(item, catalog, today)
    directions = {p["field"]: p["direction"] for p in criteria.get("valuePriorities") or []
                  if p.get("direction") in {"HIGHER", "LOWER"}}
    for fact in facts.values():
        if fact["code"] in directions and isinstance(fact["value"], (int, float, bool)):
            fact["direction"] = directions[fact["code"]]
    return facts


def _prioritized_pool(pool: dict, criteria: dict) -> dict:
    """Read explicit customer priorities first, without dropping candidates or scoring quality."""
    rows = list(pool.values())
    for preference in reversed(criteria.get("valuePriorities") or []):
        if preference.get("direction") not in {"HIGHER", "LOWER"}:
            continue
        values = {}
        units = set()
        for item in rows:
            fact = next((f for f in item["facts"].values() if f["code"] == preference["field"]), None)
            if fact is not None and isinstance(fact["value"], (int, float, bool)):
                values[item["id"]] = number(int(fact["value"]) if isinstance(fact["value"], bool) else fact["value"])
                units.add(str((fact.get("unit"), fact.get("comparisonKey"))))
        if values and len(units) == 1:
            sign = -1 if preference["direction"] == "HIGHER" else 1
            rows.sort(key=lambda item: (item["id"] not in values, sign * values.get(item["id"], Decimal(0))))
    return {item["id"]: item for item in rows}


def _judge_matrix(rows: list[dict]) -> dict:
    """One field per row, one listing per column; all values and fee units stay intact.

    This removes repeated field names/metadata from up to 12 detailed listings. Only the
    human-readable representation goes to the judge; exact typed facts stay local for validation.
    """
    result = {}
    for facts in rows:
        for path, fact in facts.items():
            result.setdefault(path, {"label": fact["label"], "direction": fact["direction"]})
    for path, row in result.items():
        row["values"] = [_display(facts[path]) if path in facts else None for facts in rows]
        if any(path in facts and facts[path]["label"] != row["label"] for facts in rows):
            row["labels"] = [facts[path]["label"] if path in facts else None for facts in rows]
        if path.startswith("nearby."):
            row["comparisonValues"] = [facts[path]["value"] if path in facts else None for facts in rows]
    return result


def _verified_comparisons(facts: dict, mains: dict) -> dict:
    """Factual deltas, not quality scores. Ordinals refer to mainListings order, starting at1."""
    differences = {}
    for path, fact in facts.items():
        groups = {}
        for ordinal, previous in enumerate(mains.values(), 1):
            if path not in previous:
                continue
            change = _comparison(fact, previous[path])
            if change is None or change == 0:
                continue
            key = "contextDiffersFrom" if change == 2 else "higherBenefitThan" if change > 0 else "tradeoffVersus"
            groups.setdefault(key, []).append(ordinal)
        if groups:
            differences[path] = groups
    return differences


def recommendation_facts(item: dict, criteria: dict, catalog=None, today=None) -> dict:
    facts = _context_facts(item, criteria, catalog, today)
    price = item.get("pricing") or {}
    if price.get("currency") == "VND" and price.get("unit") in {"MONTH", "ROOM_MONTH"}:
        facts["pricing.amount"] = {"value": price["amount"], "display": price["amount"], "unit": "đ/tháng",
            "label": "Tiền thuê", "direction": "LOWER", "leaf": "amount", "code": "price_amount"}
    return facts


def common_reason(path: str, facts: dict, others: dict) -> bool:
    """Only verified equality across the whole group; missing data is never equality."""
    return bool(others) and all(path in row and _comparison(facts[path], row[path]) == 0 for row in others.values())


def shared_use(fact: dict) -> bool:
    """Shared usage is a factual arrangement, never a positive privacy advantage."""
    return fact["value"] in _SHARED_USE


def useful_main_fields(facts: dict, others: dict, criteria: dict) -> list[str]:
    """A short positive reason must actually distinguish the room without a known regression."""
    result = []
    for path, fact in facts.items():
        if _ignored(fact, criteria) or shared_use(fact):
            continue
        changes = []
        for row in others.values():
            if path not in row:
                continue
            change = _comparison(fact, row[path])
            if change == 2:
                change = (1 if _context_improves(fact, row[path], criteria) else
                          -1 if _context_improves(row[path], fact, criteria) else None)
            changes.append(change)
        if 1 in changes and -1 not in changes:
            result.append(path)
    return result


def main_selection_ids(listings: list[dict], criteria: dict) -> list[str]:
    """Prefer verified privacy across all shared/private arrangements, without field weights.

    Only remove a privacy-dominated option from advice eligibility: another same-category
    option must have the same known arrangement fields, none less private and at least one
    more private. Conflicting advantages and missing data stay for the model to assess.
    Explicit customer priorities override this default; displayed listings never change.
    """
    ids = [item["id"] for item in listings]
    arrangements = {item["id"]: {path: fact for path, fact in _facts(item).items()
                    if fact["value"] in _PRIVATE_USE | _SHARED_USE} for item in listings}
    arrangement_codes = {fact["code"] for row in arrangements.values() for fact in row.values()}
    explicit = (any(p.get("direction") in {"HIGHER", "LOWER"} or
                    p.get("direction") == "IGNORE" and p.get("field") in arrangement_codes
                    for p in criteria.get("valuePriorities") or []) or any(c.get("strength") == "preference"
                for c in criteria.get("constraints") or []) or criteria.get("sort") not in {None, "newest"})
    if explicit:
        return ids
    result = []
    for item in listings:
        current = arrangements[item["id"]]
        dominated = False
        for other in listings:
            peer = arrangements[other["id"]]
            if other["category"] != item["category"] or not current or current.keys() != peer.keys():
                continue
            changes = [_comparison(peer[path], fact) for path, fact in current.items()]
            if 1 in changes and all(change in {0, 1} for change in changes):
                dominated = True
                break
        if not dominated:
            result.append(item["id"])
    return result


async def evaluate(question: str, criteria: dict, main_listings: list[dict], candidates: list[dict], boundary: dict,
                   generator, catalog=None, *, recommend_main: bool = False, nearby_facts: dict | None = None,
                   profile_comparison: bool = False, observed_nearby: dict | None = None,
                   recommendation_focus: str | None = None, compare_priorities: bool = False) -> dict | None:
    if (not main_listings or (not candidates or criteria.get("boundaryAdvice") == "DENY") and not recommend_main
            or any(item.get("status") != "PUBLISHED" for item in main_listings)):
        return None
    ceiling, extra = number(boundary.get("budgetCeiling") or 0), number(boundary.get("maxExtraMonthly") or 0)
    allowed_extra = max_extra_monthly(ceiling)
    if (ceiling <= 0 or not 0 < extra <= allowed_extra) and not recommend_main:
        raise ListingToolError("Invalid budget boundary")
    if criteria.get("boundaryAdvice") == "DENY" or ceiling <= 0 or not 0 < extra <= allowed_extra:
        candidates = []
    allow_at_ceiling = any(c.get("strength") == "hard" and c.get("field") in {"rent.monthly_amount", "price_amount"}
                           and c.get("op") == "lt" and number(c.get("value")) == ceiling
                           for c in criteria.get("constraints") or [])
    main_ids = [str(UUID(item["id"])) for item in main_listings]
    try:
        request_date = criteria.get("requestDate") or criteria.get("requestToday")
        today = date.fromisoformat(request_date) if request_date else None
    except ValueError:
        today = None
    mains = {item["id"]: recommendation_facts(item, criteria, catalog, today) for item in main_listings}
    for identifier, facts in (nearby_facts or {}).items():
        if identifier in mains:
            mains[identifier].update(facts)
    from homespace_ai.application.answer_context import scoped_facts
    all_facts = mains
    focus = recommendation_focus or "OVERALL"
    mains = {identifier: scoped_facts(row, focus) for identifier, row in mains.items()}
    nearby_only = recommendation_focus == "NEARBY"
    if nearby_only:
        # A location question cannot be answered with an unrelated kitchen/Internet perk.
        # Only covered, comparable POI facts can justify a location recommendation.
        mains = {identifier: {path: fact for path, fact in row.items() if path.startswith("nearby.")}
                 for identifier, row in mains.items()}
        candidates = []
        if not any(useful_main_fields(row, {i: f for i, f in mains.items() if i != identifier}, criteria)
                   for identifier, row in mains.items()):
            return {"main": None, "boundary": None}
    pool = {}
    allowed = set(boundary.get("candidateIds") or [])
    for item in candidates[:8]:
        identifier = str(UUID(item["id"]))
        pricing = item.get("pricing") or {}
        if (identifier not in allowed or identifier in mains or item.get("status") != "PUBLISHED"
                or pricing.get("unit") not in {"MONTH", "ROOM_MONTH"} or pricing.get("currency") != "VND"):
            continue
        rent = number(pricing.get("amount"))
        if (rent > ceiling or allow_at_ceiling and rent == ceiling) and rent <= ceiling + extra:
            pool[identifier] = {"id": identifier, "rent": rent, "facts": _context_facts(item, criteria, catalog, today)}
    if not pool and not recommend_main:
        return None
    pool = _prioritized_pool(pool, criteria)
    budget_constraints = [c for c in criteria.get("constraints") or [] if c.get("strength") == "hard"
                          and c.get("field") in {"rent.monthly_amount", "price_amount"} and c.get("op") in {"lt", "lte"}]
    retained_criteria = {k: criteria.get(k) for k in ("constraints", "alternatives", "location", "target", "nearby", "context", "sort", "unsupported", "needs", "futurePlans", "valuePriorities", "renterProfile")}
    retained_criteria["constraints"] = [c for c in criteria.get("constraints") or [] if c not in budget_constraints]
    preferred_rent = preferred_monthly_rent(criteria)
    evidence = {"budgetCeiling": ceiling, "maxExtraMonthly": extra, "budgetField": boundary.get("budgetField"), "today": today,
                "preferredMonthlyRent": preferred_rent,
                "candidateBudgetLimit": ceiling + extra, "mainBudgetConstraints": budget_constraints, "recommendMain": recommend_main,
                "boundaryPolicy": criteria.get("boundaryAdvice", "AUTO"), "confirmedCriteria": retained_criteria,
                "mainRecommendationAllowedIds": [i for i in (main_ids if focus in {"NEARBY", "COST", "SPACE", "AMENITIES"} else main_selection_ids(main_listings, criteria))
                    if not any((item.get("_costEvidence") or {}).get(k) is False for item in main_listings if item["id"] == i for k in ("motorbikesAllowed", "carsAllowed"))],
                "mainListings": [{"id": item["id"], "rent": item.get("pricing", {}).get("amount"),
                                  "rentDifferenceFromPreference": (number(item["pricing"]["amount"]) - preferred_rent
                                      if preferred_rent is not None and item.get("pricing", {}).get("amount") is not None
                                      and item.get("pricing", {}).get("currency") == "VND"
                                      and item.get("pricing", {}).get("unit") in {"MONTH", "ROOM_MONTH"} else None),
                                  "usefulReasonFields": useful_main_fields(mains[item["id"]], {i:f for i,f in mains.items() if i!=item["id"]}, criteria),
                                  "factColumn": column} for column, item in enumerate(main_listings)],
                "candidates": [{"id": item["id"], "rent": item["rent"], "budgetOverrun": item["rent"] - ceiling,
                                "factColumn": len(main_listings) + column,
                                "wholePageAdvantageFields": _whole_page_advantages(item["facts"], mains, criteria),
                                "verifiedComparisons": _verified_comparisons(item["facts"], mains)} for column, item in enumerate(pool.values())],
                "factMatrix": _judge_matrix(list(mains.values()) + [item["facts"] for item in pool.values()]),
                "readAt": boundary.get("readAt")}
    evidence["recommendationFocus"] = focus
    from homespace_ai.application.renter_consultation import source_quotes, validate as validate_consultation
    quotes = source_quotes(criteria)
    if quotes:
        evidence["consultationQuotes"] = quotes
        evidence["questionsAlreadyAsked"] = criteria.get("guidanceAsked") or []
    if compare_priorities:
        evidence["priorityOptions"] = {}
        for objective in ("COST", "SPACE", "AMENITIES"):
            matrix = {i: scoped_facts(row, objective) for i, row in all_facts.items()}
            evidence["priorityOptions"][objective] = {"factMatrix": _judge_matrix(list(matrix.values())),
                "listings": [{"id": i, "usefulReasonFields": useful_main_fields(row, {j:f for j,f in matrix.items() if j != i}, criteria)} for i,row in matrix.items()]}
    if nearby_only:
        evidence["observedNearby"] = {identifier: places for identifier, places in (observed_nearby or {}).items() if identifier in mains}
    if profile_comparison:
        evidence["profileComparison"] = True
        evidence["observedNearby"] = {identifier: places for identifier, places in (observed_nearby or {}).items() if identifier in mains}
        for item in evidence["mainListings"]:
            item["knownProfileFields"] = [path for path in mains[item["id"]] if not path.startswith("nearby.")]
    if len(json.dumps(evidence, ensure_ascii=False, default=str).encode()) > 120000:
        raise ListingToolError("Boundary evidence exceeds its input budget")
    decision = await generator.generate_value_advice(question=question, evidence=evidence)
    if not isinstance(decision, dict):
        raise ListingToolError("Invalid boundary decision")
    consultation = validate_consultation(decision.get("contextAdvice"), quotes)
    main = _main_recommendation(decision.get("mainRecommendation"), mains, main_listings, criteria,
                                focus=focus) if recommend_main else None
    priorities = []
    if compare_priorities:
        raw = decision.get("priorityRecommendations") or []
        if not isinstance(raw, list) or len(raw) > 3:
            raise ListingToolError("Invalid priority recommendations")
        seen = set()
        for row in raw:
            if not isinstance(row, dict) or row.get("focus") not in {"COST", "SPACE", "AMENITIES"} or row["focus"] in seen:
                raise ListingToolError("Invalid recommendation focus")
            seen.add(row["focus"])
            matrix = {i: scoped_facts(f, row["focus"]) for i,f in all_facts.items()}
            chosen = _main_recommendation(row, matrix, main_listings, criteria, focus=row["focus"])
            if chosen:
                priorities.append(chosen | {"focus": row["focus"]})
        # The visible conditional choice is authoritative for follow-up references.
        # A second (hidden) main choice for the same objective must never diverge.
        main = next((p for p in priorities if p["focus"] == focus), None) or main
        if main and focus in {"COST", "SPACE", "AMENITIES"} and not any(p["focus"] == focus for p in priorities):
            priorities.append(main | {"focus": focus})
        order = {"COST": 0, "SPACE": 1, "AMENITIES": 2}
        priorities.sort(key=lambda p: order[p["focus"]])
    boundary_outcome = {"status": "NO_CLEAR_ADVANTAGE", "reason": "MODEL_ABSTAINED"}
    try:
        suggestion = _boundary_result(decision, pool, mains, main_listings, criteria, ceiling, extra, allow_at_ceiling)
        if suggestion:
            boundary_outcome = {"status": "SUGGESTED", "reason": "VERIFIED_WHOLE_PAGE_ADVANTAGE"}
        elif not pool:
            boundary_outcome = {"status": "UNAVAILABLE", "reason": "NO_USABLE_CANDIDATES"}
        elif decision.get("selectedId") is not None:
            boundary_outcome = {"status": "NO_CLEAR_ADVANTAGE", "reason": "NO_VERIFIED_WHOLE_PAGE_ADVANTAGE"}
    except ListingToolError:
        if not recommend_main:
            raise
        suggestion = None  # A bad optional proof never removes a valid main recommendation.
        boundary_outcome = {"status": "UNAVAILABLE", "reason": "INVALID_BOUNDARY_EVIDENCE"}
    if profile_comparison and recommend_main:
        rows = profile_assessments(decision.get("profileAssessments"), mains, criteria)
        return {"main": main, "boundary": suggestion, "profileAssessments": rows, "contextAdvice": consultation}
    return {"main": main, "boundary": suggestion, "priorities": priorities, "contextAdvice": consultation,
            "boundaryOutcome": boundary_outcome} if recommend_main else suggestion


def render_no_boundary(check: dict) -> str:
    """Only report an actual check; skipped follow-ups never claim a fresh search."""
    status = check.get("status")
    if status in {"NO_CANDIDATES", "NO_CLEAR_ADVANTAGE"}:
        return "Ngoài ra, mình chưa thấy phòng nào đáng để bạn tăng thêm ngân sách."
    if status in {"CHECKING", "UNAVAILABLE"}:
        return ("Mình chưa kiểm tra được đầy đủ các lựa chọn cao hơn ngân sách lúc này; "
                "các phòng trong bảng vẫn đúng tiêu chí bạn đã đưa.")
    return ""


def profile_assessments(raw, mains: dict, criteria: dict) -> list[dict]:
    """The model chooses relevant facts, but only freshly verified fields become customer prose."""
    if raw is None:
        return []
    if (not isinstance(raw, list) or len(raw) != len(mains)
            or any(not isinstance(row, dict) for row in raw)
            or {row.get("listingId") for row in raw} != set(mains)):
        raise ListingToolError("Invalid profile comparison scope")
    result = []
    for row in raw:
        identifier = row["listingId"]
        facts = mains[identifier]
        useful = useful_main_fields(facts, {i:f for i,f in mains.items() if i != identifier}, criteria)
        out = {"listingId": identifier}
        for key, limit in (("strengths", 3), ("considerations", 2)):
            fields = row.get(key)
            if (not isinstance(fields, list) or len(fields) > limit
                    or any(not isinstance(path, str) or path not in facts for path in fields)
                    or len(set(fields)) != len(fields)):
                raise ListingToolError("Invalid profile comparison fields")
            out[key] = [{"field": path, "label": facts[path]["label"], "value": facts[path]["value"],
                         "display": _display(facts[path])} for path in fields
                        if not path.startswith("nearby.") and not _ignored(facts[path], criteria)
                        and (key != "strengths" or path in useful)]
        if set(row["strengths"]) & set(row["considerations"]):
            raise ListingToolError("A profile fact cannot be both an advantage and a tradeoff")
        result.append(out)
    return result


def _main_recommendation(raw, mains: dict, listings: list[dict], criteria: dict, *, nearby_only: bool = False, focus="OVERALL") -> dict | None:
    if not isinstance(raw, dict) or raw.get("listingId") is None:
        return None
    identifier, fields = raw.get("listingId"), raw.get("fields")
    if identifier not in mains or not isinstance(fields, list) or len(fields) > 2 or len(set(fields)) != len(fields):
        raise ListingToolError("Invalid main recommendation")
    if focus not in {"NEARBY", "COST", "SPACE", "AMENITIES"} and not nearby_only and identifier not in main_selection_ids(listings, criteria):
        raise ListingToolError("Main recommendation ignores the default privacy preference")
    useful = useful_main_fields(mains[identifier], {i:f for i,f in mains.items() if i!=identifier}, criteria)
    reasons = []
    for path in fields:
        if path not in useful:
            continue  # Shared facts and disadvantages cannot become positive recommendation reasons.
        if path == "pricing.amount":
            listing = next(item for item in listings if item["id"] == identifier)
            price = listing.get("pricing") or {}
            if price.get("currency") == "VND" and price.get("unit") in {"MONTH", "ROOM_MONTH"}:
                amount = price["amount"]
                reasons.append({"field": path, "label": "Tiền thuê", "display": formatted(amount) + "đ/tháng", "value": amount})
        else:
            fact = mains[identifier].get(path)
            if fact is not None and not _ignored(fact, criteria):
                reasons.append({"field": path, "label": fact["label"], "display": _display(fact), "value": fact["value"]})
    if not reasons and len(mains) != 1:
        return None
    # A shared benefit may separate a subgroup but cannot justify selecting one of its equal peers.
    for peer_id, peer in mains.items():
        if peer_id == identifier:
            continue
        changes = [_comparison(mains[identifier][r["field"]], peer[r["field"]]) if r["field"] in peer else None for r in reasons]
        if not any(c == 1 or c == 2 and _context_improves(mains[identifier][r["field"]], peer[r["field"]], criteria)
                   for c,r in zip(changes, reasons)):
            return None
    if any((item.get("_costEvidence") or {}).get(k) is False for item in listings if item["id"] == identifier for k in ("motorbikesAllowed", "carsAllowed")):
        return None
    return {"listingId": identifier, "reasons": reasons}


def reason_text(reason: dict) -> str:
    path, label, shown = reason["field"], _clean(reason["label"]), _clean(reason["display"])
    raw = reason.get("value")
    if path.startswith("cost."):
        return ("chi phí cố định **" if path.endswith("fixedMonthlyTotal") else "chi phí ước tính **") + shown + "**"
    if path == "pricing.amount":
        return f"giá thuê **{shown}**"
    if path == "areaM2":
        return f"rộng **{shown}**"
    if path.startswith("amenities."):
        return f"có **{label}**" if raw is True else f"không có **{label}**"
    if path == "pricing.managementFeeIncluded":
        return "giá đã gồm **phí quản lý**" if raw is True else "**phí quản lý** tính riêng"
    if path == "pricing.negotiable":
        return "có thể **thương lượng thêm về giá thuê**" if raw else "giá thuê **không thương lượng**"
    if path.startswith("charges."):
        kind = path.split(".")[1]
        fee = {"SERVICE_OR_GARBAGE": "phí dịch vụ và rác", "INTERNET": "phí Internet", "MANAGEMENT": "phí quản lý",
               "MOTORBIKE_PARKING": "phí gửi xe máy", "CAR_PARKING": "phí gửi ô tô",
               "ELECTRICITY": "tiền điện", "WATER": "tiền nước"}.get(kind, label.lower())
        if path.endswith(".includedInRent"):
            return f"tiền thuê đã bao gồm **{fee}**" if raw is True else f"tiền thuê **chưa bao gồm {fee}**"
        return f"{fee} ở mức **{shown}**"
    if path.endswith(".hasWindow") and raw is True:
        return "có **cửa sổ**"
    if path.endswith(".restroomType"):
        return "có **nhà vệ sinh riêng**" if raw == "PRIVATE" else "dùng **nhà vệ sinh chung**"
    if path.endswith(".kitchenType"):
        return "có **bếp riêng**" if raw == "PRIVATE" else "dùng **bếp chung**" if raw == "SHARED" else "chưa có khu bếp"
    if path.endswith(".balconyType"):
        return "có **ban công riêng**" if raw == "PRIVATE" else "dùng **ban công chung**" if raw == "SHARED" else "chưa có ban công"
    if path.endswith(".accessType"):
        return "có **lối đi riêng**" if raw in _PRIVATE_USE else "dùng **lối đi chung**"
    if path.endswith(".electricMeterType"):
        return "có **đồng hồ điện riêng**" if raw in _PRIVATE_USE else "dùng **đồng hồ điện chung**"
    if path.endswith(".waterMeterType"):
        return "có **đồng hồ nước riêng**" if raw in _PRIVATE_USE else "dùng **đồng hồ nước chung**"
    if path.endswith(".maxOccupants"):
        return f"có thể ở tối đa **{formatted(raw)} người**"
    if path in {"maxMotorbikeCount", "maxCarCount"}:
        vehicle = "xe máy" if path == "maxMotorbikeCount" else "ô tô"
        return f"có chỗ gửi tối đa **{formatted(raw)} {vehicle}**" if number(raw) > 0 else f"không nhận gửi {vehicle}"
    if path.endswith(".furnishingStatus"):
        return {"UNFURNISHED": "chưa có nội thất bàn giao", "PARTIALLY_FURNISHED": "được bàn giao **một phần nội thất**",
                "FULLY_FURNISHED": "được bàn giao **đầy đủ nội thất**", "BASIC": "có **nội thất cơ bản**",
                "LUXURY": "có **nội thất cao cấp**"}.get(raw, f"nội thất được bàn giao ở mức **{shown.lower()}**")
    if path.endswith(".hasMezzanine"):
        return "có **gác lửng**" if raw else "không có gác lửng"
    if path == "availableFrom":
        return f"có thể nhận từ **{shown}**"
    if isinstance(raw, bool):
        return f"có **{label.lower()}**" if raw else f"không có **{label.lower()}**"
    if path.startswith("nearby."):
        return f"quanh phòng có **{shown}**"
    return f"{label.lower()} **{shown}**"


def fact_phrase(path: str, fact: dict) -> str:
    phrase = reason_text({"field": path, "label": fact["label"], "display": _display(fact), "value": fact["value"]})
    return "có " + phrase if path == "pricing.amount" else phrase


def render_main(decision: dict, main_listings: list[dict], references: list[str] | None = None) -> str:
    ids = [item["id"] for item in main_listings]
    identifier = decision["listingId"]
    if identifier not in ids:
        raise ListingToolError("Main recommendation is outside the displayed page")
    noun = {"ROOM": "Phòng", "APARTMENT": "Căn", "HOUSE": "Nhà"}.get(main_listings[ids.index(identifier)].get("category"), "Tin")
    reasons = " và ".join(reason_text(r) for r in decision["reasons"])
    ordinal = (references or ids).index(identifier) + 1
    lead = f"**Mình gợi ý bạn cân nhắc [{noun} {ordinal}](/rent/{identifier})**"
    return f"{lead} vì {reasons}." if reasons else f"{lead} trong nhóm đáp ứng các tiêu chí bạn đã nêu."


def render_priorities(decisions, listings, scope):
    rows = []
    for choice in decisions[:3]:
        identifier = choice["listingId"]
        noun = {"ROOM": "Phòng", "APARTMENT": "Căn", "HOUSE": "Nhà"}.get(next(x for x in listings if x["id"] == identifier).get("category"), "Tin")
        rows.append(({"COST": "Tiết kiệm chi phí", "SPACE": "Không gian rộng", "AMENITIES": "Tiện nghi sinh hoạt"}[choice["focus"]],
            f"[{noun} {scope.index(identifier)+1}](/rent/{identifier})", " và ".join(reason_text(r) for r in choice["reasons"])))
    # The reusable renderer escapes links, so insert only server-generated, verified internal links after escaping.
    if not rows:
        return ""
    from homespace_ai.application.listing_table import _cell
    return "| Nếu bạn ưu tiên | Có thể cân nhắc | Điểm khác biệt |\n| --- | --- | --- |\n" + "\n".join(
        "| " + a + " | " + b + " | " + _cell(c, 300) + " |" for a,b,c in rows)


def _boundary_result(decision, pool, mains, main_listings, criteria, ceiling, extra, allow_at_ceiling):
    main_ids = [item["id"] for item in main_listings]
    identifier = decision.get("selectedId")
    if identifier is None:
        return None
    compared = decision.get("comparedListingIds")
    if identifier not in pool or not isinstance(compared, list) or len(compared) != len(main_ids) or set(compared) != set(main_ids):
        raise ListingToolError("Boundary decision did not compare the complete current page")
    candidate = pool[identifier]
    advantages = _proofs(decision.get("advantages"), candidate["facts"], mains, advantage=True)
    allowed = set(_whole_page_advantages(candidate["facts"], mains, criteria))
    # Never render a partial-group benefit first and hide the actual novel benefit.
    # Every retained highlight, not merely the union of proofs, must beat the group.
    advantages = [proof for proof in advantages if proof["field"] in allowed
                  and {c["listingId"] for c in proof["comparisons"]} == set(main_ids)]
    if not advantages:
        return None
    tradeoffs = _proofs(decision.get("tradeoffs"), candidate["facts"], mains, advantage=False)
    noted = {p["field"] for p in tradeoffs}
    for path, fact in candidate["facts"].items():
        if path in noted or fact["direction"] == "CONTEXT":
            continue
        worse = [i for i in main_ids if path in mains[i] and (_comparison(fact, mains[i][path]) or 0) < 0]
        if worse:
            tradeoffs.append({"field": path, "fact": fact, "comparisons": [{"listingId": i, "fact": mains[i][path]} for i in worse]})
    # The judge chooses whether the complete offer is worthwhile. Known regressions are
    # still disclosed even when it omits them; their count is not a quality score or veto.
    return {"listingId": identifier, "candidateRent": candidate["rent"], "budgetCeiling": ceiling,
            "budgetOverrun": candidate["rent"] - ceiling, "allowAtCeiling": allow_at_ceiling, "comparedListingIds": main_ids,
            "advantages": advantages, "tradeoffs": tradeoffs}


def _display(fact: dict) -> str:
    value = fact["display"]
    if isinstance(value, bool):
        text = "Có" if value else "Không"
    elif isinstance(value, (int, float, Decimal)):
        text = formatted(value)
    else:
        text = _clean(str(value))
    if fact.get("unit") and fact["unit"] not in {"BOOLEAN", "ENUM"}:
        text += " " + _clean(str(fact["unit"]))
    return text


def render(decision: dict, main_listings: list[dict], boundary: dict) -> str:
    ids = [item["id"] for item in main_listings]
    identifier = str(UUID(decision["listingId"]))
    if identifier in ids or identifier not in boundary.get("candidateIds", []) or set(decision["comparedListingIds"]) != set(ids):
        raise ListingToolError("Invalid rendered boundary reference")
    ceiling, rent, extra = number(boundary["budgetCeiling"]), number(decision["candidateRent"]), number(boundary["maxExtraMonthly"])
    if (not ceiling <= rent <= ceiling + extra or rent == ceiling and not decision.get("allowAtCeiling")
            or number(decision["budgetOverrun"]) != rent - ceiling):
        raise ListingToolError("Rendered boundary exceeds the customer's budget window")
    boundary_text = (f"**vượt ngân sách {formatted(rent-ceiling)}đ/tháng** so với mức {formatted(ceiling)}đ"
                     if rent > ceiling else f"**chạm mức ngân sách {formatted(ceiling)}đ/tháng**")
    proof = decision["advantages"][0]
    if {c["listingId"] for c in proof["comparisons"]} != set(ids):
        raise ListingToolError("Boundary highlight does not improve on the complete page")
    highlight = proof["fact"]
    gains = fact_phrase(proof["field"], highlight)
    # One short baseline explains what the extra rent buys. Do not dump all rows.
    baselines = list(dict.fromkeys(_display(c["fact"]) for c in proof["comparisons"]))
    if len(baselines) == 1:
        gains += f", trong khi cả {len(ids)} phòng hiện tại đều {fact_phrase(proof['field'], proof['comparisons'][0]['fact'])}"
    elif highlight["direction"] in {"HIGHER", "LOWER"} and all(isinstance(c["fact"]["value"], (int, float, Decimal))
                                                           and not isinstance(c["fact"]["value"], bool) for c in proof["comparisons"]):
        best = (max if highlight["direction"] == "HIGHER" else min)(proof["comparisons"], key=lambda c: number(c["fact"]["value"]))["fact"]
        gains += f" (mức tốt nhất trong nhóm hiện tại: {_display(best)})"
    result = (f"**Một lựa chọn ngoài ngân sách để cân nhắc:** [Xem tin gợi ý](/rent/{identifier}) giá "
              f"**{formatted(rent)}đ/tháng**, {boundary_text}. Sau khi đối chiếu cả nhóm, điểm đáng cân nhắc là: {gains}.")
    return result
