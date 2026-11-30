"""Deterministic area price level: pure statistics and plain-Vietnamese templates. No LLM, no I/O."""
from math import ceil
from typing import Any

MIN_SAMPLE = 3
MONTHLY_UNITS = {"MONTH", "ROOM_MONTH"}
LABELS = {"ROOM": "phòng trọ", "APARTMENT": "căn hộ", "HOUSE": "nhà nguyên căn"}
UNAVAILABLE = ("Mình chưa lấy được số liệu giá lúc này. Bạn thử lại sau hoặc xem danh sách tin trên trang Nhà cho thuê.")


def monthly_rents(rows: list[dict[str, Any]]) -> list[float]:
    """Rent > 0 per month only.

    Core's costs rows set monthlyRent = price for MONTH/ROOM_MONTH and NULL for PERSON_MONTH when no occupant count is
    given, so a null/zero rent already drops per-person listings. `missingInputs` (occupants, motorbikes, kWh...) only
    limits the TOTAL cost, never the rent, so it must not be used to skip a row (it is set on every room).
    """
    rents = []
    for row in rows:
        unit = row.get("priceUnit")
        if unit is not None and unit not in MONTHLY_UNITS:
            continue
        raw = row.get("monthlyRent")
        try:
            value = float(raw)
        except (TypeError, ValueError):
            continue
        if value > 0 and value == value and value != float("inf"):
            rents.append(value)
    return rents


def _rank(values: list[float], p: float) -> float:
    return values[max(ceil(p * len(values)) - 1, 0)]  # nearest rank


def compute(rents: list[float], total: int | None = None) -> dict[str, Any] | None:
    """None when the sample is too small to summarise."""
    values = sorted(rents)
    n = len(values)
    if n < MIN_SAMPLE:
        return None
    mid = n // 2
    median = values[mid] if n % 2 else (values[mid - 1] + values[mid]) / 2
    return {"count": n, "median": median, "p25": _rank(values, 0.25), "p75": _rank(values, 0.75),
            "min": values[0], "max": values[-1], "total": max(total or n, n)}


def _m(value: float) -> str:
    return f"{value / 1_000_000:.1f}".replace(".", ",")


def render(stats: dict[str, Any] | None, category: str, area: str) -> str:
    label = LABELS[category]
    if stats is None:
        return (f"Hiện chưa đủ tin để tổng hợp giá {label} tại {area} (cần ít nhất {MIN_SAMPLE} tin có giá theo tháng). "
                "Bạn thử một khu vực rộng hơn nhé.")
    text = (f"Giá rao {label} tại {area}: mức giá ở giữa khoảng {_m(stats['median'])} triệu/tháng "
            "(một nửa số tin rẻ hơn, một nửa đắt hơn). "
            f"Một nửa số tin ở giữa có giá từ {_m(stats['p25'])} đến {_m(stats['p75'])} triệu/tháng; "
            f"rẻ nhất {_m(stats['min'])} triệu, đắt nhất {_m(stats['max'])} triệu. "
            f"Tính từ {stats['count']} tin đang đăng")
    if stats["total"] > stats["count"]:
        text += f" (lấy các tin mới nhất, trong tổng {stats['total']} tin của khu vực)"
    return text + ". Đây là giá rao để tham khảo, giá thuê thực tế có thể thương lượng với chủ nhà."


def chips(stats: dict[str, Any] | None, category: str, area: str, *, whole_city: bool) -> list[str]:
    """Rule-based follow-ups; 'Xem các tin' and 'Tìm' route to the normal search flow."""
    if whole_city:
        first = [f"Xem giá {LABELS[category]} theo một phường cụ thể"]
    else:
        first = [f"Xem các tin {LABELS[category]} ở {area}"]
    others = [f"Giá {name} ở {area}" for code, name in LABELS.items() if code != category]
    budget = []
    if stats:
        budget = [f"Tìm {LABELS[category]} dưới {ceil(stats['median'] / 1_000_000)} triệu ở {area}"]
    return first + others + budget
