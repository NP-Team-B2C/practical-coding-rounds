"""API rate limiter. Start with level 1 in SPEC.md; add methods as new levels arrive."""


class RateLimiter:
    def __init__(self):
        pass

    def set_limit(self, timestamp, limit, window):
        raise NotImplementedError

    def allow(self, timestamp, client):
        raise NotImplementedError

    def used(self, timestamp, client):
        raise NotImplementedError
