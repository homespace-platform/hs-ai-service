"""Owner pre-check before "Gửi duyệt": the same hard rules + Jev questions as the moderation worker, on the form content.

MANUAL blocks the submit on web/mobile; UNAVAILABLE (Jev off, over quota, failing) lets the owner submit as before, so
AI trouble never blocks posting. The worker still reviews the submitted listing afterwards.
"""

import asyncio
from typing import Any

import structlog
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field

from homespace_ai.api.v1.rental_request_review import get_jev
from homespace_ai.application.listing_moderation import QUESTIONS, decide, hard_rules, moderation_state
from homespace_ai.application.listing_moderation_worker import price_estimate
from homespace_ai.core.api_response import ApiResponse
from homespace_ai.core.config import Settings, get_settings
from homespace_ai.core.security import UserContext, get_current_user

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/agent/listings", tags=["Listing Pre-check"])

Text = Field(default=None, max_length=5000)


class Asset(BaseModel):
    name: str | None = Field(default=None, max_length=300)
    note: str | None = Field(default=None, max_length=1000)


class Fee(BaseModel):
    name: str | None = Field(default=None, max_length=300)
    amount: float | None = None


class Utility(BaseModel):
    mode: str | None = Field(default=None, max_length=40)
    rate: float | None = None


class PrecheckRequest(BaseModel):
    """Same field names as core's /internal/listings/ai-review-queue item, so rules and Jev see the same facts."""
    model_config = ConfigDict(extra="ignore")
    category: str = Field(min_length=1, max_length=40)
    wardId: str | None = Field(default=None, max_length=40)
    imageCount: int = Field(default=0, ge=0, le=100)
    title: str | None = Field(default=None, max_length=300)
    description: str | None = Text
    projectName: str | None = Field(default=None, max_length=300)
    block: str | None = Field(default=None, max_length=300)
    unitCode: str | None = Field(default=None, max_length=100)
    view: str | None = Field(default=None, max_length=300)
    area: float | None = Field(default=None, ge=0, le=100000)
    floor: int | None = None
    totalFloors: int | None = None
    bedrooms: int | None = Field(default=None, ge=0, le=100)
    bathrooms: int | None = Field(default=None, ge=0, le=100)
    livingRooms: int | None = Field(default=None, ge=0, le=100)
    kitchens: int | None = Field(default=None, ge=0, le=100)
    maxOccupants: int | None = Field(default=None, ge=0, le=1000)
    furnishing: str | None = Field(default=None, max_length=40)
    assets: list[Asset] = Field(default_factory=list, max_length=100)
    customAmenities: list[str] = Field(default_factory=list, max_length=100)
    price: float | None = Field(default=None, ge=0)
    priceUnit: str | None = Field(default=None, max_length=40)
    depositMonths: float | None = None
    minLeaseMonths: int | None = None
    electricity: Utility | None = None
    water: Utility | None = None
    customFees: list[Fee] = Field(default_factory=list, max_length=100)
    policyNotes: dict[str, str | None] = Field(default_factory=dict, max_length=20)


@router.post("/precheck", response_model=ApiResponse[dict[str, Any]])
async def precheck_listing(body: PrecheckRequest, user: UserContext = Depends(get_current_user),
                           settings: Settings = Depends(get_settings)) -> ApiResponse[dict[str, Any]]:
    if user.user_id.startswith("guest:"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Vui lòng đăng nhập để dùng tính năng này.")
    item = body.model_dump()
    reasons = hard_rules(item, await asyncio.to_thread(price_estimate, item))
    if reasons:  # free rules first: no Jev quota spent on a listing that already fails
        return ApiResponse(result={"verdict": "MANUAL", "reasons": reasons})
    jev = get_jev(settings)
    verdict = decide(item["category"], await jev.ask(moderation_state(item), QUESTIONS))
    if verdict is None:
        logger.info("listing_precheck_unavailable", jev=jev.status)
        return ApiResponse(result={"verdict": "UNAVAILABLE", "reasons": []})
    logger.info("listing_precheck", verdict=verdict[0], reasons=len(verdict[1]))
    return ApiResponse(result={"verdict": verdict[0], "reasons": verdict[1]})
