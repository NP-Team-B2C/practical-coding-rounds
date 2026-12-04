import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** API rate limiter: reference solution for levels 1-4. */
public class RateLimiter {
    private int limit = 5;
    private int window = 60;
    private boolean sliding = false;
    private final Map<String, Deque<Integer>> hits = new HashMap<>();           // client -> times
    private final Map<String, int[]> routes = new HashMap<>();                  // route -> {limit, window}
    private final Map<String, Map<String, Deque<Integer>>> routeHits = new HashMap<>(); // route -> client -> times
    private final Map<String, Integer> rejections = new HashMap<>();
    private final Map<String, Integer> bannedUntil = new HashMap<>();

    /** Allowed requests that still count at {@code now}. Older ones never count again, so drop them. */
    private int count(Deque<Integer> times, int now, int window) {
        if (sliding) {
            while (!times.isEmpty() && times.peekFirst() <= now - window) times.pollFirst();
        } else {
            int start = now / window * window;
            while (!times.isEmpty() && times.peekFirst() < start) times.pollFirst();
        }
        return times.size();
    }

    private Deque<Integer> hitsOf(String client) {
        return hits.computeIfAbsent(client, c -> new ArrayDeque<>());
    }

    private Deque<Integer> routeHitsOf(String client, String route) {
        return routeHits.computeIfAbsent(route, r -> new HashMap<>())
                .computeIfAbsent(client, c -> new ArrayDeque<>());
    }

    private boolean reject(String client) {
        rejections.merge(client, 1, Integer::sum);
        return false;
    }

    private boolean banned(int timestamp, String client) {
        return timestamp < bannedUntil.getOrDefault(client, timestamp);
    }

    // ---------------------------------------------------------------- level 1
    public void setLimit(int timestamp, int limit, int window) {
        this.limit = limit;
        this.window = window;
        hits.clear();
    }

    public boolean allow(int timestamp, String client) {
        if (banned(timestamp, client)) return reject(client);
        Deque<Integer> times = hitsOf(client);
        if (count(times, timestamp, window) >= limit) return reject(client);
        times.addLast(timestamp);
        return true;
    }

    public int used(int timestamp, String client) {
        return count(hitsOf(client), timestamp, window);
    }

    // ---------------------------------------------------------------- level 2
    public void addRoute(int timestamp, String route, int limit, int window) {
        routes.put(route, new int[] {limit, window});
        routeHits.remove(route);
    }

    public boolean allowRoute(int timestamp, String client, String route) {
        if (banned(timestamp, client)) return reject(client);
        Deque<Integer> times = hitsOf(client);
        boolean overallOk = count(times, timestamp, window) < limit;
        int[] rule = routes.get(route);
        Deque<Integer> routeTimes = rule == null ? null : routeHitsOf(client, route);
        boolean routeOk = rule == null || count(routeTimes, timestamp, rule[1]) < rule[0];
        if (!overallOk || !routeOk) return reject(client);
        times.addLast(timestamp);
        if (routeTimes != null) routeTimes.addLast(timestamp);
        return true;
    }

    public Integer usedRoute(int timestamp, String client, String route) {
        int[] rule = routes.get(route);
        if (rule == null) return null;
        return count(routeHitsOf(client, route), timestamp, rule[1]);
    }

    // ---------------------------------------------------------------- level 3
    public void setMode(int timestamp, String mode) {
        if (!mode.equals("fixed") && !mode.equals("sliding")) {
            throw new IllegalArgumentException("unknown mode " + mode);
        }
        sliding = mode.equals("sliding");
        hits.clear();
        routeHits.clear();
    }

    // ---------------------------------------------------------------- level 4
    public int rejected(int timestamp, String client) {
        return rejections.getOrDefault(client, 0);
    }

    public String topRejected(int timestamp, int n) {
        List<Map.Entry<String, Integer>> ranked = new ArrayList<>(rejections.entrySet());
        ranked.removeIf(e -> e.getValue() == 0);
        ranked.sort((a, b) -> !a.getValue().equals(b.getValue())
                ? b.getValue() - a.getValue()
                : a.getKey().compareTo(b.getKey()));
        List<String> items = new ArrayList<>();
        for (Map.Entry<String, Integer> e : ranked.subList(0, Math.min(n, ranked.size()))) {
            items.add(e.getKey() + "(" + e.getValue() + ")");
        }
        return String.join(", ", items);
    }

    public void ban(int timestamp, String client, int duration) {
        bannedUntil.put(client, timestamp + duration);
    }
}
