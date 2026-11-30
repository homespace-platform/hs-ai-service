"""What-if giải thích giá: mỗi nâng cấp là một biến thể của tin đăng; base + mọi biến thể predict MỘT lần (batch)."""
import numpy as np

from homespace_ai.pricing.features import FURNISH_ORDER, feature_row

STEP = 50_000
MAX_FACTORS = 5


def _with_amenity(p: dict, name: str) -> dict:
    return {**p, "amenities": [*(p.get("amenities") or []), name]}


def _candidates(p: dict) -> list[tuple[str, dict]]:
    """Nâng cấp áp dụng được và chưa có sẵn, do server chọn theo loại tin."""
    amenities, cat, out = set(p.get("amenities") or []), p["category"], []
    if FURNISH_ORDER[p["furnishing_status"]] < FURNISH_ORDER["FULLY_FURNISHED"]:
        out.append(("furnishing", {**p, "furnishing_status": "FULLY_FURNISHED"}))
    if cat == "ROOM":
        if p.get("restroom_type") != "PRIVATE":
            out.append(("restroom", {**p, "restroom_type": "PRIVATE"}))
        if p.get("kitchen_type") != "PRIVATE":
            out.append(("kitchen", {**p, "kitchen_type": "PRIVATE"}))
        if p.get("balcony_type") != "PRIVATE":
            out.append(("balcony", {**p, "balcony_type": "PRIVATE"}))
        if not p.get("has_window"):
            out.append(("window", {**p, "has_window": True}))
        if not p.get("has_mezzanine") and p["area_m2"] >= 20:
            out.append(("mezzanine", {**p, "has_mezzanine": True}))
        if "ELEVATOR" not in amenities:
            out.append(("elevator", _with_amenity(p, "ELEVATOR")))
    elif cat == "APARTMENT":
        for key, am in (("air_conditioner", "AIR_CONDITIONER"), ("elevator", "ELEVATOR"), ("swimming_pool", "SWIMMING_POOL")):
            if am not in amenities:
                out.append((key, _with_amenity(p, am)))
    else:  # HOUSE
        if "AIR_CONDITIONER" not in amenities:
            out.append(("air_conditioner", _with_amenity(p, "AIR_CONDITIONER")))
        if not p.get("has_garage"):
            out.append(("garage", {**p, "has_garage": True}))
        if not p.get("has_rooftop"):
            out.append(("rooftop", {**p, "has_rooftop": True}))
    return out


def explain_price(listing: dict, bundle: dict) -> dict:
    cands = _candidates(listing)
    rows = np.array([feature_row(p) for p in [listing, *(v for _, v in cands)]])
    ppm = np.exp(bundle["model"].predict(rows))  # model đoán log(giá/m²); 1 lần predict cho cả batch
    price = ppm * listing["area_m2"]
    margin = bundle["metrics"]["test_ml"]["MAPE_%"] / 100
    rnd = lambda v: int(round(v / 100_000) * 100_000)
    deltas = [(key, int(round((price[i + 1] - price[0]) / STEP) * STEP)) for i, (key, _) in enumerate(cands)]
    factors = sorted((d for d in deltas if d[1] >= STEP), key=lambda d: -d[1])[:MAX_FACTORS]
    return {"estimate": rnd(price[0]), "low": rnd(price[0] * (1 - margin)), "high": rnd(price[0] * (1 + margin)),
            "pricePerM2": int(round(ppm[0])), "marginPercent": round(margin * 100, 1), "trainedAt": bundle["trained_at"],
            "factors": [{"key": k, "deltaVnd": d} for k, d in factors]}
