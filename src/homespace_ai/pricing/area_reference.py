"""Homepage price reference: the trained model prices a typical unit in a ward, with a few fields the visitor may change.

Ward positions and the typical unit of each category are packed into price_model.pkl by the lab, so this reads nothing else.
"""
from homespace_ai.pricing.estimator import estimate_price, load_bundle


class AreaReferenceUnavailable(RuntimeError):
    pass


class OutsideTrainingData(Exception):
    """The values are outside what the model has learned: it would only copy its nearest examples. The message is shown as is."""


CATEGORY_NAME = {"ROOM": "phòng trọ", "APARTMENT": "căn hộ", "HOUSE": "nhà"}


def _span(pair: list) -> str:
    return f"từ {round(pair[0])} đến {round(pair[1])}"


def _check_inside_training_data(bundle: dict, category: str, area_m2: float, bedrooms: int | None, bathrooms: int | None) -> None:
    ranges = (bundle.get("ranges") or {}).get(category)
    if not ranges:  # a pkl from before the ranges were packed: nothing to check against
        return
    counts = category != "ROOM"  # a room is priced by area and furnishing only
    outside = not ranges["area_m2"][0] <= area_m2 <= ranges["area_m2"][1]
    for value, key in ((bedrooms, "bedroom_count"), (bathrooms, "bathroom_count")):
        if counts and value is not None and not ranges[key][0] <= value <= ranges[key][1]:
            outside = True
    if outside:
        parts = [f"diện tích {_span(ranges['area_m2'])} m²"]
        if counts:
            parts += [f"{_span(ranges['bedroom_count'])} phòng ngủ", f"{_span(ranges['bathroom_count'])} phòng tắm"]
        raise OutsideTrainingData(
            f"Thông tin này nằm ngoài dữ liệu model đã học ({CATEGORY_NAME[category]}: {', '.join(parts)}). Hãy nhập trong khoảng này.")


def _lookup(ward_id: str, category: str) -> tuple[dict, dict, dict]:
    bundle = load_bundle()  # raises PriceModelUnavailable when there is no model
    ward = (bundle.get("wards") or {}).get(ward_id)
    unit = (bundle.get("defaults") or {}).get(category)
    if not ward or not unit:
        raise AreaReferenceUnavailable(f"no ward position or typical unit for ward {ward_id} / {category}")
    return bundle, ward, unit


def _count(value) -> int | None:
    return None if value is None else int(round(value))


def form_defaults(ward_id: str, category: str) -> dict:
    """The values the form starts with: the most common ones of this category."""
    _, ward, unit = _lookup(ward_id, category)
    rooms = category != "ROOM"  # a room is priced by area and furnishing, not by bedroom/bathroom counts
    return {"wardId": ward_id, "wardName": ward["name"], "category": category, "areaM2": int(unit["area_m2"]),
            "bedroomCount": _count(unit.get("bedroom_count")) if rooms else None,
            "bathroomCount": _count(unit.get("bathroom_count")) if rooms else None,
            "furnishingStatus": unit["furnishing_status"]}


def area_estimate(ward_id: str, category: str, area_m2: float, bedroom_count: int | None = None,
                  bathroom_count: int | None = None, furnishing_status: str | None = None) -> dict:
    """Run the trained model for a typical unit of the category at the ward's position, with the visitor's changes on top."""
    bundle, ward, unit = _lookup(ward_id, category)
    _check_inside_training_data(bundle, category, area_m2, bedroom_count, bathroom_count)
    listing = {**unit, "category": category, "area_m2": area_m2, "lat": ward["lat"], "lon": ward["lon"]}
    if furnishing_status:
        listing["furnishing_status"] = furnishing_status
    if category != "ROOM":
        if bedroom_count is not None:
            listing["bedroom_count"] = bedroom_count
        if bathroom_count is not None:
            listing["bathroom_count"] = bathroom_count
    result = estimate_price(listing)
    return {**result, "wardId": ward_id, "wardName": ward["name"], "category": category,
            "dataNote": bundle.get("data_note", "")}
