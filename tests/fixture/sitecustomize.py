"""Loaded by the offline Python test process only."""
import os
import httpx

send = httpx.AsyncClient.send


async def fixture_send(self, request, **kwargs):
    if str(request.url) != "https://www.fbetter.tech/mcp":
        raise AssertionError("Unexpected MCP endpoint")
    request.url = httpx.URL(os.environ["TEST_FIXTURE"])
    request.headers["host"] = request.url.netloc.decode()
    return await send(self, request, **kwargs)


httpx.AsyncClient.send = fixture_send
