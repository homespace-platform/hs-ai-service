import asyncio
from typing import Literal

import structlog
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import BaseModel, Field

from homespace_ai.core.api_response import ApiResponse
from homespace_ai.core.security import UserContext, get_current_user, require_admin
from homespace_ai.pricing.area_reference import AreaReferenceUnavailable, area_estimate, form_defaults
from homespace_ai.pricing.estimator import OutsideTrainingData, PriceModelUnavailable, estimate_price, load_bundle
from homespace_ai.pricing.explain import explain_price
from homespace_ai.pricing.model_info import model_info

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/price", tags=["Price"])

Furnishing = Literal["UNFURNISHED", "BASIC", "PARTIALLY_FURNISHED", "FULLY_FURNISHED", "LUXURY"]
Kind = Literal["PRIVATE", "SHARED", "NONE"]
# Vùng model được train (TP.HCM); ngoài vùng này kết quả không đáng tin nên từ chối.
LAT_RANGE, LON_RANGE = (10.35, 11.20), (106.35, 107.05)


class PriceEstimateRequest(BaseModel):
    """Tên field khớp Core (hs-listing-service)."""
    category: Literal["ROOM", "APARTMENT", "HOUSE"]
    ward_id: str = Field(min_length=1, max_length=20)
    price_unit: Literal["MONTH", "ROOM_MONTH"]
    area_m2: float = Field(gt=0, le=2000)
    lat: float = Field(ge=LAT_RANGE[0], le=LAT_RANGE[1])
    lon: float = Field(ge=LON_RANGE[0], le=LON_RANGE[1])
    furnishing_status: Furnishing
    bedroom_count: int | None = Field(default=None, ge=0, le=30)
    bathroom_count: int | None = Field(default=None, ge=0, le=30)
    max_occupants: int | None = Field(default=None, ge=0, le=50)
    amenities: list[str] = Field(default_factory=list, max_length=30)
    # HOUSE
    land_area_m2: float | None = Field(default=None, ge=0, le=5000)
    total_floors: int | None = Field(default=None, ge=0, le=50)
    frontage_width_m: float | None = Field(default=None, ge=0, le=100)
    has_garage: bool | None = None
    has_rooftop: bool | None = None
    # APARTMENT / ROOM
    floor_number: int | None = Field(default=None, ge=0, le=150)
    building_total_floors: int | None = Field(default=None, ge=0, le=150)
    # ROOM
    restroom_type: Literal["PRIVATE", "SHARED"] | None = None
    kitchen_type: Kind | None = None
    balcony_type: Kind | None = None
    has_window: bool | None = None
    has_mezzanine: bool | None = None
    parking_policy: Literal["NONE", "FREE", "PAID"] | None = None


class PriceEstimateResponse(BaseModel):
    estimate: int
    low: int
    high: int
    pricePerM2: int
    marginPercent: float
    trainedAt: str


@router.post("/estimate", response_model=ApiResponse[PriceEstimateResponse])
async def estimate(
    body: PriceEstimateRequest, _user: UserContext = Depends(get_current_user),
) -> ApiResponse[PriceEstimateResponse]:
    try:
        result = await asyncio.to_thread(estimate_price, body.model_dump())
    except OutsideTrainingData as error:
        raise HTTPException(status_code=422, detail=str(error)) from None
    except PriceModelUnavailable:
        raise HTTPException(status_code=503, detail="Chưa có model gợi ý giá.") from None
    return ApiResponse(result=PriceEstimateResponse(**result))


class AreaEstimateResponse(PriceEstimateResponse):
    wardId: str
    wardName: str
    category: Literal["ROOM", "APARTMENT", "HOUSE"]
    dataNote: str


class AreaDefaultsResponse(BaseModel):
    """The form's starting values (the most common ones of the category) and the model's answer for exactly those values."""
    wardId: str
    wardName: str
    category: Literal["ROOM", "APARTMENT", "HOUSE"]
    areaM2: int
    bedroomCount: int | None
    bathroomCount: int | None
    furnishingStatus: Furnishing
    estimate: AreaEstimateResponse


def _area_unavailable(error: Exception) -> HTTPException:
    logger.warning("area_reference_unavailable", reason=str(error))
    if isinstance(error, PriceModelUnavailable):
        return HTTPException(status_code=503, detail="Chưa có model gợi ý giá.")
    return HTTPException(status_code=404, detail="Chưa có số liệu ước tính cho khu vực này.")


