"""What-if giải thích giá: mỗi nâng cấp là một biến thể của tin đăng; base + mọi biến thể predict MỘT lần (batch)."""
import numpy as np

from homespace_ai.pricing.estimator import check_coverage
from homespace_ai.pricing.features import FURNISH_ORDER, feature_row

STEP = 50_000


def explain_price(listing: dict, bundle: dict) -> dict:
    levels = check_coverage(bundle, listing)
    rows = [feature_row(listing)]
    if "FULLY_FURNISHED" in levels and FURNISH_ORDER[listing["furnishing_status"]] < FURNISH_ORDER["FULLY_FURNISHED"]:
        rows.append(feature_row({**listing, "furnishing_status": "FULLY_FURNISHED"}))
    ppm = np.exp(bundle["model"].predict(np.array(rows)))
    price = ppm * listing["area_m2"]
    margin = bundle["metrics"]["test_ml"]["MAPE_%"] / 100
    rnd = lambda v: int(round(v / 100_000) * 100_000)
    factors = []
    if len(rows) == 2:
        delta = int(round((price[1] - price[0]) / STEP) * STEP)
        if delta >= STEP:
            factors.append({"key": "furnishing", "deltaVnd": delta})
    return {"estimate": rnd(price[0]), "low": rnd(price[0] * (1 - margin)), "high": rnd(price[0] * (1 + margin)),
            "pricePerM2": int(round(ppm[0])), "marginPercent": round(margin * 100, 1), "trainedAt": bundle["trained_at"],
            "factors": factors}
