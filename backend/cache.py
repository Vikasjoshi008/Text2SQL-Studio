import os
import json
import hashlib
import importlib

_redis = None


def get_redis():
    global _redis
    if _redis is None:
        Redis = importlib.import_module("upstash_redis").Redis
        _redis = Redis(
            url=os.getenv("UPSTASH_REDIS_REST_URL"),
            token=os.getenv("UPSTASH_REDIS_REST_TOKEN"),
        )
    return _redis


def make_cache_key(database_context: str, question: str) -> str:
    raw = f"{database_context.strip().lower()}||{question.strip().lower()}"
    digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()
    return f"t2sql:gen:{digest}"


def get_cached_result(database_context: str, question: str):
    try:
        key = make_cache_key(database_context, question)
        raw = get_redis().get(key)
        if raw:
            return json.loads(raw)
    except Exception:
        # Cache failures should never break generation
        return None
    return None


def set_cached_result(database_context: str, question: str, result: dict, ttl_seconds: int = 3600):
    try:
        key = make_cache_key(database_context, question)
        get_redis().set(key, json.dumps(result), ex=ttl_seconds)
    except Exception:
        # Silently ignore cache write failures
        pass