"""API rate limiter: reference solution for levels 1-4."""
from collections import Counter, defaultdict, deque


class RateLimiter:
    def __init__(self):
        self.limit, self.window = 5, 60
        self.mode = "fixed"
        self.hits = defaultdict(deque)        # client -> times of allowed requests
        self.routes = {}                      # route -> (limit, window)
        self.route_hits = defaultdict(deque)  # (client, route) -> times of allowed requests
        self.rejections = Counter()
        self.banned_until = {}

    # ---------------------------------------------------------------- helpers
    def _count(self, times, now, window):
        """Allowed requests that still count at `now`. Older ones never count again, so drop them."""
        if self.mode == "fixed":
            start = now // window * window
            while times and times[0] < start:
                times.popleft()
        else:
            while times and times[0] <= now - window:
                times.popleft()
        return len(times)

    def _reject(self, client):
        self.rejections[client] += 1
        return False

    def _banned(self, timestamp, client):
        return timestamp < self.banned_until.get(client, timestamp)

    # ---------------------------------------------------------------- level 1
    def set_limit(self, timestamp, limit, window):
        self.limit, self.window = limit, window
        self.hits.clear()

    def allow(self, timestamp, client):
        if self._banned(timestamp, client):
            return self._reject(client)
        if self._count(self.hits[client], timestamp, self.window) >= self.limit:
            return self._reject(client)
        self.hits[client].append(timestamp)
        return True

    def used(self, timestamp, client):
        return self._count(self.hits[client], timestamp, self.window)

    # ---------------------------------------------------------------- level 2
    def add_route(self, timestamp, route, limit, window):
        self.routes[route] = (limit, window)
        for key in [k for k in self.route_hits if k[1] == route]:
            del self.route_hits[key]

    def allow_route(self, timestamp, client, route):
        if self._banned(timestamp, client):
            return self._reject(client)
        overall_ok = self._count(self.hits[client], timestamp, self.window) < self.limit
        rule = self.routes.get(route)
        route_ok = rule is None or self._count(self.route_hits[client, route], timestamp, rule[1]) < rule[0]
        if not (overall_ok and route_ok):
            return self._reject(client)
        self.hits[client].append(timestamp)
        if rule is not None:
            self.route_hits[client, route].append(timestamp)
        return True

    def used_route(self, timestamp, client, route):
        rule = self.routes.get(route)
        if rule is None:
            return None
        return self._count(self.route_hits[client, route], timestamp, rule[1])

    # ---------------------------------------------------------------- level 3
    def set_mode(self, timestamp, mode):
        if mode not in ("fixed", "sliding"):
            raise ValueError(f"unknown mode {mode!r}")
        self.mode = mode
        self.hits.clear()
        self.route_hits.clear()

    # ---------------------------------------------------------------- level 4
    def rejected(self, timestamp, client):
        return self.rejections[client]

    def top_rejected(self, timestamp, n):
        ranked = sorted(((c, k) for c, k in self.rejections.items() if k > 0),
                        key=lambda item: (-item[1], item[0]))
        return ", ".join(f"{c}({k})" for c, k in ranked[:n])

    def ban(self, timestamp, client, duration):
        self.banned_until[client] = timestamp + duration
