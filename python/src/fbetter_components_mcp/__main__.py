"""Bridge MCP messages without exposing local files or implementing tools locally."""

import os
import sys
from urllib.parse import urlsplit

import anyio
from mcp.client.streamable_http import streamable_http_client
from mcp.server.stdio import stdio_server

DEFAULT_URL = "https://www.fbetter.tech/mcp"


def endpoint() -> str:
    url = os.getenv("FBETTER_MCP_URL", DEFAULT_URL)
    parsed = urlsplit(url)
    local = parsed.scheme == "http" and parsed.hostname in ("localhost", "127.0.0.1", "::1")
    if not parsed.hostname or parsed.username is not None or not (parsed.scheme == "https" or local):
        raise ValueError("Use HTTPS or a loopback HTTP server")
    return url


async def run() -> None:
    async with stdio_server() as (stdin, stdout):
        async with stdout, streamable_http_client(endpoint()) as (incoming, outgoing, _):
            async with anyio.create_task_group() as tasks:
                async def relay(source, target):
                    async for message in source:
                        if isinstance(message, Exception):
                            raise message
                        await target.send(message)
                    tasks.cancel_scope.cancel()

                tasks.start_soon(relay, stdin, outgoing)
                tasks.start_soon(relay, incoming, stdout)


def main() -> None:
    try:
        anyio.run(run)
    except KeyboardInterrupt:
        pass
    except Exception as error:
        print(f"Fbetter MCP connection failed ({type(error).__name__}). Check the endpoint and network.", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
