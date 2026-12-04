// loyalty points - DO NOT TOUCH, works in prod (v2, see ticket LOY-114)
public class LoyaltyCalculator {
    public int points(int ts, String t, String c, int a, String d) {
        // t = tier, c = category, a = amount (cents), d = day
        int p = 0;
        if (t.equals("basic") || t.equals("silver") || t.equals("gold")) {
            if (a < 0) {
                // refund
                p = -((-a) / 100);
                if (c.equals("grocery")) {
                    p = p * 2;
                } else if (c.equals("fuel")) {
                    p = p * 3;
                } else if (c.equals("travel")) {
                    p = p * 5;
                }
                return p;
            }
            p = a / 100;
            if (c.equals("grocery")) {
                p = p * 2;
                // weekend promo (silver + gold only)
                if ((d.equals("sat") || d.equals("sun")) && !t.equals("basic")) {
                    p = p * 2;
                }
            } else if (c.equals("fuel")) {
                p = p * 3;
            } else if (c.equals("travel")) {
                p = p * 5;
            }
            if (t.equals("silver")) {
                p = p + p * 10 / 100;
                if (p > 10000) {
                    p = 10000;
                }
            } else if (t.equals("gold")) {
                p = p + p * 25 / 100;
                // gold has no cap
            } else {
                if (p > 5000) {
                    p = 5000;
                }
            }
        }
        return p;
    }
}
