import httpx
import pytest

from homespace_ai.core.config import get_settings
from homespace_ai.discovery.eureka import EurekaRegistration


@pytest.mark.asyncio
async def test_registered_follows_heartbeat_and_reregistration(monkeypatch):
    monkeypatch.setattr("homespace_ai.discovery.eureka.resolve_advertised_host", lambda _: "10.0.0.1")
    replies = iter([httpx.ConnectError("down"), httpx.Response(404), httpx.Response(204), httpx.Response(200)])

    def handler(request):
        reply = next(replies)
        if isinstance(reply, Exception):
            raise reply
        return reply

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        reg = EurekaRegistration(get_settings(), client)
        assert await reg.register() is False and reg.registered is False  # Eureka not up yet at startup
        assert await reg.heartbeat() is True and reg.registered is True  # 404 -> re-register (204)
        assert await reg.heartbeat() is True and reg.registered is True
