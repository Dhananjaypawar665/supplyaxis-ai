"""Single-operator demo access. Production must be served over HTTPS."""
import base64
import binascii
import os
import secrets
import time
from collections import deque
from urllib.parse import urlsplit

from fastapi import Request
from fastapi.responses import JSONResponse, RedirectResponse

_chat_requests = deque()


def deny(status, detail, headers=None):
    return JSONResponse(status_code=status, content={"detail": detail}, headers={"Cache-Control": "no-store", **(headers or {})})


def authorized(request, username, password):
    scheme, _, value = request.headers.get("authorization", "").partition(" ")
    if scheme.lower() != "basic":
        return False
    try:
        raw = base64.b64decode(value, validate=True)
        user, sep, pwd = raw.partition(b":")
        return bool(sep) and (secrets.compare_digest(user, username.encode()) & secrets.compare_digest(pwd, password.encode()))
    except (ValueError, binascii.Error):
        return False


async def protect(request: Request, call_next):
    if os.getenv("APP_ENV", "development").lower() != "production":
        return await call_next(request)
    if request.url.path == "/api/health" and request.method == "GET":
        return await call_next(request)
    public_demo = os.getenv("SUPPLYAXIS_PUBLIC_DEMO", "false").lower() == "true"
    path = request.url.path

    public_paths = {
        "/",
        "/favicon.ico",
        "/api/cities",
        "/api/dashboard",
        "/api/shipments",
        "/api/plans",
    }

    if public_demo and request.method in ("GET", "HEAD"):
        if path in public_paths or path.startswith(
            ("/assets/", "/api/shipments/", "/api/routes/")
        ):
            response = await call_next(request)
            response.headers["Cache-Control"] = "no-store"
            return response

    username = os.getenv("SUPPLYAXIS_OPERATOR_USER", "reviewer")
    password = os.getenv("SUPPLYAXIS_OPERATOR_PASSWORD", "")
    if len(password) < 16 or not username or ":" in username:
        return deny(503, "Operator access is not configured.")
    if not authorized(request, username, password):
        return deny(401, "Operator login required.", {"WWW-Authenticate": 'Basic realm="SupplyAxis AI", charset="UTF-8"'})
    if path == "/operator" and request.method == "GET":
        return RedirectResponse(
            "/",
            status_code=303,
            headers={"Cache-Control": "no-store"}
        )

    if request.method not in ("GET", "HEAD", "OPTIONS"):
        origin = request.headers.get("origin")
        if request.headers.get("sec-fetch-site") == "cross-site" or (origin and (urlsplit(origin).scheme != "https" or urlsplit(origin).netloc.lower() != request.headers.get("host", "").lower())):
            return deny(403, "Cross-origin actions are not allowed.")
    if request.method == "POST" and request.url.path.rstrip("/") == "/api/copilot/chat":
        now = time.monotonic()
        while _chat_requests and now - _chat_requests[0] >= 3600:
            _chat_requests.popleft()
        if len(_chat_requests) >= 30 or sum(now - t < 60 for t in _chat_requests) >= 5:
            return deny(429, "Copilot request limit reached. Try again later.", {"Retry-After": "60"})
        _chat_requests.append(now)
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    return response
