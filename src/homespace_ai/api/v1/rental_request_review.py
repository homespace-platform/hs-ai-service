"""Landlord quick review: which of 2..n competing PENDING requests is best for the landlord.

The formula ranking (fixed weights) always works; Jev re-ranks by landlord benefit when it is enabled and answers.
"""

from typing import Any

import structlog
from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field

from homespace_ai.application import rental_review
from homespace_ai.clients.gateway import GatewayApiClient
from homespace_ai.clients.jev import JevClient
from homespace_ai.core.api_response import ApiResponse
from homespace_ai.core.config import Settings, get_settings
from homespace_ai.core.security import UserContext, get_current_user
from homespace_ai.tools.rental_requests import RentalRequestToolError, RentalRequestTools

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/agent/rental-requests", tags=["Rental Request Review"])
_jev: JevClient | None = None


class ReviewRequest(BaseModel):
    listingId: str = Field(min_length=36, max_length=36)


def get_jev(settings: Settings) -> JevClient:
    # One client per process so the daily cap, the cache and a payment-stop survive between requests.
    global _jev
    if _jev is None:
        _jev = JevClient(settings)
    return _jev


def _gateway(request: Request, settings: Settings) -> tuple[GatewayApiClient, bool]:
    gateway = getattr(request.app.state, "gateway_client", None)
    if gateway is not None:
        return gateway, False
    return GatewayApiClient(str(settings.gateway_base_url), settings.gateway_request_timeout_seconds), True


@router.post("/review", response_model=ApiResponse[dict[str, Any]])
async def review_rental_requests(body: ReviewRequest, request: Request, user: UserContext = Depends(get_current_user),
                                 settings: Settings = Depends(get_settings)) -> ApiResponse[dict[str, Any]]:
    if user.user_id.startswith("guest:"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Vui lòng đăng nhập để dùng tính năng này.")
    gateway, temporary = _gateway(request, settings)
    try:
        items = await RentalRequestTools(gateway, request).pending_for_listing(body.listingId)
    except RentalRequestToolError as error:
        logger.warning("rental_review_read_failed", status_code=error.status_code)
        if error.status_code in {400, 401, 403}:
            raise HTTPException(status_code=error.status_code, detail="Bạn không có quyền xem yêu cầu thuê của phòng này.") from error
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY,
                            detail="Chưa đọc được danh sách yêu cầu thuê lúc này. Vui lòng thử lại.") from error
    finally:
        if temporary:
            await gateway.aclose()
    if not items:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Không tìm thấy yêu cầu thuê đang chờ duyệt của phòng này.")
    if len(items) < 2:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                            detail="Phòng này hiện chỉ có 1 yêu cầu đang chờ duyệt nên chưa cần so sánh.")
    items = items[:rental_review.MAX_REQUESTS]
    result = rental_review.review({"listingId": body.listingId, "listingTitle": items[0].get("listingTitle")}, items)
    ai = await get_jev(settings).rate_requests(items)
    return ApiResponse(result=rental_review.apply_ai(result, ai))
