from __future__ import annotations

import datetime as dt

from fastapi import HTTPException, Request

from app.core.redis_client import get_redis
from app.core.settings import get_settings


def _client_ip(request: Request) -> str:
    # Behind reverse proxies, X-Forwarded-For may exist.
    xff = request.headers.get("x-forwarded-for")
    if xff:
        return xff.split(",")[0].strip()
    if request.client:
        return request.client.host
    return "unknown"


def rate_limit(request: Request) -> None:
    settings = get_settings()
    r = get_redis()

    ip = _client_ip(request)
    bucket = dt.datetime.utcnow().strftime("%Y%m%d%H%M")
    key = f"rl:{ip}:{bucket}"

    current = r.incr(key)
    if current == 1:
        r.expire(key, 60)

    if current > settings.rate_limit_rpm:
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