# Public (guests see the homepage): the trained model prices a typical unit of a category in a ward.
@router.get("/area/defaults", response_model=AreaDefaultsResponse)
async def get_area_defaults(
    response: Response, wardId: str = Query(min_length=1, max_length=20),
    category: Literal["ROOM", "APARTMENT", "HOUSE"] = Query(),
) -> AreaDefaultsResponse:
    try:
        form = form_defaults(wardId, category)
        estimate = await asyncio.to_thread(
            area_estimate, wardId, category, form["areaM2"], form["bedroomCount"], form["bathroomCount"], form["furnishingStatus"])
    except (AreaReferenceUnavailable, OutsideTrainingData, PriceModelUnavailable, KeyError, TypeError, ValueError) as error:
        raise _area_unavailable(error) from None
    response.headers["Cache-Control"] = "public, max-age=3600"
    return AreaDefaultsResponse(**form, estimate=AreaEstimateResponse(**estimate))


@router.get("/area/estimate", response_model=AreaEstimateResponse)
async def get_area_estimate(
    response: Response, wardId: str = Query(min_length=1, max_length=20),
    category: Literal["ROOM", "APARTMENT", "HOUSE"] = Query(), areaM2: float = Query(gt=0, le=500),
    bedroomCount: int | None = Query(default=None, ge=0, le=20), bathroomCount: int | None = Query(default=None, ge=0, le=20),
    furnishingStatus: Furnishing | None = Query(default=None),
) -> AreaEstimateResponse:
    try:
        result = await asyncio.to_thread(area_estimate, wardId, category, areaM2, bedroomCount, bathroomCount, furnishingStatus)
    except OutsideTrainingData as error:  # plain Vietnamese, meant for the visitor
        raise HTTPException(status_code=422, detail=str(error)) from None
    except (AreaReferenceUnavailable, PriceModelUnavailable, KeyError, TypeError, ValueError) as error:
        raise _area_unavailable(error) from None
    response.headers["Cache-Control"] = "public, max-age=3600"
    return AreaEstimateResponse(**result)


class PriceFactor(BaseModel):
    key: str
    deltaVnd: int


class PriceExplainResponse(PriceEstimateResponse):
    factors: list[PriceFactor]


@router.post("/explain", response_model=ApiResponse[PriceExplainResponse])
async def explain(
    body: PriceEstimateRequest, _user: UserContext = Depends(get_current_user),
) -> ApiResponse[PriceExplainResponse]:
    try:
        result = await asyncio.to_thread(lambda: explain_price(body.model_dump(), load_bundle()))
    except OutsideTrainingData as error:
        raise HTTPException(status_code=422, detail=str(error)) from None
    except PriceModelUnavailable:
        raise HTTPException(status_code=503, detail="Chưa có model gợi ý giá.") from None
    return ApiResponse(result=PriceExplainResponse(**result))


class MetricSlice(BaseModel):
    name: str
    rows: int | None = None
    mape: float | None = None


class OverallMetrics(BaseModel):
    mape: float | None = None
    r2: float | None = None
    baselineMape: float | None = None


class UnseenWards(BaseModel):
    mape: float | None = None
    baselineMape: float | None = None


class ModelInfoResponse(BaseModel):
    dataNote: str
    minSamples: int
    supportedWards: int
    trainedAt: str
    daysSinceTrained: int
    staleAfterDays: int
    stale: bool
    sklearnVersion: str | None = None
    trainRows: int | None = None
    testRows: int | None = None
    heldOutRows: int | None = None
    overall: OverallMetrics
    unseenWards: UnseenWards | None = None
    byCategory: list[MetricSlice]
    byZone: list[MetricSlice]
    byWardSize: list[MetricSlice]


@router.get("/model-info", response_model=ApiResponse[ModelInfoResponse])
async def get_model_info(_admin: UserContext = Depends(require_admin)) -> ApiResponse[ModelInfoResponse]:
    try:
        result = await asyncio.to_thread(lambda: model_info(load_bundle()))
    except PriceModelUnavailable:
        raise HTTPException(status_code=503, detail="Chưa có model gợi ý giá.") from None
    return ApiResponse(result=ModelInfoResponse(**result))
