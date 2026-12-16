import pytest
from pydantic import ValidationError

from homespace_ai.api.v1.price import PriceEstimateRequest
from homespace_ai.pricing.estimator import OutsideTrainingData, estimate_price, load_bundle
from homespace_ai.pricing.features import FEATURES, feature_row

BEN_THANH = {"ward_id": "7948", "price_unit": "MONTH", "lat": 10.7704, "lon": 106.6951}
CU_CHI = {"ward_id": "28428", "price_unit": "MONTH", "lat": 10.9744, "lon": 106.4949}
APARTMENT = {"category": "APARTMENT", "area_m2": 60, "furnishing_status": "FULLY_FURNISHED", "bedroom_count": 2,
             "bathroom_count": 2, "max_occupants": 4, "floor_number": 10, "building_total_floors": 25,
             "amenities": ["ELEVATOR", "WIFI"]}


def test_bundle_matches_feature_list():
    assert load_bundle()["features"] == FEATURES
    assert len(feature_row({**APARTMENT, **BEN_THANH})) == len(FEATURES)


def test_thin_ward_is_skipped_and_range_brackets_estimate():
    center = estimate_price({**APARTMENT, **BEN_THANH})
    with pytest.raises(OutsideTrainingData):
        estimate_price({**APARTMENT, **CU_CHI})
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


def test_compact_features_ignore_legacy_fields():
    listing = {**APARTMENT, **BEN_THANH}
    expected = [60, BEN_THANH["lat"], BEN_THANH["lon"], 3, 0, 1, 0]
    assert feature_row(listing) == expected
    assert feature_row({**listing, "bedroom_count": 9, "bathroom_count": 5, "amenities": [], "floor_number": 1, "has_garage": True}) == expected
    assert feature_row({**listing, "category": "ROOM"}) == [60, *expected[1:4], 1, 0, 0]
