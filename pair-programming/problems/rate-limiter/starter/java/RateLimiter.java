/** API rate limiter. Start with level 1 in SPEC.md; add methods as new levels arrive. */
public class RateLimiter {
    public void setLimit(int timestamp, int limit, int window) {
        throw new UnsupportedOperationException("not implemented");
    }

    public boolean allow(int timestamp, String client) {
        throw new UnsupportedOperationException("not implemented");
    }

    public int used(int timestamp, String client) {
        throw new UnsupportedOperationException("not implemented");
    }
}
