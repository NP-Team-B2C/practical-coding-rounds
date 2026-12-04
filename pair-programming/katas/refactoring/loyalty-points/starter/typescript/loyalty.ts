// loyalty points - DO NOT TOUCH, works in prod (v2, see ticket LOY-114)

export class LoyaltyCalculator {
  points(ts: number, t: string, c: string, a: number, d: string): number {
    // t = tier, c = category, a = amount (cents), d = day
    let p = 0;
    if (t == "basic" || t == "silver" || t == "gold") {
      if (a < 0) {
        // refund
        p = -Math.floor(-a / 100);
        if (c == "grocery") {
          p = p * 2;
        } else if (c == "fuel") {
          p = p * 3;
        } else if (c == "travel") {
          p = p * 5;
        }
        return p;
      }
      p = Math.floor(a / 100);
      if (c == "grocery") {
        p = p * 2;
        // weekend promo (silver + gold only)
        if ((d == "sat" || d == "sun") && t != "basic") {
          p = p * 2;
        }
      } else if (c == "fuel") {
        p = p * 3;
      } else if (c == "travel") {
        p = p * 5;
      }
      if (t == "silver") {
        p = p + Math.floor((p * 10) / 100);
        if (p > 10000) {
          p = 10000;
        }
      } else if (t == "gold") {
        p = p + Math.floor((p * 25) / 100);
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
