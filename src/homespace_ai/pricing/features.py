"""Keep column order and encoding identical to hs-machine-learning/price/2_model/features.py."""

FURNISH_ORDER = {"UNFURNISHED": 0, "BASIC": 1, "PARTIALLY_FURNISHED": 2, "FULLY_FURNISHED": 3, "LUXURY": 4}
CATEGORIES = ["ROOM", "APARTMENT", "HOUSE"]
NUMERIC = ["area_m2", "lat", "lon"]
FEATURES = NUMERIC + ["furnishing_level"] + [f"cat_{c}" for c in CATEGORIES]


def feature_row(p: dict) -> list[float]:
    row = {k: p[k] for k in NUMERIC}
    row["furnishing_level"] = FURNISH_ORDER[p["furnishing_status"]]
    for c in CATEGORIES:
        row[f"cat_{c}"] = int(p["category"] == c)
    return [row[f] for f in FEATURES]
