import java.util.Map;
import java.util.Set;

/** Loyalty points: refactored, plus the level 2 requirement (platinum tier, dining category). */
public class LoyaltyCalculator {
    private static final int CENTS_PER_DOLLAR = 100;
    private static final Set<String> WEEKEND = Set.of("sat", "sun");
    private static final Map<String, Integer> POINTS_PER_DOLLAR =
            Map.of("grocery", 2, "fuel", 3, "travel", 5, "dining", 4); // other categories: 1

    private static final class Tier {
        final int bonusPercent;
        final Integer cap; // null: no cap
        final boolean weekendGroceryPromo;

        Tier(int bonusPercent, Integer cap, boolean weekendGroceryPromo) {
            this.bonusPercent = bonusPercent;
            this.cap = cap;
            this.weekendGroceryPromo = weekendGroceryPromo;
        }
    }

    private static final Map<String, Tier> TIERS = Map.of(
            "basic", new Tier(0, 5_000, false),
            "silver", new Tier(10, 10_000, true),
            "gold", new Tier(25, null, true),
            "platinum", new Tier(50, null, true));

    /** Points per whole dollar for the category, ignoring the sign of the amount. */
    static int basePoints(String category, int amount) {
        return Math.abs(amount) / CENTS_PER_DOLLAR * POINTS_PER_DOLLAR.getOrDefault(category, 1);
    }

    public int points(int timestamp, String tier, String category, int amount, String day) {
        Tier rules = TIERS.get(tier);
        if (rules == null) return 0; // unknown tiers earn nothing (legacy behaviour, kept on purpose)
        int points = basePoints(category, amount);
        if (amount < 0) return -points; // refunds: no promotion, bonus or cap
        if (rules.weekendGroceryPromo && category.equals("grocery") && WEEKEND.contains(day)) points *= 2;
        points += points * rules.bonusPercent / 100;
        return rules.cap == null ? points : Math.min(points, rules.cap);
    }
}
