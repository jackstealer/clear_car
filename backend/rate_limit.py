"""Per-client rate limit for the endpoints that cost money or disk."""
import time
from collections import defaultdict, deque
from fastapi import HTTPException, Request
from config import settings

_hits: dict = defaultdict(deque)


# shortcut: counts are per process, move to Redis when running several API workers
def rate_limit(request: Request) -> None:
    """Allow RATE_LIMIT_PER_MINUTE calls per client IP, then answer 429."""
    now = time.monotonic()
    if len(_hits) > 10_000:
        _hits.clear()
    hits = _hits[request.client.host if request.client else "unknown"]
    while hits and now - hits[0] > 60:
        hits.popleft()
    if len(hits) >= settings.RATE_LIMIT_PER_MINUTE:
        raise HTTPException(status_code=429, detail="Too many requests. Try again in a minute.")
    hits.append(now)
