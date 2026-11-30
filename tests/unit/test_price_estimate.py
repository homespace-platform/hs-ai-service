import pytest
from pydantic import ValidationError

from homespace_ai.api.v1.price import PriceEstimateRequest
from homespace_ai.pricing.estimator import estimate_price, load_bundle
from homespace_ai.pricing.features import FEATURES, feature_row

BEN_THANH = {"lat": 10.7704, "lon": 106.6951}
CU_CHI = {"lat": 10.9744, "lon": 106.4949}
APARTMENT = {"category": "APARTMENT", "area_m2": 60, "furnishing_status": "FULLY_FURNISHED", "bedroom_count": 2,
             "bathroom_count": 2, "max_occupants": 4, "floor_number": 10, "building_total_floors": 25,
             "amenities": ["ELEVATOR", "WIFI"]}


def test_bundle_matches_feature_list():
    assert load_bundle()["features"] == FEATURES
    assert len(feature_row({**APARTMENT, **BEN_THANH})) == len(FEATURES)


def test_center_costs_more_than_outer_and_range_brackets_estimate():
    center = estimate_price({**APARTMENT, **BEN_THANH})
    outer = estimate_price({**APARTMENT, **CU_CHI})
    assert center["estimate"] > 1.5 * outer["estimate"]
    assert center["low"] < center["estimate"] < center["high"]


def test_request_rejects_outside_hcm_and_bad_enum():
    base = {**APARTMENT, **BEN_THANH}
    PriceEstimateRequest(**base)
    with pytest.raises(ValidationError):
        PriceEstimateRequest(**{**base, "lat": 21.03, "lon": 105.85})  # Hà Nội
    with pytest.raises(ValidationError):
        PriceEstimateRequest(**{**base, "category": "OFFICE"})
    with pytest.raises(ValidationError):
        PriceEstimateRequest(**{**base, "area_m2": 0})
