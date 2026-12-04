import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.regex.Pattern;

/** Key-value store: reference solution for levels 1-4. */
public class KvStore {
    private static final Pattern INTEGER = Pattern.compile("-?[0-9]+");

    /** Immutable, so a shallow copy of the map is a full snapshot. */
    private static final class Entry {
        final String value;
        final Integer expiresAt; // null: never expires

        Entry(String value, Integer expiresAt) {
            this.value = value;
            this.expiresAt = expiresAt;
        }
    }

    private Map<String, Entry> data = new HashMap<>();
    private final Deque<Map<String, Entry>> snapshots = new ArrayDeque<>();

    private Entry live(int timestamp, String key) {
        Entry entry = data.get(key);
        if (entry == null) return null;
        if (entry.expiresAt != null && timestamp >= entry.expiresAt) return null;
        return entry;
    }

    // ---------------------------------------------------------------- level 1
    public void set(int timestamp, String key, String value) {
        data.put(key, new Entry(value, null));
    }

    public String get(int timestamp, String key) {
        Entry entry = live(timestamp, key);
        return entry == null ? null : entry.value;
    }

    public boolean delete(int timestamp, String key) {
        if (live(timestamp, key) == null) return false;
        data.remove(key);
        return true;
    }

    public int count(int timestamp) {
        int n = 0;
        for (String key : data.keySet()) {
            if (live(timestamp, key) != null) n++;
        }
        return n;
    }

    // ---------------------------------------------------------------- level 2
    public String scan(int timestamp, String prefix) {
        List<String> items = new ArrayList<>();
        for (Map.Entry<String, Entry> e : new TreeMap<>(data).entrySet()) {
            if (e.getKey().startsWith(prefix) && live(timestamp, e.getKey()) != null) {
                items.add(e.getKey() + "=" + e.getValue().value);
            }
        }
        return String.join(", ", items);
    }

    public Long incr(int timestamp, String key, long amount) {
        Entry entry = live(timestamp, key);
        if (entry == null) entry = new Entry("0", null);
        if (!INTEGER.matcher(entry.value).matches()) return null;
        long next = Long.parseLong(entry.value) + amount;
        data.put(key, new Entry(Long.toString(next), entry.expiresAt));
        return next;
    }

    // ---------------------------------------------------------------- level 3
    public void setWithTtl(int timestamp, String key, String value, int ttl) {
        data.put(key, new Entry(value, timestamp + ttl));
    }

    public Integer ttl(int timestamp, String key) {
        Entry entry = live(timestamp, key);
        if (entry == null) return null;
        return entry.expiresAt == null ? -1 : entry.expiresAt - timestamp;
    }

    // ---------------------------------------------------------------- level 4
    public void begin(int timestamp) {
        snapshots.push(new HashMap<>(data));
    }

    public boolean rollback(int timestamp) {
        if (snapshots.isEmpty()) return false;
        data = snapshots.pop();
        return true;
    }

    public boolean commit(int timestamp) {
        if (snapshots.isEmpty()) return false;
        snapshots.pop();
        return true;
    }
}
