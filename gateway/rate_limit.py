from __future__ import annotations

import threading
import time
from abc import ABC, abstractmethod
from collections import deque
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class RateLimitResult:
    allowed: bool
    limit: int
    remaining: int
    retry_after: Optional[float] = None
    strategy: str = ""


class RateLimiter(ABC):
    @abstractmethod
    def check(self, key: str) -> RateLimitResult:
        pass


@dataclass
class TokenBucket:
    capacity: int
    refill_rate: float
    tokens: float = field(init=False)
    last_refill: float = field(default_factory=time.monotonic)
    lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def __post_init__(self) -> None:
        self.tokens = float(self.capacity)

    def consume(self, tokens: int = 1) -> RateLimitResult:
        with self.lock:
            now = time.monotonic()
            elapsed = now - self.last_refill
            self.tokens = min(self.capacity, self.tokens + elapsed * self.refill_rate)
            self.last_refill = now

            if self.tokens >= tokens:
                self.tokens -= tokens
                return RateLimitResult(
                    allowed=True,
                    limit=self.capacity,
                    remaining=int(self.tokens),
                    strategy="token_bucket",
                )

            deficit = tokens - self.tokens
            retry_after = deficit / self.refill_rate if self.refill_rate > 0 else 1.0
            return RateLimitResult(
                allowed=False,
                limit=self.capacity,
                remaining=0,
                retry_after=retry_after,
                strategy="token_bucket",
            )


class TokenBucketLimiter(RateLimiter):
    def __init__(self, capacity: int, refill_rate: float) -> None:
        self.capacity = capacity
        self.refill_rate = refill_rate
        self._buckets: dict[str, TokenBucket] = {}
        self._lock = threading.Lock()

    def _get_bucket(self, key: str) -> TokenBucket:
        with self._lock:
            if key not in self._buckets:
                self._buckets[key] = TokenBucket(self.capacity, self.refill_rate)
            return self._buckets[key]

    def check(self, key: str) -> RateLimitResult:
        return self._get_bucket(key).consume()


@dataclass
class SlidingWindow:
    max_requests: int
    window_seconds: int
    timestamps: deque[float] = field(default_factory=deque)
    lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def check(self) -> RateLimitResult:
        with self.lock:
            now = time.monotonic()
            cutoff = now - self.window_seconds

            while self.timestamps and self.timestamps[0] <= cutoff:
                self.timestamps.popleft()

            if len(self.timestamps) < self.max_requests:
                self.timestamps.append(now)
                return RateLimitResult(
                    allowed=True,
                    limit=self.max_requests,
                    remaining=self.max_requests - len(self.timestamps),
                    strategy="sliding_window",
                )

            retry_after = self.timestamps[0] + self.window_seconds - now
            return RateLimitResult(
                allowed=False,
                limit=self.max_requests,
                remaining=0,
                retry_after=max(retry_after, 0.01),
                strategy="sliding_window",
            )


class SlidingWindowLimiter(RateLimiter):
    def __init__(self, max_requests: int, window_seconds: int) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._windows: dict[str, SlidingWindow] = {}
        self._lock = threading.Lock()

    def _get_window(self, key: str) -> SlidingWindow:
        with self._lock:
            if key not in self._windows:
                self._windows[key] = SlidingWindow(self.max_requests, self.window_seconds)
            return self._windows[key]

    def check(self, key: str) -> RateLimitResult:
        return self._get_window(key).check()
