from unittest.mock import AsyncMock

import pytest

from api_support.middleware import SecurityHeadersMiddleware

pytestmark = pytest.mark.anyio


async def test_non_http_scopes_pass_through():
    app, receive, send = AsyncMock(), AsyncMock(), AsyncMock()
    scope = {"type": "websocket"}
    await SecurityHeadersMiddleware(app)(scope, receive, send)
    app.assert_awaited_once_with(scope, receive, send)


async def test_streaming_bodies_pass_through_without_buffering():
    receive, send = AsyncMock(), AsyncMock()
    chunks = [
        {"type": "http.response.body", "body": b"first", "more_body": True},
        {"type": "http.response.body", "body": b"last", "more_body": False},
    ]

    async def app(scope, receive, send):
        await send({"type": "http.response.start", "status": 200, "headers": []})
        for chunk in chunks:
            await send(chunk)

    await SecurityHeadersMiddleware(app)({"type": "http", "path": "/stream"}, receive, send)
    assert [call.args[0] for call in send.await_args_list[1:]] == chunks
