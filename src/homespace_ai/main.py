import asyncio
from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

import httpx
import structlog
from fastapi import FastAPI, HTTPException

from homespace_ai.api.v1.rental_request_review import get_jev
from homespace_ai.api.v1.router import router as api_router
from homespace_ai.application.listing_moderation_worker import ListingModerationWorker
from homespace_ai.clients.gateway import GatewayApiClient
from homespace_ai.core.config import get_settings
from homespace_ai.core.database import engine
from homespace_ai.core.schema_health import ensure_schema_ready, SchemaNotReadyError
from homespace_ai.core.logging import configure_logging
from homespace_ai.discovery.eureka import EurekaRegistration
from homespace_ai.knowledge.ingestion.seeder import seed_knowledge
from homespace_ai.knowledge.ingestion.worker import IngestionWorker
from homespace_ai.repositories.conversation_repo import get_conversation_repository

settings = get_settings()
configure_logging(settings.log_level)
logger = structlog.get_logger(__name__)


def preload_embedding_model() -> None:
    """Load weights and run one encode before Eureka exposes this instance."""
    from homespace_ai.api.v1.admin_knowledge import get_embedder

    get_embedder(settings).embed_query("HomeSpace")


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    application.state.eureka_registered = False
    await ensure_schema_ready(engine)
    try:
        await asyncio.to_thread(preload_embedding_model)
    except Exception:
        logger.exception("embedding_model_preload_failed")
        raise
    conversation_repository = get_conversation_repository()
    await conversation_repository.ensure_indexes()
    await conversation_repository.ping()
    async with httpx.AsyncClient(timeout=5.0) as eureka_http:
        registration = EurekaRegistration(settings, eureka_http)
        application.state.eureka = registration
        application.state.eureka_registered = await registration.register()
        heartbeat_task = asyncio.create_task(registration.heartbeat_loop())
        application.state.gateway_client = GatewayApiClient(
            str(settings.gateway_base_url), settings.gateway_request_timeout_seconds
        )
        jev_status = await get_jev(settings).check_key()
        # Ingestion runs here, not in its own container, so one copy of the e5 model serves both.
        from homespace_ai.api.v1.admin_knowledge import get_embedder

        ingestion = IngestionWorker(embedder=get_embedder(settings))
        ingestion_task = asyncio.create_task(ingestion.run())
        seed_task = asyncio.create_task(seed_knowledge())  # background: one bundled file at a time
        moderation_task = None
        if settings.listing_ai_review_mode != "off":
            application.state.listing_moderation = ListingModerationWorker(settings, get_jev(settings), eureka_http)
            moderation_task = asyncio.create_task(application.state.listing_moderation.run())
        logger.info(
            "service_started",
            service=settings.app_name,
            environment=settings.app_env,
            port=settings.port,
            eureka_host=registration.host,
            eureka_registered=application.state.eureka_registered,
            jev=jev_status,
        )
        try:
            yield
        finally:
            ingestion.stop()
            for task in (heartbeat_task, seed_task, ingestion_task, moderation_task):
                if task is None:
                    continue
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass
            await application.state.gateway_client.aclose()
            await conversation_repository.close()
            get_conversation_repository.cache_clear()
            await registration.deregister()
            logger.info("service_stopped", service=settings.app_name)


from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi import Request

app = FastAPI(
    title="HomeSpace AI Service",
    version="0.1.0",
    description="AI capabilities for HomeSpace, integrated with Gateway and Eureka.",
    lifespan=lifespan,
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    # Validation errors may contain a signed guest transcript, prompts or tokens.
    # Never log request bodies or return Pydantic's echoed input/context values.
    errors = [{key: value for key, value in error.items() if key in {"type", "loc", "msg"}}
              for error in exc.errors()]
    logger.error(
        "request_validation_error",
        path=request.url.path,
        errors=errors,
    )
    return JSONResponse(status_code=422, content={"detail": errors})


app.include_router(api_router)


@app.get("/health/live", tags=["Health"])
async def liveness() -> dict[str, str]:
    return {"status": "UP"}


@app.get("/health", tags=["Health"])
@app.get("/health/ready", tags=["Health"])
async def readiness() -> dict[str, str]:
    configured_secret = settings.gateway_internal_secret.strip()
    if settings.app_env != "local" and (not configured_secret or configured_secret == "hs-internal-gateway-secret-dev-2026" or len(configured_secret) < 32):
        raise HTTPException(status_code=503, detail="Gateway trust is not securely configured.")
    try:
        async with asyncio.timeout(3):
            await ensure_schema_ready(engine)
    except SchemaNotReadyError as error:
        raise HTTPException(status_code=503, detail=str(error)) from None
    except Exception:
        raise HTTPException(status_code=503, detail="AI database is unavailable.") from None
    try:
        await asyncio.wait_for(get_conversation_repository().ping(), timeout=3)
    except Exception:
        raise HTTPException(status_code=503, detail="AI conversation storage is unavailable.") from None
    return {
        "status": "READY",
        "service": settings.app_name,
        "eureka": "UP" if getattr(getattr(app.state, "eureka", None), "registered", False) else "DEGRADED",
        "jev": get_jev(settings).status,  # informational: Jev off never fails readiness
        "listingAiReview": getattr(getattr(app.state, "listing_moderation", None), "status", "off"),  # informational
    }
