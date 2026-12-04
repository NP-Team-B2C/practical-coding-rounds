# loyalty points - DO NOT TOUCH, works in prod (v2, see ticket LOY-114)


class LoyaltyCalculator:
    def points(self, ts, t, c, a, d):
        # t = tier, c = category, a = amount (cents), d = day
        p = 0
        if t == "basic" or t == "silver" or t == "gold":
            if a < 0:
                # refund
                p = -((-a) // 100)
                if c == "grocery":
                    p = p * 2
                elif c == "fuel":
                    p = p * 3
                elif c == "travel":
                    p = p * 5
                return p
            p = a // 100
            if c == "grocery":
                p = p * 2
                # weekend promo (silver + gold only)
                if (d == "sat" or d == "sun") and t != "basic":
                    p = p * 2
            elif c == "fuel":
                p = p * 3
            elif c == "travel":
                p = p * 5
            if t == "silver":
                p = p + p * 10 // 100
                if p > 10000:
                    p = 10000
            elif t == "gold":
                p = p + p * 25 // 100
                # gold has no cap
            else:
                if p > 5000:
                    p = 5000
        return p
