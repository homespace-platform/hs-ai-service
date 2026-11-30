"""Biến một tin đăng thành vector số cho model giá. PHẢI khớp với hs-machine-learning/price/2_model/features.py
(cùng tên cột, cùng thứ tự). estimator.py so sánh thứ tự với file .pkl lúc nạp để phát hiện lệch.
"""
import math

FURNISH_ORDER = {"UNFURNISHED": 0, "BASIC": 1, "PARTIALLY_FURNISHED": 2, "FULLY_FURNISHED": 3, "LUXURY": 4}
CATEGORIES = ["ROOM", "APARTMENT", "HOUSE"]
CENTER = (10.7721, 106.6980)  # Chợ Bến Thành
NUMERIC = ["area_m2", "bedroom_count", "bathroom_count", "max_occupants", "lat", "lon", "dist_center_km",
           "land_area_m2", "total_floors", "frontage_width_m", "floor_number", "building_total_floors"]
BOOLEAN = ["has_garage", "has_rooftop", "has_window", "has_mezzanine"]
FEATURES = (NUMERIC + ["furnishing_level", "amenity_count", "has_elevator", "has_air_conditioner", "has_swimming_pool"]
            + BOOLEAN + ["restroom_private", "kitchen_private", "balcony_private", "parking_paid"]
            + [f"cat_{c}" for c in CATEGORIES])


def km_to_center(lat: float, lon: float) -> float:
    dy = (lat - CENTER[0]) * 111.0
    dx = (lon - CENTER[1]) * 111.0 * math.cos(math.radians(CENTER[0]))
    return math.hypot(dx, dy)


def feature_row(p: dict) -> list[float]:
    """p dùng đúng tên field của Core; field không áp dụng cho loại tin (None) tính là 0, giống lúc train."""
    num = lambda k: float(p.get(k) or 0)
    amenities = set(p.get("amenities") or [])
    row = {k: num(k) for k in NUMERIC}
    row["dist_center_km"] = km_to_center(p["lat"], p["lon"])
    row["furnishing_level"] = FURNISH_ORDER[p["furnishing_status"]]
    row["amenity_count"] = len(amenities)
    row["has_elevator"] = int("ELEVATOR" in amenities)
    row["has_air_conditioner"] = int("AIR_CONDITIONER" in amenities)
    row["has_swimming_pool"] = int("SWIMMING_POOL" in amenities)
    for k in BOOLEAN:
        row[k] = int(bool(p.get(k)))
    row["restroom_private"] = int(p.get("restroom_type") == "PRIVATE")
    row["kitchen_private"] = int(p.get("kitchen_type") == "PRIVATE")
    row["balcony_private"] = int(p.get("balcony_type") == "PRIVATE")
    row["parking_paid"] = int(p.get("parking_policy") == "PAID")
    for c in CATEGORIES:
        row[f"cat_{c}"] = int(p["category"] == c)
    return [row[f] for f in FEATURES]
