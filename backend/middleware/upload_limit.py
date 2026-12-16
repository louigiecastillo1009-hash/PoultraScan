"""Refuse an oversized scan upload BEFORE the multipart body is parsed.

Starlette parses a multipart body (spooling it to temporary storage) before the route's own size check runs, so without this a
client could make the server accept and store an arbitrarily large request first. Two bounds, applied only to the photo-upload
endpoints:

  * a declared Content-Length above the limit is answered with 413 immediately, reading nothing;
  * a request with no credentials at all is answered 401 immediately (the route re-validates real tokens);
  * a body that arrives without a (truthful) Content-Length is counted as it streams and cut off at the limit.

The limit is the photo limit (utils MAX_BYTES, 10 MB, unchanged) plus headroom for multipart framing and the small form fields.
The photo limit itself is still enforced by the route/service (a 10 MB photo + 1 MB headroom passes this layer and is judged there).
"""
from __future__ import annotations

import json

from services.scan_validation_service import MAX_BYTES

HEADROOM_BYTES = 1024 * 1024
LIMITED_PATHS = ("/api/scan/validate", "/api/detection/count", "/api/ai/predict")
MESSAGE = "That photo is too large. Please use a smaller photo."


class _TooLarge(Exception):
    pass


class UploadSizeLimit:
    def __init__(self, app, limit: int = MAX_BYTES + HEADROOM_BYTES, paths: tuple[str, ...] = LIMITED_PATHS):
        self.app, self.limit, self.paths = app, limit, paths

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope.get("method") != "POST" or scope.get("path") not in self.paths:
            return await self.app(scope, receive, send)
        headers = dict(scope.get("headers") or [])
        if not self._has_credentials(headers):
            return await self._reject(send, 401, "Not authenticated")      # never parse (spool) a body for an anonymous caller
        declared = headers.get(b"content-length")
        try:
            if declared is not None and int(declared) > self.limit:
                return await self._reject(send)
        except ValueError:
            return await self._reject(send, 400)            # an unparseable length is a malformed request
        seen = 0
        started = False

        async def counting_receive():
            nonlocal seen
            message = await receive()
            if message["type"] == "http.request":
                seen += len(message.get("body", b""))
                if seen > self.limit:
                    raise _TooLarge()
            return message

        async def tracking_send(message):
            nonlocal started
            started = True
            await send(message)

        try:
            await self.app(scope, counting_receive, tracking_send)
        except _TooLarge:
            if not started:
                await self._reject(send)

    @staticmethod
    def _has_credentials(headers: dict) -> bool:
        """Presence only (the route still validates the token): the same two places get_current_user_id reads."""
        if headers.get(b"authorization", b"").lower().startswith(b"bearer "):
            return True
        return b"access_token=" in headers.get(b"cookie", b"")

    @staticmethod
    async def _reject(send, status: int = 413, message: str = MESSAGE):
        body = json.dumps({"detail": message}).encode()
        await send({"type": "http.response.start", "status": status,
                    "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode())]})
        await send({"type": "http.response.body", "body": body})
