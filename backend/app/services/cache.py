from __future__ import annotations

import hashlib
import json

from app.core.settings import get_settings
from app.core.redis_client import get_redis


def compute_profile_hash(target_role: str, input_type: str, payload: dict) -> str:
    canonical = json.dumps({"target_role": target_role, "input_type": input_type, "payload": payload}, sort_keys=True)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def cache_get(key: str) -> dict | None:
    r = get_redis()
    raw = r.get(key)
    if not raw:
        return None
    try:
        return json.loads(raw)
    except Exception:
        return None


def cache_set(key: str, value: dict) -> None:
    settings = get_settings()
    r = get_redis()
    r.setex(key, settings.cache_ttl_seconds, json.dumps(value))
