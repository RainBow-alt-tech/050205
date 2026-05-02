from typing import Optional, Dict, Any
from fastapi import Request, Depends
from datetime import datetime, timedelta
from app.core.redis import get_redis_client
from app.core.exceptions import RateLimitError
from app.core.security import get_current_active_user
from app.models.user import User
import logging

logger = logging.getLogger(__name__)


class RateLimiter:
    def __init__(
        self,
        max_requests: int = 100,
        window_seconds: int = 60,
        prefix: str = "rate_limit"
    ):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.prefix = prefix

    async def check(self, key: str) -> bool:
        redis = await get_redis_client()
        if not redis:
            return True
        
        full_key = f"{self.prefix}:{key}"
        current = datetime.now()
        window_start = current - timedelta(seconds=self.window_seconds)
        
        try:
            pipe = redis.pipeline()
            pipe.zremrangebyscore(full_key, 0, window_start.timestamp())
            pipe.zadd(full_key, {current.timestamp(): current.timestamp()})
            pipe.zcard(full_key)
            pipe.expire(full_key, self.window_seconds)
            
            results = await pipe.execute()
            count = results[2]
            
            return count <= self.max_requests
        except Exception as e:
            logger.warning(f"Rate limiter error: {e}")
            return True

    async def get_remaining(self, key: str) -> int:
        redis = await get_redis_client()
        if not redis:
            return self.max_requests
        
        full_key = f"{self.prefix}:{key}"
        current = datetime.now()
        window_start = current - timedelta(seconds=self.window_seconds)
        
        try:
            await redis.zremrangebyscore(full_key, 0, window_start.timestamp())
            count = await redis.zcard(full_key)
            return max(0, self.max_requests - count)
        except Exception as e:
            logger.warning(f"Rate limiter error: {e}")
            return self.max_requests


class RateLimitMiddleware:
    def __init__(self, max_requests: int = 100, window_seconds: int = 60):
        self.limiter = RateLimiter(max_requests, window_seconds)

    async def __call__(self, request: Request):
        client_ip = request.client.host if request.client else "unknown"
        key = f"ip:{client_ip}"
        
        allowed = await self.limiter.check(key)
        if not allowed:
            raise RateLimitError(
                message=f"请求过于频繁，限制为 {self.limiter.max_requests} 次/{self.limiter.window_seconds}秒",
                details={
                    "max_requests": self.limiter.max_requests,
                    "window_seconds": self.limiter.window_seconds
                }
            )


class UserRateLimiter:
    def __init__(self, max_requests: int = 200, window_seconds: int = 60):
        self.limiter = RateLimiter(max_requests, window_seconds)

    async def __call__(self, user: User = Depends(get_current_active_user)):
        key = f"user:{user.id}"
        
        allowed = await self.limiter.check(key)
        if not allowed:
            raise RateLimitError(
                message=f"请求过于频繁，限制为 {self.limiter.max_requests} 次/{self.limiter.window_seconds}秒",
                details={
                    "max_requests": self.limiter.max_requests,
                    "window_seconds": self.limiter.window_seconds
                }
            )


def create_rate_limiter(
    max_requests: int = 100,
    window_seconds: int = 60,
    by_user: bool = False
):
    if by_user:
        return UserRateLimiter(max_requests, window_seconds)
    return RateLimitMiddleware(max_requests, window_seconds)


follow_limiter = create_rate_limiter(max_requests=10, window_seconds=60, by_user=True)
strategy_create_limiter = create_rate_limiter(max_requests=5, window_seconds=60, by_user=True)
comment_limiter = create_rate_limiter(max_requests=20, window_seconds=60, by_user=True)
