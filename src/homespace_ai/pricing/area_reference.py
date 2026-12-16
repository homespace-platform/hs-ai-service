"""Homepage price reference: the trained model prices a typical unit in a ward, with a few fields the visitor may change.

Ward positions and the typical unit of each category are packed into price_model.pkl by the lab, so this reads nothing else.
"""
from homespace_ai.pricing.estimator import estimate_price, load_bundle, supported_ward


class AreaReferenceUnavailable(RuntimeError):
    pass


def _lookup(ward_id: str, category: str) -> tuple[dict, dict, dict]:
    bundle = load_bundle()  # raises PriceModelUnavailable when there is no model
    ward = supported_ward(bundle, ward_id, category)
    unit = (bundle.get("defaults") or {}).get(category)
    if not ward or not unit:
        raise AreaReferenceUnavailable(f"no ward position or typical unit for ward {ward_id} / {category}")
    return bundle, ward, unit


def form_defaults(ward_id: str, category: str) -> dict:
    """The values the form starts with: the most common ones of this category."""
    _, ward, unit = _lookup(ward_id, category)
    return {"wardId": ward_id, "wardName": ward["name"], "category": category, "areaM2": int(unit["area_m2"]),
            "bedroomCount": None, "bathroomCount": None,
            "furnishingStatus": unit["furnishing_status"]}


def area_estimate(ward_id: str, category: str, area_m2: float, bedroom_count: int | None = None,
                  bathroom_count: int | None = None, furnishing_status: str | None = None) -> dict:
    """Run the trained model for a typical unit of the category at the ward's position, with the visitor's changes on top."""
    bundle, ward, unit = _lookup(ward_id, category)
    listing = {**unit, "ward_id": ward_id, "category": category, "area_m2": area_m2, "lat": ward["lat"], "lon": ward["lon"]}
    if furnishing_status:
        listing["furnishing_status"] = furnishing_status
    result = estimate_price(listing, bundle)
    return {**result, "wardId": ward_id, "wardName": ward["name"], "category": category,
            "dataNote": bundle.get("data_note", "")}
