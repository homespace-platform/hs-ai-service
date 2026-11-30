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


def estimate_price(listing: dict) -> dict:
    bundle = load_bundle()
    ppm = float(np.exp(bundle["model"].predict(np.array([feature_row(listing)]))[0]))  # model đoán log(giá/m²)
    price = ppm * listing["area_m2"]
    # Khoảng giá = ±sai số phần trăm đo trên tập kiểm thử (MAPE), không phải khoảng tin cậy thống kê.
    margin = bundle["metrics"]["test_ml"]["MAPE_%"] / 100
    rnd = lambda v: int(round(v / ROUND_TO) * ROUND_TO)
    return {"estimate": rnd(price), "low": rnd(price * (1 - margin)), "high": rnd(price * (1 + margin)),
            "pricePerM2": int(round(ppm)), "marginPercent": round(margin * 100, 1), "trainedAt": bundle["trained_at"]}
