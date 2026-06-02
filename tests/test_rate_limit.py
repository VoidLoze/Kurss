import time

import pytest

from gateway.rate_limit import SlidingWindowLimiter, TokenBucket, TokenBucketLimiter


class TestTokenBucket:
    def test_allows_requests_within_capacity(self):
        bucket = TokenBucket(capacity=5, refill_rate=1.0)
        for _ in range(5):
            result = bucket.consume()
            assert result.allowed is True

    def test_rejects_when_empty(self):
        bucket = TokenBucket(capacity=2, refill_rate=0.1)
        bucket.consume()
        bucket.consume()
        result = bucket.consume()
        assert result.allowed is False
        assert result.retry_after is not None

    def test_refills_over_time(self):
        bucket = TokenBucket(capacity=1, refill_rate=10.0)
        bucket.consume()
        time.sleep(0.2)
        result = bucket.consume()
        assert result.allowed is True


class TestTokenBucketLimiter:
    def test_isolated_per_key(self):
        limiter = TokenBucketLimiter(capacity=1, refill_rate=0.1)
        assert limiter.check("client-a").allowed is True
        assert limiter.check("client-a").allowed is False
        assert limiter.check("client-b").allowed is True


class TestSlidingWindowLimiter:
    def test_limits_requests_in_window(self):
        limiter = SlidingWindowLimiter(max_requests=3, window_seconds=1)
        assert limiter.check("ip-1").allowed is True
        assert limiter.check("ip-1").allowed is True
        assert limiter.check("ip-1").allowed is True
        assert limiter.check("ip-1").allowed is False

    def test_resets_after_window(self):
        limiter = SlidingWindowLimiter(max_requests=1, window_seconds=1)
        assert limiter.check("ip-2").allowed is True
        assert limiter.check("ip-2").allowed is False
        time.sleep(1.1)
        assert limiter.check("ip-2").allowed is True
