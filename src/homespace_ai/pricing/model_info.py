"""Thông tin model giá cho admin: độ tươi và độ chính xác đo lúc train."""
from datetime import datetime, timezone

from homespace_ai.pricing.estimator import MIN_SAMPLES

STALE_AFTER_DAYS = 30


def _slices(metrics: dict, key: str) -> list[dict]:
    return [{"name": name, "rows": v.get("n"), "mape": v.get("MAPE_%")} for name, v in (metrics.get(key) or {}).items()]


def model_info(bundle: dict, now: datetime | None = None) -> dict:
    m = bundle.get("metrics") or {}
    trained = datetime.fromisoformat(bundle["trained_at"].replace("Z", "+00:00"))
    if trained.tzinfo is None:
        trained = trained.replace(tzinfo=timezone.utc)
    days = ((now or datetime.now(timezone.utc)) - trained).days
    ml, base, unseen = m.get("test_ml") or {}, m.get("test_baseline") or {}, m.get("unseen_wards_ml")
    return {
        "dataNote": bundle.get("data_note", ""), "minSamples": MIN_SAMPLES,
        "supportedWards": sum(any(n >= MIN_SAMPLES for n in ward.get("samples", {}).values())
                              for ward in bundle.get("wards", {}).values()),
        "trainedAt": bundle["trained_at"], "daysSinceTrained": days, "staleAfterDays": STALE_AFTER_DAYS,
        "stale": days > STALE_AFTER_DAYS, "sklearnVersion": bundle.get("sklearn_version"),
        "trainRows": m.get("n_train"), "testRows": m.get("n_test"), "heldOutRows": m.get("n_held_out_rows"),
        "overall": {"mape": ml.get("MAPE_%"), "r2": ml.get("R2"), "baselineMape": base.get("MAPE_%")},
        "unseenWards": {"mape": unseen.get("MAPE_%"),
                        "baselineMape": (m.get("unseen_wards_baseline") or {}).get("MAPE_%")} if unseen else None,
        "byCategory": _slices(m, "test_by_category"), "byZone": _slices(m, "test_by_zone"),
        "byWardSize": _slices(m, "test_by_ward_size"),
    }
