"""Đoán giá thuê bằng model scikit-learn đã train ở hs-machine-learning. Không gọi LLM, không gọi mạng."""
from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np
import sklearn

from homespace_ai.pricing.features import FEATURES, feature_row

MODEL_PATH = Path(__file__).parent / "models" / "price_model.pkl"
ROUND_TO = 100_000


class PriceModelUnavailable(RuntimeError):
    pass


@lru_cache(maxsize=1)
def load_bundle(path: Path = MODEL_PATH) -> dict:
    # Chỉ mở file .pkl do chính chúng ta train và đóng gói cùng service (pickle lạ có thể chạy mã độc).
    try:
        bundle = joblib.load(path)
    except Exception as error:
        raise PriceModelUnavailable(f"Không nạp được model giá: {error}") from error
    if bundle["sklearn_version"] != sklearn.__version__:
        raise PriceModelUnavailable(f"scikit-learn {sklearn.__version__} khác bản train {bundle['sklearn_version']}")
    if bundle["features"] != FEATURES:
        raise PriceModelUnavailable("Danh sách đặc trưng của model không khớp features.py")
    # Lúc train dùng DataFrame (có tên cột); service đưa mảng số theo đúng thứ tự FEATURES nên bỏ kiểm tra tên cột.
    if hasattr(bundle["model"], "feature_names_in_"):
        del bundle["model"].feature_names_in_
    return bundle


MIN_SAMPLES = 10
CATEGORY_NAME = {"ROOM": "phòng trọ", "APARTMENT": "căn hộ", "HOUSE": "nhà"}


class OutsideTrainingData(Exception):
    """Safe to display in the price form."""


def supported_ward(bundle: dict, ward_id: str, category: str) -> dict | None:
    ward = bundle.get("wards", {}).get(ward_id)
    if ward and ward.get("samples", {}).get(category, 0) >= MIN_SAMPLES:
        return ward
    return None


def check_coverage(bundle: dict, listing: dict) -> list[str]:
    category = listing["category"]
    if not supported_ward(bundle, listing["ward_id"], category):
        raise OutsideTrainingData("Chưa đủ dữ liệu cho loại nhà này tại phường/xã đã chọn.")
    limits = bundle.get("ranges", {}).get(category, {})
    name = CATEGORY_NAME[category]
    if not limits.get("area_m2") or not limits.get("furnishing_status"):
        raise OutsideTrainingData("Chưa đủ dữ liệu để gợi ý giá.")
    lo, hi = limits["area_m2"]
    if not lo <= listing["area_m2"] <= hi:
        raise OutsideTrainingData(f"Chỉ có dữ liệu cho {name} từ {lo:g} đến {hi:g} m².")
    if listing["furnishing_status"] not in limits["furnishing_status"]:
        raise OutsideTrainingData(f"Chưa có dữ liệu cho {name} với mức nội thất này.")
    return limits["furnishing_status"]


def estimate_price(listing: dict, bundle: dict | None = None) -> dict:
    if bundle is None:
        bundle = load_bundle()
    check_coverage(bundle, listing)
    ppm = float(np.exp(bundle["model"].predict(np.array([feature_row(listing)]))[0]))  # model đoán log(giá/m²)
    price = ppm * listing["area_m2"]
    # Khoảng giá = ±sai số phần trăm đo trên tập kiểm thử (MAPE), không phải khoảng tin cậy thống kê.
    margin = bundle["metrics"]["test_ml"]["MAPE_%"] / 100
    rnd = lambda v: int(round(v / ROUND_TO) * ROUND_TO)
    return {"estimate": rnd(price), "low": rnd(price * (1 - margin)), "high": rnd(price * (1 + margin)),
            "pricePerM2": int(round(ppm)), "marginPercent": round(margin * 100, 1), "trainedAt": bundle["trained_at"]}
