import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.regex.Pattern;

/**
 * Expense splitter: reference solution for levels 1-4.
 *
 * <p>Every expense and payment is kept as an event with the change it makes to each balance.
 * Balances are always worked out from the events, which makes undo and balanceAt simple.
 */
public class ExpenseSplitter {
    private static final Pattern WEIGHT = Pattern.compile("[0-9]+");

    private static final class Event {
        final int time;
        final Map<String, Long> deltas;
        boolean undone;

        Event(int time, Map<String, Long> deltas) {
            this.time = time;
            this.deltas = deltas;
        }
    }

    private final Set<String> people = new HashSet<>();
    private final List<Event> events = new ArrayList<>();
    private final Map<String, Event> expenses = new HashMap<>();
    private int nextId = 1;

    /** Shares in cents: rounded down by weight, leftover cents in alphabetical order. */
    private static Map<String, Long> split(long amount, Map<String, Long> weights) {
        long total = 0;
        for (long w : weights.values()) total += w;
        Map<String, Long> shares = new TreeMap<>(); // sorted by name
        long assigned = 0;
        for (Map.Entry<String, Long> e : weights.entrySet()) {
            long share = amount * e.getValue() / total;
            shares.put(e.getKey(), share);
            assigned += share;
        }
        long leftover = amount - assigned;
        for (String name : shares.keySet()) {
            if (leftover-- <= 0) break;
            shares.put(name, shares.get(name) + 1);
        }
        return shares;
    }

    private String recordExpense(int timestamp, String payer, long amount, Map<String, Long> weights) {
        if (!people.contains(payer) || amount <= 0 || weights.isEmpty()) return null;
        for (String name : weights.keySet()) {
            if (!people.contains(name)) return null;
        }
        Map<String, Long> deltas = new HashMap<>();
        deltas.put(payer, amount);
        for (Map.Entry<String, Long> e : split(amount, weights).entrySet()) {
            deltas.merge(e.getKey(), -e.getValue(), Long::sum);
        }
        Event event = new Event(timestamp, deltas);
        String id = "e" + nextId++;
        events.add(event);
        expenses.put(id, event);
        return id;
    }

    private Map<String, Long> balances(Integer until) {
        Map<String, Long> totals = new TreeMap<>();
        for (String name : people) totals.put(name, 0L);
        for (Event event : events) {
            if (event.undone || (until != null && event.time > until)) continue;
            event.deltas.forEach((name, delta) -> totals.merge(name, delta, Long::sum));
        }
        return totals;
    }

    // ---------------------------------------------------------------- level 1
    public boolean addPerson(int timestamp, String name) {
        return people.add(name);
    }

    public String addExpense(int timestamp, String payer, int amount, String participants) {
        Map<String, Long> weights = new LinkedHashMap<>();
        for (String name : participants.split(",", -1)) {
            if (weights.put(name, 1L) != null) return null; // listed twice
        }
        return recordExpense(timestamp, payer, amount, weights);
    }

    public Long balance(int timestamp, String name) {
        return balances(null).get(name);
    }

    // ---------------------------------------------------------------- level 2
    public String addExpenseShares(int timestamp, String payer, int amount, String shares) {
        Map<String, Long> weights = new LinkedHashMap<>();
        for (String item : shares.split(",", -1)) {
            String[] parts = item.split(":", -1);
            if (parts.length != 2 || !WEIGHT.matcher(parts[1]).matches()) return null;
            long weight = Long.parseLong(parts[1]);
            if (weight == 0 || weights.put(parts[0], weight) != null) return null;
        }
        return recordExpense(timestamp, payer, amount, weights);
    }

    public boolean pay(int timestamp, String sender, String receiver, int amount) {
        if (sender.equals(receiver) || amount <= 0 || !people.contains(sender) || !people.contains(receiver)) {
            return false;
        }
        Map<String, Long> deltas = new HashMap<>();
        deltas.put(sender, (long) amount);
        deltas.put(receiver, (long) -amount);
        events.add(new Event(timestamp, deltas));
        return true;
    }

    // ---------------------------------------------------------------- level 3
    public String settleUp(int timestamp) {
        Map<String, Long> balances = balances(null); // TreeMap: iterates in name order
        List<String> payments = new ArrayList<>();
        while (true) {
            String debtor = null;
            String creditor = null;
            for (Map.Entry<String, Long> e : balances.entrySet()) {
                long value = e.getValue();
                if (value < 0 && (debtor == null || value < balances.get(debtor))) debtor = e.getKey();
                if (value > 0 && (creditor == null || value > balances.get(creditor))) creditor = e.getKey();
            }
            if (debtor == null || creditor == null) break;
            long amount = Math.min(-balances.get(debtor), balances.get(creditor));
            payments.add(debtor + "->" + creditor + ":" + amount);
            balances.put(debtor, balances.get(debtor) + amount);
            balances.put(creditor, balances.get(creditor) - amount);
        }
        return String.join(", ", payments);
    }

    // ---------------------------------------------------------------- level 4
    public boolean undo(int timestamp, String expenseId) {
        Event event = expenses.get(expenseId);
        if (event == null || event.undone) return false;
        event.undone = true;
        return true;
    }

    public Long balanceAt(int timestamp, String name, int at) {
        return balances(at).get(name);
    }
}
