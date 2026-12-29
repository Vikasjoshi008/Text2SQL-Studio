import os
import json
import hashlib
from upstash_redis import Redis

_redis = None


def get_redis():
    global _redis
    if _redis is None:
        url = os.getenv("UPSTASH_REDIS_REST_URL", "").strip()
        token = os.getenv("UPSTASH_REDIS_REST_TOKEN", "").strip()
        print(f"[CACHE] URL={url[:35]}... TOKEN_LEN={len(token)}")
        _redis = Redis(url=url, token=token)
    return _redis


def make_cache_key(database_context: str, question: str) -> str:
    raw = f"{database_context.strip().lower()}||{question.strip().lower()}"
    digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()
    return f"t2sql:gen:{digest}"


def get_cached_result(database_context: str, question: str):
    try:
        key = make_cache_key(database_context, question)
        raw = get_redis().get(key)
        print(f"[CACHE] GET {key[:25]} -> {'HIT' if raw else 'MISS'}")
        if raw:
            return json.loads(raw)
    except Exception as e:
        print(f"[CACHE] GET ERROR: {type(e).__name__}: {e}")
        return None
    return None


def set_cached_result(database_context: str, question: str, result: dict, ttl_seconds: int = 3600):
    try:
        key = make_cache_key(database_context, question)
        get_redis().set(key, json.dumps(result), ex=ttl_seconds)
        print(f"[CACHE] SET {key[:25]} -> OK")
    except Exception as e:
        print(f"[CACHE] SET ERROR: {type(e).__name__}: {e}")