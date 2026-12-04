// Loyalty points: refactored, plus the level 2 requirement (platinum tier, dining category).

const CENTS_PER_DOLLAR = 100;
const WEEKEND = new Set(["sat", "sun"]);
// points per whole dollar by category; other categories earn 1
const POINTS_PER_DOLLAR = new Map<string, number>([
  ["grocery", 2],
  ["fuel", 3],
  ["travel", 5],
  ["dining", 4],
]);

type Tier = { bonusPercent: number; cap: number | null; weekendGroceryPromo: boolean };

const TIERS = new Map<string, Tier>([
  ["basic", { bonusPercent: 0, cap: 5_000, weekendGroceryPromo: false }],
  ["silver", { bonusPercent: 10, cap: 10_000, weekendGroceryPromo: true }],
  ["gold", { bonusPercent: 25, cap: null, weekendGroceryPromo: true }],
  ["platinum", { bonusPercent: 50, cap: null, weekendGroceryPromo: true }],
]);

/** Points per whole dollar for the category, ignoring the sign of the amount. */
function basePoints(category: string, amount: number): number {
  return Math.floor(Math.abs(amount) / CENTS_PER_DOLLAR) * (POINTS_PER_DOLLAR.get(category) ?? 1);
}

export class LoyaltyCalculator {
  points(timestamp: number, tier: string, category: string, amount: number, day: string): number {
    const rules = TIERS.get(tier);
    if (rules === undefined) return 0; // unknown tiers earn nothing (legacy behaviour, kept on purpose)
    let points = basePoints(category, amount);
    if (amount < 0) return -points; // refunds: no promotion, bonus or cap
    if (rules.weekendGroceryPromo && category === "grocery" && WEEKEND.has(day)) points *= 2;
    points += Math.floor((points * rules.bonusPercent) / 100);
    return rules.cap === null ? points : Math.min(points, rules.cap);
  }
}
