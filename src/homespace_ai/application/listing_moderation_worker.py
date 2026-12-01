"""Background loop: fetch listings waiting for AI review from core, decide, post the verdict back.

Jev off, failing or over quota posts nothing: the listing stays in the admin's manual queue and is retried next tick.
Logs carry listingId, verdict, counts and latency only, never listing text or secrets.
"""

import asyncio
import time
from collections.abc import Callable
from typing import Any
from urllib.parse import quote, urlparse

import httpx
import structlog

from homespace_ai.application.listing_moderation import (CATEGORIES, QUESTIONS, decide, hard_rules, moderation_state,
                                                         rules_verdict)
from homespace_ai.clients.jev import JevClient
from homespace_ai.core.config import Settings
from homespace_ai.discovery.eureka import resolve_app_url
from homespace_ai.pricing.area_reference import AreaReferenceUnavailable, OutsideTrainingData, area_estimate
from homespace_ai.pricing.estimator import PriceModelUnavailable

logger = structlog.get_logger(__name__)
CORE_APP_NAME = "HS-CORE-API"  # spring.application.name=hs-core-api, upper-cased by Eureka
QUEUE_LIMIT = 10
MONTHLY_UNITS = {None, "MONTH", "ROOM_MONTH"}  # the price model estimates a whole monthly rent
FURNISHING = {"UNFURNISHED", "BASIC", "PARTIALLY_FURNISHED", "FULLY_FURNISHED", "LUXURY"}


def price_estimate(item: dict[str, Any]) -> dict[str, Any] | None:
    """The area price model's range for this listing, or None (outside coverage, model missing, unusable data)."""
    area, category = item.get("area"), item.get("category")
    if (item.get("priceUnit") not in MONTHLY_UNITS or category not in CATEGORIES or not item.get("wardId")
            or not isinstance(area, int | float) or isinstance(area, bool) or area <= 0):
        return None
    counts = [value if isinstance(value, int) and not isinstance(value, bool) else None
              for value in (item.get("bedrooms"), item.get("bathrooms"))]
    furnishing = item.get("furnishing") if item.get("furnishing") in FURNISHING else None
    try:
        return area_estimate(str(item["wardId"]), category, float(area), counts[0], counts[1], furnishing)
    except (OutsideTrainingData, AreaReferenceUnavailable, PriceModelUnavailable, KeyError, TypeError, ValueError):
        return None


class ListingModerationWorker:
    def __init__(self, settings: Settings, jev: JevClient, client: httpx.AsyncClient,
                 estimate: Callable[[dict[str, Any]], dict[str, Any] | None] = price_estimate) -> None:
        self.settings = settings
        self.jev = jev
        self.client = client
        self.estimate = estimate
        self.last_tick = "starting"

    @property
    def status(self) -> str:
        return f"{self.settings.listing_ai_review_mode}:{self.last_tick}"

    async def run(self) -> None:
        while True:
            try:
                await self.tick()
            except Exception as error:  # the loop must survive anything; next tick retries
                self.last_tick = "error"
                logger.warning("listing_moderation_tick_failed", error=type(error).__name__)
            await asyncio.sleep(self.settings.listing_ai_review_interval_seconds)

    async def tick(self) -> None:
        headers = {"X-Internal-Secret": self.settings.gateway_internal_secret}
        try:
            base = await resolve_app_url(self.client, self.settings, CORE_APP_NAME)
            if base is None:
                self.last_tick = "core_not_found"
                logger.warning("listing_moderation_core_not_found")
                return
            try:
                response = await self._queue(base, headers)
            except (httpx.ConnectError, httpx.ConnectTimeout):
                # Core registers a container IP that may sit on a Docker network this container is not on;
                # its compose service name resolves on the shared hs-network instead.
                base = f"http://{CORE_APP_NAME.lower()}:{urlparse(base).port}"
                response = await self._queue(base, headers)
            response.raise_for_status()
            items = response.json().get("result") or []
        except (httpx.HTTPError, ValueError, AttributeError) as error:
            # HTTP code (404 = old core, 401 = secret mismatch) or error type, so /health shows the cause
            detail = error.response.status_code if isinstance(error, httpx.HTTPStatusError) else type(error).__name__
            self.last_tick = f"core_unreachable:{detail}"
            logger.warning("listing_moderation_queue_failed", error=type(error).__name__)
            return
        for item in items if isinstance(items, list) else []:
            try:
                await self._process(base, headers, item)
            except Exception as error:  # one bad listing must not stop the batch
                logger.warning("listing_moderation_item_failed", listingId=_listing_id(item), error=type(error).__name__)
        self.last_tick = "ok"

    async def _queue(self, base: str, headers: dict[str, str]) -> httpx.Response:
        return await self.client.get(f"{base}/internal/listings/ai-review-queue", params={"limit": QUEUE_LIMIT},
                                     headers=headers)

    async def _process(self, base: str, headers: dict[str, str], item: dict[str, Any]) -> None:
        started = time.monotonic()
        listing_id = _listing_id(item)
        if not listing_id or not item.get("reviewKey"):
            logger.warning("listing_moderation_item_invalid", listingId=listing_id)
            return
        reasons = hard_rules(item, await asyncio.to_thread(self.estimate, item))
        if reasons:  # a failed hard rule saves the Jev quota
            verdict, model = rules_verdict(reasons), "rules"
        else:
            verdict = decide(item.get("category"), await self.jev.ask(moderation_state(item), QUESTIONS))
            model = self.settings.jev_model
            if verdict is None:
                logger.info("listing_moderation_skipped", listingId=listing_id, jev=self.jev.status)
                return
        body = {"reviewKey": item["reviewKey"], "verdict": verdict[0],
                "autoApply": self.settings.listing_ai_review_mode == "auto",
                "reasons": [reason[:300] for reason in verdict[1][:10]], "model": model}
        response = await self.client.post(f"{base}/internal/listings/{quote(listing_id, safe='')}/ai-review", json=body, headers=headers)
        latency = round((time.monotonic() - started) * 1000)
        if response.status_code == 409:
            logger.info("listing_moderation_stale", listingId=listing_id, latency_ms=latency)
            return
        response.raise_for_status()
        result = response.json().get("result") or {}
        logger.info("listing_moderation_posted", listingId=listing_id, verdict=verdict[0], reasons=len(verdict[1]),
                    applied=result.get("applied"), latency_ms=latency)


def _listing_id(item: Any) -> str | None:
    value = item.get("listingId") if isinstance(item, dict) else None
    return str(value) if value else None
